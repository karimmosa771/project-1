"""Minimal Riwaq WebSocket relay. It routes encrypted-in-transit messages; it does not persist snapshots."""
import os, re
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI(title='Riwaq private relay', docs_url=None, redoc_url=None)
rooms = {}

@app.get('/health')
def health():
    return {'ok': True, 'service': 'riwaq-relay'}

@app.websocket('/ws/{device_id}')
async def connect(ws: WebSocket, device_id: str):
    role = ws.query_params.get('role', '')
    authorization = ws.headers.get('authorization', '')
    key = authorization[7:] if authorization.lower().startswith('bearer ') else ''
    if not re.fullmatch(r'[0-9a-fA-F-]{36}', device_id) or role not in ('pc', 'phone') or len(key) < 32:
        await ws.close(code=1008); return
    await ws.accept()
    room = rooms.setdefault(device_id, {})
    # Secret is never stored on disk. A new connection for the same role replaces the old socket.
    room[role] = (key, ws)
    try:
        while True:
            raw = await ws.receive_text()
            if len(raw) > 2_000_000:
                await ws.close(code=1009); break
            peer = room.get('phone' if role == 'pc' else 'pc')
            if peer and peer[0] == key:
                try: await peer[1].send_text(raw)
                except Exception: pass
    except WebSocketDisconnect:
        pass
    finally:
        if room.get(role, (None, None))[1] is ws:
            room.pop(role, None)
        if not room: rooms.pop(device_id, None)
