# -*- coding: utf-8 -*-
"""Riwaq desktop companion bridge. The desktop is the source of truth."""
import json, os, secrets, threading, time, uuid
from pathlib import Path
from PySide6 import QtCore, QtGui, QtWidgets

try:
    import qrcode
except Exception:
    qrcode = None
try:
    import websocket
except Exception:
    websocket = None

PAIR_FILE = 'phone-pairing.json'
SYNC_FILES = ('settings.json', 'schedule.json', 'riwaq-study.json', 'alarms.json',
              'emergency.json', 'tasks.json', 'state.json', 'study-log.csv', 'notes.txt',
              'city.json', 'prayer_log.json', 'playlist_cache.json', 'playlist_progress.json')


def load_pair(root):
    try:
        with open(os.path.join(root, PAIR_FILE), 'r', encoding='utf-8') as f:
            d = json.load(f)
        if all(d.get(k) for k in ('relay_url', 'device_id', 'token')):
            return d
    except Exception:
        pass
    return None


def snapshot(root):
    data = {}
    names = list(SYNC_FILES)
    try: names.extend(n for n in os.listdir(root) if n.startswith('azkar-') and n.endswith('.json'))
    except OSError: pass
    for name in names:
        p = os.path.join(root, name)
        try:
            if os.path.isfile(p) and os.path.getsize(p) <= 1_500_000:
                if name.endswith('.json'):
                    with open(p, 'r', encoding='utf-8-sig') as f: data[name] = json.load(f)
                else:
                    with open(p, 'r', encoding='utf-8', errors='replace') as f: data[name] = f.read()[:250_000]
        except Exception:
            continue
    return {'type': 'snapshot', 'at': int(time.time()), 'data': data}


class PairingDialog(QtWidgets.QDialog):
    def __init__(self, parent, root):
        super().__init__(parent)
        self.root = root
        self.setWindowTitle('ربط الهاتف برِواق')
        self.setMinimumSize(510, 520)
        self.setLayoutDirection(QtCore.Qt.RightToLeft)
        lay = QtWidgets.QVBoxLayout(self)
        lay.addWidget(QtWidgets.QLabel('الكمبيوتر هو مصدر الإعدادات. امسح QR من تطبيق رِواق على Android.'))
        self.relay = QtWidgets.QLineEdit()
        self.relay.setPlaceholderText('wss://your-relay-host/ws (أو ws://IP:8000/ws للشبكة المحلية)')
        old = load_pair(root) or {}
        self.relay.setText(old.get('relay_url', ''))
        lay.addWidget(QtWidgets.QLabel('عنوان خادم الربط:'))
        lay.addWidget(self.relay)
        self.qr = QtWidgets.QLabel('أدخل عنوان الخادم ثم اضغط إنشاء رمز ربط.')
        self.qr.setAlignment(QtCore.Qt.AlignCenter)
        self.qr.setMinimumHeight(300)
        lay.addWidget(self.qr, 1)
        self.code = QtWidgets.QPlainTextEdit(); self.code.setReadOnly(True); self.code.setMaximumHeight(80)
        lay.addWidget(self.code)
        row = QtWidgets.QHBoxLayout()
        self.btn = QtWidgets.QPushButton('إنشاء / تجديد رمز الربط'); self.btn.clicked.connect(self.create_pair)
        row.addWidget(self.btn)
        close = QtWidgets.QPushButton('تم'); close.clicked.connect(self.accept); row.addWidget(close)
        lay.addLayout(row)
        self.pairing = None
        if old:
            self.pairing = old
            self.render(old)

    def create_pair(self):
        url = self.relay.text().strip().rstrip('/')
        if not url.startswith(('wss://', 'ws://')):
            QtWidgets.QMessageBox.warning(self, 'عنوان غير صحيح', 'أدخل عنوان WebSocket يبدأ بـ wss:// أو ws://.')
            return
        old = load_pair(self.root) or {}
        # The UUID and 256-bit secret are unique to this installation; no shared static IP is assumed.
        self.pairing = {'relay_url': url, 'device_id': old.get('device_id') or str(uuid.uuid4()),
                        'token': secrets.token_urlsafe(32), 'created_at': int(time.time())}
        os.makedirs(self.root, exist_ok=True)
        tmp = os.path.join(self.root, PAIR_FILE + '.tmp')
        with open(tmp, 'w', encoding='utf-8') as f: json.dump(self.pairing, f, ensure_ascii=False)
        os.replace(tmp, os.path.join(self.root, PAIR_FILE))
        self.render(self.pairing)

    def render(self, pair):
        payload = json.dumps(pair, ensure_ascii=False, separators=(',', ':'))
        self.code.setPlainText(payload)
        if qrcode:
            try:
                image = qrcode.make(payload).convert('RGB')
                image.save(os.path.join(self.root, 'phone-pairing.png'))
                data = image.tobytes('raw', 'RGB')
                qimg = QtGui.QImage(data, image.width, image.height, image.width * 3, QtGui.QImage.Format_RGB888).copy()
                self.qr.setPixmap(QtGui.QPixmap.fromImage(qimg).scaled(300, 300, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
                return
            except Exception:
                pass
        self.qr.setText('تعذّر إنشاء QR. انسخ نص الربط الظاهر أسفل هذه الرسالة والصقه في تطبيق الهاتف.')


class BridgeSignals(QtCore.QObject):
    request = QtCore.Signal(object)


class PhoneBridge:
    """Outbound-only desktop WebSocket client; publishes snapshots and receives requests."""
    def __init__(self, root, on_request=None):
        self.root = root
        self.signals = BridgeSignals()
        if on_request: self.signals.request.connect(on_request)
        self.on_request = on_request
        self.stop_event = threading.Event()
        self.thread = None
        self.ws = None
        self.send_lock = threading.Lock()

    def configure(self, pair):
        self.stop()
        self.pair = pair
        self.stop_event.clear()
        self.start()

    def start_saved(self):
        self.pair = load_pair(self.root)
        if self.pair:
            self.start()

    def start(self):
        if not getattr(self, 'pair', None) or websocket is None:
            return
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run, name='RiwaqPhoneBridge', daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        try:
            if self.ws: self.ws.close()
        except Exception:
            pass
        if self.thread and self.thread.is_alive() and self.thread is not threading.current_thread():
            self.thread.join(timeout=2)
        self.thread = None

    def _on_message(self, ws, raw):
        try: msg = json.loads(raw)
        except Exception: return
        if msg.get('type') == 'request_emergency':
            self.signals.request.emit(msg)

    def publish(self):
        try:
            with self.send_lock:
                ws = self.ws
                if ws: ws.send(json.dumps(snapshot(self.root), ensure_ascii=False, separators=(',', ':')))
        except Exception:
            pass

    def _on_open(self, ws):
        self.ws = ws
        threading.Thread(target=self._publish_loop, args=(ws,), name='RiwaqSnapshotSync', daemon=True).start()

    def _run(self):
        p = self.pair
        url = p['relay_url'].rstrip('/') + '/' + p['device_id']
        sep = '&' if '?' in url else '?'
        url += sep + 'role=pc'
        while not self.stop_event.is_set():
            try:
                app = websocket.WebSocketApp(url, header=['Authorization: Bearer ' + p['token']], on_open=self._on_open, on_message=self._on_message)
                app.run_forever(ping_interval=25, ping_timeout=10)
                self.ws = None
            except Exception:
                self.ws = None
            if self.stop_event.wait(3): break

    def _publish_loop(self, app):
        while not self.stop_event.wait(4):
            try:
                if not app.sock or not app.sock.connected:
                    return
                if app.sock.connected:
                    app.send(json.dumps(snapshot(self.root), ensure_ascii=False, separators=(',', ':')))
            except Exception:
                return
