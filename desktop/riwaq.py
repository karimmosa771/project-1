# -*- coding: utf-8 -*-
"""
Riwaq 1.1.0 (PySide6) - Study & Religion + Emergency 24h Exam Mode
تشغيل:        python riwaq.py
وضع تجريبي:   python riwaq.py --safe
فك أي قفل:    python riwaq.py --restore
المتطلبات:    pip install -r requirements.txt
"""
import sys, os, re, json, time, math, wave, struct, shutil, random, string, threading, subprocess, uuid, ctypes, socket, base64, zlib, html, concurrent.futures
import ctypes.wintypes
import array
import datetime as dtm
import http.server, urllib.request, urllib.parse, urllib.error
import xml.etree.ElementTree as ET

from PySide6 import QtCore, QtGui, QtWidgets
from phone_bridge import PhoneBridge, PairingDialog

try: import winreg
except ImportError: winreg = None
try: import winsound
except ImportError: winsound = None
try: import psutil
except ImportError: psutil = None
try: from PySide6 import QtMultimedia
except ImportError: QtMultimedia = None
try: from shiboken6 import isValid as _qt_valid
except ImportError:
    def _qt_valid(obj): return obj is not None

IS_WIN = sys.platform == 'win32'
IS_EXE = bool(getattr(sys, 'frozen', False))
BG_ART = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(sys.argv[0]))), 'ui-background.png').replace(chr(92), '/')
if IS_EXE: os.environ['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
SELF = sys.executable if IS_EXE else os.path.abspath(sys.argv[0])
SAFE = '--safe' in sys.argv
START_TRAY = '--tray' in sys.argv

APP_NAME = 'Riwaq | رِواق'
APP_VERSION = '1.1.0'
LANG, THEME, PREF_THEME = 'ar', 'dark', 'dark'
BG_STYLE, BG_IMAGE = 'aurora', ''
FONT = 'Segoe UI Variable Text'

N = dict(
    BgDark='#000000', BgPanel='#0a0a0a', BgInput='#161616', BgRowAlt='#050505', BgToday='#06281a',
    Green='#22e584', Cyan='#3ea6ff', Purple='#b58cff', Pink='#ff6fb5', Orange='#ffb020', Red='#ff5757',
    TextMain='#ffffff', TextDim='#a6a6a6', BreakShort='#000000', BreakLong='#000000', Line='#2a2a2a'
)
PALETTES = {
    'dark': dict(
        BgDark='#10141d', BgPanel='#181e2a', BgInput='#222b3a', BgRowAlt='#151b26', BgToday='#17352f',
        Green='#43d9a3', Cyan='#62b7ff', Purple='#b49bff', Pink='#ff84b7', Orange='#ffbf69', Red='#ff6b72',
        TextMain='#f2f5fa', TextDim='#aab6c7', BreakShort='#10141d', BreakLong='#10141d', Line='#303b4c'
    ),
    'light': dict(
        BgDark='#f3f6fc', BgPanel='#ffffff', BgInput='#eef2f8', BgRowAlt='#f7f9fd', BgToday='#e4f7ee',
        Green='#087f5b', Cyan='#2369c6', Purple='#7354ba', Pink='#b83269', Orange='#a76500', Red='#be3042',
        TextMain='#1c2637', TextDim='#607089', BreakShort='#f3f6fc', BreakLong='#f3f6fc', Line='#dce3ed'
    ),
}

WEEKDAYS_AR = [(6, 'السبت'), (0, 'الأحد'), (1, 'الاثنين'), (2, 'الثلاثاء'), (3, 'الأربعاء'), (4, 'الخميس'), (5, 'الجمعة')]
WEEKDAYS = list(WEEKDAYS_AR)
NONE_LABEL = '- بدون -'
WAIT_BEFORE_CODE1 = 10 * 60
WAIT_EMG_CANCEL = 60 * 60
PENALTY_WAIT_SEC = 5 * 60
MAX_CODE_MISTAKES = 3
EMG_PRAYER_SEC = 15 * 60
EMG_MAX_OPEN_SEC = 6 * 3600
EMG_REMIND_SEC = 30 * 60
PAUSE_SEC, MAX_PAUSES = 5 * 60, 2
CODE_SHOW_SEC = 10
CODE_LEN = 6
PLAYER_PORT = 47653

EN = {
    '⏻ إغلاق نهائي': '⏻ Quit completely',
    '⏱ إجمالي المذاكرة: %s (متوسط %s/يوم)': '⏱ Total study: %s (avg %s/day)', '🏆 أحسن يوم: %s (%s)': '🏆 Best day: %s (%s)', '📝 وقت الحل: %s': '📝 Solve time: %s',
    '⏱ وقت المذاكرة يوميًا': '⏱ Study time per day', '🔓 وقت الفتح في الوضع الطارئ يوميًا': '🔓 Open time per day in emergency mode', '📚 المذاكرة حسب المادة': '📚 Study by subject',
    '⚠ محاولات التشتت يوميًا (عدد المرات)': '⚠ Distraction attempts per day (count)', '🕘 أكتر ساعات بتذاكر فيها': '🕘 Hours you study the most',
    '🏆 أفضل ساعات تركيزك: %s': '🏆 Your best focus hours: %s', 'لسه مفيش بيانات كفاية لتحديد أفضل ساعات.': 'Not enough data yet to find your best hours.',
    '💡 اقتراح المادة الجاية: %s — %s الأسبوع ده': '💡 Suggested next subject: %s — %s this week', '💡 اقتراح المادة الجاية: %s — لسه مذاكرتش منها الأسبوع ده': '💡 Suggested next subject: %s — not studied yet this week',
    '📋 المهام المنجزة: %d من %d': '📋 Tasks done: %d of %d', '⚠ محاولات التشتت في الجلسة: %d': '⚠ Distraction attempts this session: %d', '🎯 تقييم تركيزك: %d / 5': '🎯 Your focus rating: %d / 5',
    'تقييم التركيز': 'Focus rating', 'قيّم تركيزك في الجلسة دي من 1 لـ 5': 'Rate your focus in this session from 1 to 5', 'تخطي': 'Skip', '🎯 متوسط تقييم التركيز: %.1f / 5': '🎯 Average focus rating: %.1f / 5',
    'برامج متتفتحش تاني (أسماء مفصولة بفاصلة، مثال: steam, chrome)': 'Apps not to reopen (comma-separated names, e.g. steam, chrome)',
    'خلصت الجلسة والبريك! 🎉\nالنهارده: %s من هدف %s ساعة.\nسلسلة الأيام: %d\nاختار المادة الجاية من الشاشة الرئيسية.': 'Session and break finished! 🎉\nToday: %s of your %s h goal.\nStreak: %d days\nPick your next subject from the main screen.',
    '🔁 فتح البرامج المقفولة تاني': '🔁 Reopen closed apps', 'ارجّع فتح البرامج اللي القفل قفلها لما القفل يتفك': 'Reopen the apps the lock closed when the lock ends',
    'السابقة': 'Previous', 'التالية': 'Next', 'موسيقى من جهازك': 'Music from your PC', 'اختار مجلد الموسيقى': 'Choose music folder', 'المقطع التالي': 'Next track',
    'عصافير الصباح': 'Morning birds', 'بيانو هادئ': 'Soft piano', 'أرضية هادئة': 'Ambient pad', 'جرس تأمل': 'Singing bowl', 'نغمات هادئة': 'Gentle chimes',
    'مؤقت النوم:': 'Sleep timer:', 'إيقاف': 'Off', '15 د': '15 min', '30 د': '30 min', '45 د': '45 min', '60 د': '60 min', '90 د': '90 min',
    '📱 فتح التطبيق كامل': '📱 Open full app', '🔓  فتح التطبيق كامل': '🔓  Open full app',
    '🔒 وضع القفل شغّال — الإعدادات الحساسة وبدء الجلسات مقفولة مؤقتاً لحماية تركيزك': '🔒 Lock active — lock settings and starting/cancelling sessions are disabled',
    'تجاهل هذا الفرض': 'Dismiss this prayer', '📤 تصدير الإعدادات (ملف)': '📤 Export settings (file)', '📥 استيراد الإعدادات (ملف)': '📥 Import settings (file)',
    'النسخ الاحتياطي ونقل الإعدادات لجهاز تاني': 'Backup & transfer settings to another PC',
    'احفظ كل إعداداتك وجدولك وموادك ومنبهاتك في ملف واحد، أو استورد ملف من جهاز تاني.': 'Save your settings, schedule, subjects and alarms to one file, or import from another PC.',
    'طلب إلغاء طارئ (ساعة + 5 أكواد)': 'Emergency cancel (1h + 5 codes)', '🚨 وضع الامتحانات الطارئ': '🚨 Emergency Exam Mode',
    '💡 نصايح المذاكرة': '💡 Study tips', '🎧 الموسيقى والأصوات': '🎧 Music & sounds', 'ℹ عن البرنامج': 'ℹ About', 'عن البرنامج': 'About', '🧾 تقرير PDF': '🧾 PDF report',
    '▶ المنصة': '▶ Platform', '▶ البلاي ليست': '▶ Playlist', '▶ مساعد AI': '▶ AI', '📝 المهام والملاحظات': '📝 Tasks & notes',
    'خروج من وضع المذاكرة (10 دقايق + كودين)': 'Leave study mode (10 min + two codes)', 'المادة 3': 'Subject 3', 'م3 (اختياري)': 'S3 (optional)',
    '🕌  القسم الديني': '🕌  Islamic Section', '🕌 القسم الديني': '🕌 Islamic Section', '⏰  المنبه': '⏰  Alarm', '⚙  الإعدادات': '⚙  Settings',
    '📊  الإحصائيات': '📊  Statistics', '→ رجوع': '← Back', '💾 حفظ': '💾 Save', 'حفظ تلقائي ✔': 'Auto-save ✔', 'حفظ': 'Save', 'حذف': 'Delete',
    '  الجلسة  ': '  Session  ', '  الجدول  ': '  Schedule  ', '  المواد  ': '  Subjects  ', '  برامج  ': '  Apps  ', '  المظهر واللغة  ': '  Look & Language  ',
    'السبت': 'Saturday', 'الأحد': 'Sunday', 'الاثنين': 'Monday', 'الثلاثاء': 'Tuesday', 'الأربعاء': 'Wednesday', 'الخميس': 'Thursday', 'الجمعة': 'Friday',
    '🚪  إغلاق البرنامج (كودين)': '🚪  Quit (two codes)', '- بدون -': '- None -', 'مذاكرة حرة': 'Free study', 'د': 'min', 'ساعة': 'h', 'ث': 's', 'س': 'h',
    'مدة الجلسة الافتراضية (د)': 'Default session (min)', 'بريك قصير': 'Short break (min)', 'بريك طويل': 'Long break (min)', 'كل كام جلسة': 'Long break every N sessions',
    'هدف اليوم (ساعات)': 'Daily goal (hours)', 'نت البريك (ميجا)': 'Break data cap (MB)', 'تشغيل تلقائي مع بدء الويندوز': 'Start automatically with Windows',
    'المتصفح': 'Browser', 'رابط المنصة (كل صفحاتها ومشغلات الفيديو جواها مسموحة تلقائيًا)': 'Platform link (its pages and embedded players are allowed)',
    'الذكاء الاصطناعي': 'AI assistant', 'رابط AI': 'AI link', 'مواقع إضافية خارجية مسموحة (اختياري)': 'Extra allowed sites (optional)',
    '✔ أي مشغّل فيديو جوه المنصة يشتغل تلقائيًا — وللإغلاق: كليك يمين بجانب الساعة (كودين فقط).': '✔ Video players inside the platform work. To quit: right-click the tray icon (two codes).',
    'اليوم': 'Day', 'المادة 1': 'Subject 1', 'المادة 2': 'Subject 2', 'م1': 'S1', 'م2 (اختياري)': 'S2 (optional)',
    'المواد المسجلة': 'Saved subjects', 'اسم المادة': 'Subject name', 'رابط البلاي ليست': 'Playlist link', 'مدة الجلسة (د)': 'Session length (min)',
    'رابط فيديو المراجعة (اختياري)': 'Review video link (optional)', 'رابط البلاي ليست (اختياري)': 'Playlist link (optional)', 'اسم الفيديو لازم يحتوي اسم المادة أو كلمة مراجعة أو اسم صف دراسي.': 'The video title must contain the subject, a review keyword, or a grade name.', '▶ معاينة فيديو المراجعة': '▶ Preview review video', '▶ فيديو المراجعة': '▶ Review video',
    '+ إضافة': '+ Add', 'اختبر': 'Test', 'البرامج دي مش هتتقفل:': "These apps won't be closed:", '+ إضافة .exe': '+ Add .exe',
    'اللغة / Language': 'اللغة / Language', 'المظهر': 'Theme', 'داكن': 'Dark', 'فاتح': 'Light', 'تلقائي (حسب الوقت)': 'Auto (by time of day)',
    'التغيير بيتطبق فورًا (البرنامج بيعيد فتح الواجهة).': 'Changes apply instantly (the window reloads).',
    '▶ ابدأ جلسة مذاكرة': '▶ Start a study session', 'الفترة 1': 'Period 1', 'الفترة 2': 'Period 2', 'الفترة 3 (اختياري)': 'Period 3 (optional)',
    'فترة 1 ← بريك قصير ← فترة 2 ← بريك طويل ← فترة 3': 'Period 1 → short break → Period 2 → long break → Period 3',
    'نبدأ؟': 'Start?', '▶  ابدأ الجلسة': '▶  Start session', '▶  ابدأ  (%s)': '▶  Start  (%s)',
    '📚 الجدول الدراسي الأسبوعي': '📚 Weekly schedule', '✏ تعديل': '✏ Edit', '◀ %s (اليوم)': '◀ %s (today)',
    'النهارده: %s — وضع التركيز%s': 'Today: %s — Focus mode%s', '📅 النهارده: %s': '📅 Today: %s', '🔥 سلسلة: %d يوم': '🔥 Streak: %d days',
    'جلسات النهارده: %d': 'Sessions today: %d', 'محاولات التشتت النهارده: %d': 'Distraction attempts today: %d',
    'بريك بعد الجلسة: %d د  •  الجلسة الافتراضية: %d د': 'Break after session: %d min  •  Default session: %d min',
    'الإحصائيات': 'Statistics', 'آخر (أيام):': 'Last (days):', '⏱ ساعات المذاكرة يوميًا': '⏱ Study hours per day',
    '📚 المذاكرة حسب المادة (ساعات)': '📚 Study by subject (hours)', '⚠ محاولات التشتت يوميًا': '⚠ Distraction attempts per day',
    '🔓 ساعات الفتح في الوضع الطارئ يوميًا': '🔓 Emergency open hours per day', '🎯 تقدم اليوم': "🎯 Today's progress", 'لا توجد بيانات بعد': 'No data yet',
    'وضع المذاكرة': 'Study mode', '◆ %s — باقي ◆': '◆ %s — remaining ◆', 'بريك': 'Break', '◆ بريك — باقي ◆': '◆ Break — remaining ◆',
    '◆ بريك طويل — باقي ◆': '◆ Long break — remaining ◆', 'المهام': 'Tasks', 'ملاحظات': 'Notes', '▶  افتح المنصة': '▶  Open platform',
    '▶  افتح البلاي ليست': '▶  Open playlist', '▶  افتح الذكاء الاصطناعي': '▶  Open AI', 'جلسة: %s': 'Session: %s',
    'النهارده %s من %s ساعة': 'Today %s of %s h', '⚠ أقل من دقيقة! احفظ شغلك': '⚠ Under a minute! Save your work',
    'نت البريك: %s%s ميجا': 'Break data: %s%s MB', '◆ الكود الأول بعد %s ◆': '◆ First code in %s ◆', 'تراجع عن طلب الإلغاء': 'Withdraw cancel request',
    'طلب إلغاء طارئ (10 دقايق + كودين)': 'Emergency cancel (10 min + two codes)',
    'مقدرتش أجيب فيديوهات البلاي ليست. اتأكد من النت والرابط وجرّب تاني.': 'Could not load the playlist videos. Check your internet and the link, then try again.',
    'جاري تحميل فيديوهات البلاي ليست...': 'Loading playlist videos...', 'اكتب رابط المنصة أو اختار مادة لها بلاي ليست أو فيديو مراجعة.': 'Enter the platform link or choose a subject that has a playlist.',
    'اكتب رابط AI صح.': 'Enter a valid AI link.', '\n(وضع SAFE: مفيش قفل نظام)': '\n(SAFE mode: no system lock)',
    '\nكل البرامج هتتقفل، ويتقفل Task Manager و Regedit و CMD، وأي فيديو أو تبويب خارجي هيتقفل فورًا.': '\nAll apps will be closed, Task Manager/Regedit/CMD blocked, and any outside video or tab is blocked instantly.',
    'خلصت الجلسة والبريك! 🎉\nالنهارده: %s ساعة من هدف %s.\nسلسلة الأيام: %d\nاختار المادة الجاية من الشاشة الرئيسية.': 'Session and break finished! 🎉\nToday: %s h of your %s h goal.\nStreak: %d days\nPick your next subject from the main screen.',
    'تم إلغاء القفل وإرجاع كل إعدادات النظام.': 'Lock cancelled and all system settings restored.', 'اكتب الاسم والرابط.': 'Enter the name and the link.',
    'رابط مش صحيح.': 'Invalid link.', '✔ تم': '✔ Done', 'الرابط مش صحيح.': 'Invalid link.', 'مقدرتش أجيب الفيديوهات': 'Could not load the videos', '✔ لقيت %d فيديو': '✔ Found %d videos',
    '⏰ المنبهات': '⏰ Alarms', 'المنبه والمؤقت (12 ساعة ص/م)': 'Alarm & Timer (12h)', 'تفعيل/إيقاف': 'Enable/Disable', '+ إضافة منبه': '+ Add alarm',
    '⏱ مؤقت': '⏱ Timer', '▶  ابدأ': '▶  Start', 'ضبط': 'Set', 'تحقق': 'Verify', '🔕 إيقاف المنبه': '🔕 Stop alarm', '😴 غفوة (5 دقائق)': '😴 Snooze (5 minutes)',
    '⏱ انتهى وقت المؤقت!': '⏱ Timer finished!', '🔕 إيقاف الصوت': '🔕 Stop sound', '✅ صليت (إيقاف)': '✅ I prayed (stop)', '🔕 إيقاف الأذان': '🔕 Stop adhan',
    '🕌 مواقيت الفروض (12 ساعة)': '🕌 Prayer times (12-hour)', 'صليت اليوم: 0 / 5': 'Prayed today: 0 / 5', '⬜ لم أصلِّ': '⬜ Not prayed',
    '🔊 تجربة المؤذن': '🔊 Test muezzin', '⏹ إيقاف الصوت': '⏹ Stop sound', '📂 اختيار ملف صوتي': '📂 Choose audio file', '🔄 تحديث المواقيت': '🔄 Update times',
    '📍 المدينة': '📍 City', 'اكتب اسم المدينة (إنجليزي أو عربي):': 'Type the city name (English or Arabic):', 'بحث': 'Search',
    '🌙 الصلوات الجانبية (السنن الرواتب والنوافل)': '🌙 Sunnah and voluntary prayers', '↺ تصفير الكل': '↺ Reset all', 'اختر نوع التسبيح:': 'Choose a tasbih:',
    '↺ تصفير الحلقة': '↺ Reset round', '🗑 تصفير الكل': '🗑 Reset all', 'تصفير كل عدادات السبحة؟': 'Reset all tasbih counters?',
    '▶ السابقة': '▶ Previous', 'انتقال': 'Go', 'التالية ◀': 'Next ◀', 'السورة:': 'Surah:', '🔖 حفظ العلامة': '🔖 Save bookmark',
    '⏭ تخطي البريك': '⏭ Skip break', '📥 تحميل المصحف كامل (604 صفحة)': '📥 Download full Quran (604 pages)', '⏹ إيقاف التحميل': '⏹ Stop download',
    '✅ المصحف محمّل (604 صفحة)': '✅ Quran downloaded (604 pages)', '📖 حديث جديد': '📖 New hadith', '📋 نسخ': '📋 Copy', 'تم النسخ ✔': 'Copied ✔',
    '🚀 ابدأ الآن': '🚀 Start now', 'مش لاقي متصفح (Chrome / Edge / Thorium / Brave / Opera / Vivaldi).': 'No browser found.',
    'البرنامج صغّر بجانب الساعة — كليك يمين على الأيقونة للإغلاق (كودين).': 'Minimized to tray. Right-click the icon to close (two codes).',
    'فات الكود أو غلط! لازم تكتب الكودين صح عشان البرنامج يقفل.': 'Code missed or wrong! Both codes are needed.', 'تصغير  🗕': 'Minimize  🗕',
    '🧹 ملف شخصي جديد لمتصفح المذاكرة': '🧹 New study browser profile', 'هيتمسح الملف الشخصي بتاع متصفح المذاكرة (تسجيل الدخول والكوكيز) ويتعمل واحد جديد نضيف. نكمل؟': 'Reset study browser profile? Logins will be cleared.',
    'اختار يوم.': 'Choose a day.', 'لازم تختار مادة للفترة 1 ومادة للفترة 2. ضيف المواد من الإعدادات.': 'Choose a subject for period 1 and period 2.',
    'مقدرتش أشغّل مشغّل البلاي ليست.': 'Could not start playlist player.', '▶  افتح': '▶  Open', '⏸  استراحة': '⏸  Break',
    'متأكد إنك عايز تلغي طلب الإلغاء؟': 'Cancel the emergency cancel request?',
    'طلب الإلغاء الطارئ:\n1) هتستنى 10 دقايق\n2) يظهر كود 6 حروف/أرقام — لازم تكتبه في 10 ثواني\n3) فورًا يظهر كود تاني — لازم تكتبه في 10 ثواني\n\nلو فوّت أي كود، هتبدأ من الأول.\n\nمتأكد؟': 'Emergency cancel:\n1) Wait 10 minutes\n2) Type 2 codes in 10 seconds each.\nAre you sure?',
    'فات الكود الأول. لازم تبدأ من الأول.': 'First code missed. Start over.', 'فات الكود التاني. لازم تبدأ من الأول.': 'Second code missed. Start over.',
    '⏸ استراحة — هترجع تلقائي بعد %s': '⏸ Break — back in %s', '▶  استئناف المذاكرة الآن': '▶  Resume studying now',
    '⏸  استراحة 5 دقايق (متبقي %d)': '⏸  5-minute break (%d left)', '⏸  الاستراحة غير متاحة في البريك': '⏸  No pause during break',
    '🎓 وضع الامتحان (بدون خروج طوارئ، أقصى مذاكرة 3 ساعات)': '🎓 Exam mode (no emergency exit, max 3h)', 'إجمالي وقت الامتحان (د):': 'Total exam time (min):',
    'عدد الفترات (1-3):': 'Periods (1-3):', 'عدد البريكات (0-3):': 'Breaks (0-3):', 'مدة كل بريك (د، أقصاه 30):': 'Break length (min, max 30):',
    '\n🎓 وضع الامتحان: مفيش خروج طوارئ، والراحة بس في البريكات المحددة (%d × %d د).': '\n🎓 Exam mode: no emergency exit; breaks: %d × %d min.',
    'اختار مادة الفترة 1 الأول (وضع الامتحان لمادة واحدة).': 'Choose Period 1 subject first.', '⏳ عداد الامتحانات': '⏳ Exam countdown',
    'مفيش امتحانات متسجلة — ضيفها من الإعدادات ← الامتحانات والمنهج.': 'No exams yet — add in Settings → Exams & Syllabus.',
    'النهارده! 🔥': 'Today! 🔥', 'بكرة': 'Tomorrow', 'باقي %d يوم': '%d days left', '📚 متابعة المنهج': '📚 Syllabus progress',
    'ضيف مواد من الإعدادات عشان نتابع تقدمك.': 'Add subjects in Settings.', '%d من %d (%d%%)': '%d of %d (%d%%)', 'لسه مفيش بيانات': 'No data yet',
    '▶ تكمل من: %s': '▶ Resume from: %s', '  الامتحانات والمنهج  ': '  Exams & Syllabus  ', '  مزايا إضافية  ': '  Extras  ', '⏳ الامتحانات': '⏳ Exams',
    'اسم الامتحان': 'Exam name', 'يوم': 'Day', 'شهر': 'Month', 'سنة': 'Year', 'التاريخ مش صحيح.': 'Invalid date.', 'اكتب اسم الامتحان.': 'Enter exam name.',
    '📚 تقدم المنهج (يدوي — لو سبته فاضي بيتحسب من البلاي ليست)': '📚 Syllabus progress (manual — or from playlist)',
    'ضيف مواد الأول من تبويب المواد.': 'Add subjects first.', 'من': 'of', '(خلصت / الإجمالي)': '(done / total)',
    '🔔 إشعار "تحب نبدأ؟"': '🔔 "Shall we start?" notification', 'فعّل الإشعار في المواعيد دي (بس لو فيه مادة في جدول النهارده)': 'Notify at these times (if today has a subject)',
    'المواعيد (افصل بفاصلة، مثال: 4:30م, 8م)': 'Times (e.g. 4:30pm, 8pm)', '🕌 وضع الصلاة': '🕌 Prayer mode', 'أوقّف عداد الجلسة تلقائي وقت الأذان': 'Auto-pause at adhan',
    'مدة وقف الصلاة (د)': 'Prayer pause (min)', '📖 ورد القرآن في البريك': '📖 Quran wird in breaks', 'عدد صفحات الورد في اليوم': 'Wird pages/day',
    'الصفحة الحالية': 'Current page', '💧 تذكير صحي': '💧 Health reminder', 'فعّل التذكير أثناء المذاكرة': 'Health reminders', 'كل كام دقيقة': 'Every N min',
    '🎧 صوت التركيز': '🎧 Focus sound', 'الصوت الافتراضي': 'Default sound', 'بدون': 'None', 'تحب نبدأ مذاكرة %s؟': 'Start studying %s?',
    '📄 التقرير الأسبوعي': '📄 Weekly report', 'إغلاق': 'Close', '📅 من %s إلى %s': '📅 %s to %s',
    '⏱ إجمالي المذاكرة: %.1f ساعة (متوسط %.1f ساعة/يوم)': '⏱ Total study: %.1f h (avg %.1f h/day)',
    '📈 مقارنة بالأسبوع اللي فات: %+d%%': '📈 vs last week: %+d%%', '🏆 أحسن يوم: %s (%.1f ساعة)': '🏆 Best day: %s (%.1f h)',
    '🎯 أيام حققت فيها الهدف: %d من 7': '🎯 Goal days: %d of 7', '📚 عدد الجلسات: %d': '📚 Sessions: %d', '📝 وقت الحل: %.1f ساعة': '📝 Solve time: %.1f h',
    '⚠ محاولات التشتت: %d': '⚠ Distractions: %d', 'أكتر المواد مذاكرة:': 'Top subjects:', 'مفيش مذاكرة متسجلة الأسبوع ده — ابدأ جلسة النهارده! 💪': 'No study this week yet!',
    'الإنترنت شغال': 'Internet OK', 'مفيش إنترنت — البلاي ليست ممكن متشتغلش': 'No internet', 'البطارية %d%% وغير موصول بالشاحن': 'Battery %d%% unplug',
    'مش شغّال بصلاحيات مسؤول — قفل النظام ممكن ميكتملش': 'Not admin — system lock may be limited',
    'أذان %s الساعة %s — العداد هيوقف وقت الصلاة': 'Adhan %s at %s — timer will pause', 'أذان %s الساعة %s وهيقع جوه الجلسة': 'Adhan %s at %s during session',
    'الفجر': 'Fajr', 'الظهر': 'Dhuhr', 'العصر': 'Asr', 'المغرب': 'Maghrib', 'العشاء': 'Isha', 'الشروق': 'Sunrise',
    '🎓 خلص وقت الامتحان. ربنا يوفقك!': '🎓 Exam time over. Good luck!', '🔒 وضع الامتحان — بدون استراحات': '🔒 Exam mode — no pauses',
    '🎓 وضع الامتحان — مفيش خروج لحد ما الوقت يخلص': '🎓 Exam mode — no exit', '📝 وقت الحل': '📝 Solve time', '↩ رجوع للشرح': '↩ Back to lesson',
    '🕌 وضع صلاة': '🕌 Prayer mode', '🕌 وضع صلاة (%d د)': '🕌 Prayer mode (%d min)', '▶ رجعت من الصلاة': '▶ Back from prayer',
    '🕌 وضع صلاة — هترجع بعد %s': '🕌 Prayer mode — back in %s', '📝 وقت الحل: %s': '📝 Solve time: %s', '📖 افتح الورد': '📖 Open wird', '✔ خلّصت الورد': '✔ Wird done',
    '✅ خلّصت ورد النهارده': "✅ Today's wird done", '📖 ورد النهارده: صفحة %s': "📖 Today's wird: page %s",
    '💧 اشرب شوية مية': '💧 Drink water', '👀 بص بعيد عن الشاشة 20 ثانية': '👀 Look away 20s', '🧍 قوم اتمدد شوية وظبّط قعدتك': '🧍 Stretch & posture', '🌬 خد نفس عميق وريّح كتافك': '🌬 Deep breath',
    '▶ الشهر السابق': '◀ Previous month', 'الشهر التالي ◀': 'Next month ▶', 'النهارده': 'Today',
    'التاريخ الهجري من مصدر المواقيت؛ ممكن يفرق يوم عن رؤية الهلال في بلدك.': 'Hijri dates may differ by 1 day from local moon sighting.',
    ' 🗓 التقويم ': ' 🗓 Calendar ', ' 🕌 الصلاة والأذان ': ' 🕌 Prayer & Adhan ', ' 🌙 السنن ': ' 🌙 Sunnah ', ' 📿 الأذكار ': ' 📿 Adhkar ',
    ' 🤲 بعد الصلاة ': ' 🤲 After prayer ', ' 🔢 السبحة ': ' 🔢 Tasbih ', ' 📖 المصحف ': ' 📖 Quran ', ' 📜 حديث اليوم ': ' 📜 Hadith of the day ',
    'الرئيسية': 'Home', 'الإعدادات': 'Settings', 'القسم الديني': 'Islamic Section', 'المنبه': 'Alarm', 'الإحصائيات': 'Statistics',
    '🔓  فتح Riwaq': '🔓  Open Riwaq', '🕌  القسم الديني والمواقيت': '🕌  Islamic Section', '🔔  إيقاف المنبه / الأذان': '🔕  Stop Alarm / Adhan',
    'تشغيل الأذان تلقائي': 'Auto-play adhan', 'صليت اليوم: %d / 5': 'Prayed today: %d / 5', '✅ صليت': '✅ Prayed', 'اضغط للتسبيح': 'Tap to count',
    '🚨 وضع الامتحانات الطارئ (24 ساعة)': '🚨 Emergency Exam Mode (24h)', '⏸ إيقاف القفل (فتح مؤقت)': '⏸ Pause Lock (Open)', '▶ تشغيل القفل': '▶ Enable Lock',
    '📚 ابدأ مذاكرة': '📚 Start Studying', '🔒 دخول لشاشة الوضع الطارئ': '🔒 Enter Emergency Lock',
}
STUDY_TIPS = [
    ('ابدأ بأصعب مادة وانت لسه صاحي ومركز.', 'Start with the hardest subject while your mind is fresh.'),
    ('بعد كل درس اقفل الشاشة واكتب اللي فاكره من غير ما تبص.', 'After each lesson, close the screen and write what you remember.'),
    ('الموبايل بعيد عن إيدك أحسن من الموبايل صامت.', 'A phone out of reach beats a phone on silent.'),
    ('حل أسئلة سنين فاتت؛ هي أسرع طريقة تعرف بيها مستواك.', 'Solve past papers; it is the fastest way to know your level.'),
    ('اشرح الدرس بصوت عالي كأنك بتعلّمه لحد.', 'Explain the lesson out loud as if teaching someone.'),
    ('راجع النهارده اللي ذاكرته إمبارح، وبعد 3 أيام، وبعد أسبوع.', 'Review today what you studied yesterday, then after 3 days, then a week.'),
    ('نوم كفاية قبل الامتحان بيفيد أكتر من ساعة مذاكرة زيادة.', 'Enough sleep before an exam helps more than one extra hour of study.'),
    ('اكتب هدف الجلسة في سطر قبل ما تبدأ.', 'Write the session goal in one line before you start.'),
    ('لو شردت، اكتب الفكرة اللي شغلتك على ورقة وكمّل.', 'If your mind wanders, jot the thought down and carry on.'),
    ('بدّل بين المسائل والنظري بدل ما تكمل نوع واحد ساعات.', 'Alternate between problems and theory.'),
    ('قسّم الدرس الكبير لأجزاء صغيرة وخلّص جزء جزء.', 'Split big lessons into small parts.'),
    ('حدّد وقت للحل، وبعدين قارن إجابتك بالنموذج.', 'Set a time limit to solve, then check model answers.'),
    ('اعمل ملخص صفحة واحدة لكل فصل.', 'Make a one-page summary for every chapter.'),
    ('لو غلطت في مسألة، اكتب سبب الغلط مش بس الحل.', 'When wrong, write why, not just the solution.'),
    ('تبويب واحد ومادة واحدة في الجلسة.', 'One tab and one subject per session.'),
    ('ذاكر على فترات قصيرة ومركزة، وخد بريك بعيد عن الشاشة.', 'Study in short focused blocks and rest away from the screen.'),
    ('اسأل نفسك قبل ما تقرا: أنا عايز أطلع من الدرس ده بإيه؟', 'Before reading, ask what you want to get from the lesson.'),
    ('الاسترجاع من الذاكرة أقوى بكتير من إعادة القراءة.', 'Recalling from memory beats re-reading.'),
    ('اعمل كروت سؤال وجواب للتعريفات والقوانين.', 'Make question-and-answer cards for definitions and formulas.'),
    ('ابدأ بخمس دقايق بس؛ أصعب حاجة هي البداية.', 'Start with just five minutes; starting is the hardest part.'),
    ('جهّز الورق والقلم والمية قبل ما تبدأ عشان ما تقومش.', 'Prepare paper, pen and water before you start.'),
    ('ارسم خريطة ذهنية للفصل وانت قافل الكتاب.', 'Draw a mind map of the chapter with the book closed.'),
    ('حط علامة على اللي مش فاهمه وارجعله في آخر الجلسة.', 'Mark what you do not understand and return at the end.'),
    ('المسألة اللي حليتها وانت باصص على الحل لسه ما اتحلتش.', 'A problem solved while looking at the answer is not solved yet.'),
    ('وزّع المادة على أيام؛ ساعة كل يوم أحسن من سبع ساعات مرة واحدة.', 'Spread it out: an hour a day beats seven at once.'),
    ('قبل النوم راجع أهم 5 نقط ذاكرتها النهارده.', 'Before sleeping, review the 5 key points of the day.'),
    ('لو الفيديو طويل، وقّفه كل 10 دقايق ولخّص بكلامك.', 'Pause long videos every 10 minutes and summarize.'),
    ('سرعة الفيديو العالية مش إنجاز لو ما فهمتش.', 'Watching fast is no achievement without understanding.'),
    ('اكتب خطة بكرة قبل ما تقفل النهارده.', "Write tomorrow's plan before you finish today."),
    ('قارن نفسك بنفسك إمبارح، مش بغيرك.', 'Compare yourself with yesterday, not with others.'),
    ('امتحان تجريبي بوقت حقيقي بيقلل توتر يوم الامتحان.', 'A timed mock exam lowers exam-day stress.'),
    ('في الامتحان: اقرا الورقة كلها الأول وابدأ باللي تضمنه.', 'In the exam, read the whole paper and start with what you know.'),
    ('الأكل الخفيف والمية بيفرقوا في تركيزك.', 'Light food and water help your focus.'),
    ('قوم من مكانك في البريك بدل ما تمسك الموبايل.', 'Stand up in your break instead of grabbing the phone.'),
    ('كل غلطة بتغلطها دلوقتي هي غلطة مش هتغلطها في الامتحان.', 'Every mistake now is one you avoid in the exam.'),
]
# Extra revision prompts and authentic Qur'anic/prophetic supplications for the rotating lock-screen card.
STUDY_TIPS.extend([
    ('جرّب تراجع بنظام: سؤال، إجابة من الذاكرة، ثم تصحيح.', 'Use a cycle: question, recall from memory, then check.'),
    ('ابدأ المراجعة باختبار قصير عشان تعرف إيه اللي محتاج تركيز.', 'Start revision with a short quiz to find weak areas.'),
    ('بعد ما تخلص موضوع، اكتب ثلاث أسئلة ممكن تيجي عليه.', 'After a topic, write three questions that could be asked.'),
    ('ذاكر القوانين بفهم وحدات القياس ومتى تُستخدم، مش بالحفظ وحده.', 'Understand units and uses of formulas, not just memorise them.'),
    ('راجع أخطاءك القديمة قبل ما تبدأ مجموعة أسئلة جديدة.', 'Review old mistakes before starting a new set.'),
    ('لو تركيزك قل، غيّر طريقة المذاكرة: من قراءة إلى حل أو شرح.', 'When focus dips, switch method: reading, solving, or explaining.'),
    ('خلّي لكل جلسة ناتج واضح تقدر تقيسه، مش وقت وخلاص.', 'Give each session a measurable outcome, not just a duration.'),
    ('في آخر الجلسة، علّم على النقاط اللي لسه محتاجة مراجعة.', 'At the end, flag the points that still need revision.'),
    ('اقفل الكتاب وحاول ترسم أو تكتب الفكرة الأساسية من الذاكرة.', 'Close the book and reproduce the main idea from memory.'),
    ('المراجعة المتباعدة تثبّت المعلومة: ارجع لها بعد يوم ثم عدة أيام.', 'Spaced review helps: revisit after a day, then a few days later.'),
    ('🤲 ﴿رَبِّ زِدْنِي عِلْمًا﴾ — طه: ١١٤', '🤲 My Lord, increase me in knowledge. (Quran 20:114)'),
    ('🤲 ﴿رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِن لَّدُنكَ رَحْمَةً﴾ — آل عمران: ٨', '🤲 Our Lord, do not let our hearts deviate after You have guided us, and grant us mercy. (Quran 3:8)'),
    ('🤲 ﴿رَبَّنَا آتِنَا مِن لَّدُنكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا﴾ — الكهف: ١٠', '🤲 Our Lord, grant us mercy and guide us rightly in our affair. (Quran 18:10)'),
    ('🤲 ﴿حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيلُ﴾ — آل عمران: ١٧٣', '🤲 Allah is sufficient for us, and He is the best Disposer of affairs. (Quran 3:173)'),
    ('🤲 اللهم إني أسألك علمًا نافعًا، ورزقًا طيبًا، وعملًا متقبلًا.', '🤲 O Allah, grant me beneficial knowledge, good provision, and accepted deeds.'),
    ('🤲 اللهم لا سهل إلا ما جعلته سهلًا، وأنت تجعل الحَزْنَ إذا شئت سهلًا.', '🤲 O Allah, nothing is easy except what You make easy.'),
    ('🤲 اللهم إني أعوذ بك من الهم والحزن، والعجز والكسل.', '🤲 O Allah, I seek refuge in You from anxiety, grief, helplessness, and laziness.'),
    ('🤲 رب اشرح لي صدري ويسر لي أمري — طه: ٢٥–٢٦', '🤲 My Lord, expand my chest and ease my task. (Quran 20:25–26)'),
    ('🤲 اللهم انفعني بما علمتني وعلمني ما ينفعني وزدني علمًا.', '🤲 O Allah, benefit me with what You taught me, teach me what benefits me, and increase me in knowledge.'),
])
QUOTES = [a for a, _ in STUDY_TIPS]
EN.update({a: e for a, e in STUDY_TIPS})
EN.update({
    '🕌 تذكير بالصلاة': '🕌 Prayer reminder', 'لسه ما علّمتش إنك صلّيت:': "You haven't marked as prayed yet:", '✅ صليت %s': '✅ I prayed %s', '✅ صليت الكل': '✅ I prayed all',
    '⏳ انتظر حتى الإشعار التالي': '⏳ Wait for the next reminder', '🤍 صلّ على النبي ﷺ': '🤍 Send blessings upon the Prophet ﷺ', '✔ صلّيت عليه ﷺ': '✔ I sent blessings ﷺ',
    '🤲 دعاء': '🤲 Dua', '🤲 آمين': '🤲 Ameen', 'تقبّل الله طاعتك 🤍': 'May Allah accept your prayer 🤍', '🔓  إظهار نافذة القفل': '🔓  Show lock window', 'ℹ  عن البرنامج': 'ℹ  About',
    '🔔 تذكيرات عايمة (صلاة، صلاة على النبي ﷺ، أدعية)': '🔔 Floating reminders (prayer, salawat, duas)', 'فعّل التذكيرات العايمة (بتظهر فوق أي قفل)': 'Enable floating reminders (shown over any lock)',
    'صوت خفيف مع كل تذكير': 'Soft sound with each reminder', 'الصلاة اللي فاتتك — كل كام دقيقة (0 = إيقاف)': 'Missed prayers — every N minutes (0 = off)',
    'الصلاة على النبي ﷺ — كل كام دقيقة (0 = إيقاف)': 'Salawat — every N minutes (0 = off)', 'الأدعية — كل كام دقيقة (0 = إيقاف)': 'Duas — every N minutes (0 = off)',
    '🔔 جرّب التذكيرات الآن': '🔔 Try the reminders now', '🕌 القسم الديني': '🕌 Islamic section',
    '📚 وقت المذاكرة': '📚 Study time', 'لو تجاهلته مش هيظهر تاني غير في الميعاد الجاي': "If ignored, it won't show again until the next scheduled time",
    '📚 يلا نبدأ': "📚 Let's start", '⏭ مش دلوقتي': '⏭ Not now', '➕ إضافة': '➕ Add', 'مواعيد جاهزة (اضغط للإضافة):': 'Quick times (tap to add):',
    'المواعيد المختارة (اضغط على الميعاد لحذفه):': 'Selected times (tap a time to remove it):', 'مفيش مواعيد لسه — ضيف ميعاد من فوق': 'No times yet — add one above',
    'مواعيد الإشعار (بيظهر في الميعاد بالظبط ولو اتجاهلته مش بيتكرر):': 'Notification times (shown exactly on time, not repeated if ignored):',
})

def T(s): return EN.get(s, s) if LANG == 'en' else s

def apply_theme(name):
    global THEME, PREF_THEME
    PREF_THEME = name if name in ('dark', 'light', 'auto') else 'dark'
    THEME = ('light' if 6 <= dtm.datetime.now().hour < 18 else 'dark') if PREF_THEME == 'auto' else PREF_THEME
    N.update(PALETTES[THEME])

def apply_lang(name):
    global LANG, NONE_LABEL
    LANG = 'en' if name == 'en' else 'ar'
    WEEKDAYS[:] = [(i, T(n)) for i, n in WEEKDAYS_AR]
    NONE_LABEL = T('- بدون -')

def init_prefs():
    s = load_json(SETTINGS_FILE, {}) or {}
    apply_theme(s.get('Theme', 'dark'))
    global BG_STYLE, BG_IMAGE
    BG_STYLE = s.get('BgStyle', 'aurora') if s.get('BgStyle') in ('aurora','ocean','sunset','forest','illustration','photo') else 'aurora'
    BG_IMAGE = s.get('BgImage', '')
    apply_lang(s.get('Lang', 'ar'))

def set_pref(**kw):
    s = load_json(SETTINGS_FILE, {}) or {}
    s.update(kw)
    save_json(s, SETTINGS_FILE)

TOAST_KEY = r'Software\Microsoft\Windows\CurrentVersion\PushNotifications'
SYSPOL_KEY = r'Software\Microsoft\Windows\CurrentVersion\Policies\System'
MMC_KEY = r'Software\Policies\Microsoft\MMC'
WINPOL_KEY = r'Software\Policies\Microsoft\Windows\System'
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'
RUN_NAME = 'RiwaqResume'
AUTOSTART_NAME = 'RiwaqAutoStart'
TASK_NAME = 'Riwaq_Autostart'
MUTEX_MAIN = 'Local\\Riwaq_Mutex'
MUTEX_WATCH = 'Local\\Riwaq_Watch'

def _env(n): return os.environ.get(n, '')

BROWSERS = {
    'Google Chrome': dict(Proc='chrome', RegKeys=[r'Software\Policies\Google\Chrome'],
        Paths=[_env('ProgramFiles') + r'\Google\Chrome\Application\chrome.exe',
               _env('ProgramFiles(x86)') + r'\Google\Chrome\Application\chrome.exe',
               _env('LOCALAPPDATA') + r'\Google\Chrome\Application\chrome.exe']),
    'Thorium': dict(Proc='thorium', RegKeys=[r'Software\Policies\Thorium', r'Software\Policies\Chromium'],
        Paths=[_env('LOCALAPPDATA') + r'\Thorium\Application\thorium.exe',
               _env('ProgramFiles') + r'\Thorium\Application\thorium.exe',
               _env('ProgramFiles(x86)') + r'\Thorium\Application\thorium.exe']),
    'Microsoft Edge': dict(Proc='msedge', RegKeys=[r'Software\Policies\Microsoft\Edge'],
        Paths=[_env('ProgramFiles(x86)') + r'\Microsoft\Edge\Application\msedge.exe',
               _env('ProgramFiles') + r'\Microsoft\Edge\Application\msedge.exe']),
    'Brave': dict(Proc='brave', RegKeys=[r'Software\Policies\BraveSoftware\Brave'],
        Paths=[_env('ProgramFiles') + r'\BraveSoftware\Brave-Browser\Application\brave.exe',
               _env('ProgramFiles(x86)') + r'\BraveSoftware\Brave-Browser\Application\brave.exe',
               _env('LOCALAPPDATA') + r'\BraveSoftware\Brave-Browser\Application\brave.exe']),
    'Opera': dict(Proc='opera', RegKeys=[r'Software\Policies\Opera Software\Opera'],
        Paths=[_env('LOCALAPPDATA') + r'\Programs\Opera\opera.exe',
               _env('ProgramFiles') + r'\Opera\opera.exe',
               _env('ProgramFiles(x86)') + r'\Opera\opera.exe']),
    'Vivaldi': dict(Proc='vivaldi', RegKeys=[r'Software\Policies\Vivaldi'],
        Paths=[_env('LOCALAPPDATA') + r'\Vivaldi\Application\vivaldi.exe',
               _env('ProgramFiles') + r'\Vivaldi\Application\vivaldi.exe',
               _env('ProgramFiles(x86)') + r'\Vivaldi\Application\vivaldi.exe']),
}
AI_PRESETS = {
    'ChatGPT': dict(Url='https://chatgpt.com', Domains=['chatgpt.com', 'openai.com', 'oaistatic.com', 'oaiusercontent.com']),
    'Gemini': dict(Url='https://gemini.google.com', Domains=['gemini.google.com', 'accounts.google.com', 'gstatic.com', 'googleapis.com', 'googleusercontent.com']),
    'Claude': dict(Url='https://claude.ai', Domains=['claude.ai', 'anthropic.com', 'accounts.google.com', 'gstatic.com']),
    'Copilot': dict(Url='https://copilot.microsoft.com', Domains=['copilot.microsoft.com', 'login.live.com', 'login.microsoftonline.com', 'live.com']),
    'DeepSeek': dict(Url='https://chat.deepseek.com', Domains=['deepseek.com']),
}
CUSTOM_AI_LABEL = 'موقع تاني (اكتب الرابط)'
COMMON_DOMAINS = ['challenges.cloudflare.com', 'hcaptcha.com', 'recaptcha.net', 'google.com/recaptcha']
VIDEO_HOSTS = ['vimeo.com', 'vimeocdn.com', 'mediadelivery.net', 'b-cdn.net', 'bunnycdn.com', 'bunny.net', 'vdocipher.com', 'jwplayer.com',
    'jwpcdn.com', 'jwplatform.com', 'wistia.com', 'wistia.net', 'cloudflarestream.com', 'videodelivery.net', 'kinescope.io',
    'brightcove.net', 'dailymotion.com', 'dmcdn.net', 'spotlightr.com', 'gumlet.io', 'mux.com', 'vidyard.com', 'streamable.com',
    'sproutvideo.com', 'publit.io', 'bitmovin.com', 'tpstreams.com', 'dacast.com', 'vooplayer.com', 'muvi.com',
    'akamaihd.net', 'cloudfront.net', 'fastly.net', 'byteark.com', 'api.video', 'loom.com']
DEFAULT_PLATFORM_HOSTS = VIDEO_HOSTS + ['drive.google.com', 'docs.google.com', 'drive.usercontent.google.com']
LOGIN_HOSTS = ['accounts.google.com', 'login.microsoftonline.com', 'login.live.com', 'appleid.apple.com']

SYSTEM_ALLOWED = ['explorer', 'msedgewebview2', 'dwm', 'csrss', 'winlogon', 'LockApp', 'LogonUI', 'TextInputHost', 'ShellExperienceHost',
    'StartMenuExperienceHost', 'SearchHost', 'SearchApp', 'SearchUI', 'ctfmon', 'sihost', 'taskhostw', 'RuntimeBroker', 'fontdrvhost',
    'consent', 'CredentialUIBroker', 'ShellHost', 'SecurityHealthSystray', 'smartscreen', 'Idle', 'System', 'audiodg', 'RtkAudUService64',
    'RtkAudUService', 'RtkNGUI64', 'RAVCpl64', 'Realtek', 'WavesSvc64', 'MaxxAudioPro', 'NahimicSvc64', 'NahimicService', 'Nahimic3',
    'DolbyDAX2API', 'DAX3API', 'DTSAudioService', 'CxAudioSvc', 'igfxEM', 'igfxHK', 'igfxTray', 'nvcontainer', 'AMDRSServ']
TOOLS_BLOCKED = ['Taskmgr', 'ProcessHacker', 'SystemInformer', 'procexp', 'procexp64', 'regedit', 'mmc', 'SystemSettings', 'control',
    'msconfig', 'rstrui', 'perfmon', 'resmon', 'taskschd', 'gpedit', 'cmd', 'powershell', 'pwsh', 'wt', 'WindowsTerminal',
    'powershell_ise', 'taskkill', 'wmic', 'SystemPropertiesAdvanced', 'SystemPropertiesProtection', 'SystemPropertiesComputerName',
    'UserAccountControlSettings', 'Autoruns', 'autoruns64', 'Autoruns64a', 'procmon', 'procmon64', 'tcpview', 'tcpview64',
    'gpupdate', 'secpol', 'compmgmt', 'eventvwr', 'lusrmgr', 'devmgmt', 'diskmgmt', 'regedt32', 'reg', 'wsl', 'bash', 'mshta', 'wscript', 'cscript', 'OpenConsole']
PROTECTED = ['System', 'Idle', 'Registry', 'Memory Compression', 'Secure System', 'csrss', 'wininit', 'winlogon', 'services', 'lsass', 'lsm',
    'smss', 'dwm', 'fontdrvhost', 'sihost', 'taskhostw', 'RuntimeBroker', 'LockApp', 'LogonUI', 'ShellHost', 'ctfmon', 'SearchHost',
    'SearchApp', 'SearchUI', 'StartMenuExperienceHost', 'ShellExperienceHost', 'TextInputHost', 'consent', 'CredentialUIBroker',
    'SecurityHealthService', 'SecurityHealthSystray', 'smartscreen', 'MsMpEng', 'NisSrv', 'MpDefenderCoreService', 'TrustedInstaller',
    'TiWorker', 'WaaSMedicSvc', 'WinDefend', 'audiodg', 'spoolsv', 'wuauserv', 'WUDFHost', 'conhost', 'dllhost', 'WmiPrvSE',
    'taskhost', 'SecurityHealthHost', 'svchost', 'backgroundTaskHost', 'SystemSettingsBroker', 'dasHost', 'sppsvc', 'MoUsoCoreWorker', 'SearchIndexer',
    'SearchProtocolHost', 'SearchFilterHost', 'AggregatorHost', 'UserOOBEBroker', 'wlanext', 'WMIADAP', 'CompPkgSrv', 'LsaIso', 'SgrmBroker']
_L = lambda xs: set(x.lower() for x in xs)
SYSTEM_ALLOWED_L, TOOLS_BLOCKED_L, PROTECTED_L = map(_L, (SYSTEM_ALLOWED, TOOLS_BLOCKED, PROTECTED))
def _data_score(folder):
    weights={'settings.json':12,'schedule.json':10,'riwaq-study.json':10,'lockin.json':10,'alarms.json':5,'emergency.json':7,'tasks.json':3,'notes.txt':2,'study-log.csv':2,'city.json':1,'prayer_log.json':1}
    score=0
    for name,weight in weights.items():
        for suffix in ('','.bak'):
            fp=os.path.join(folder,name+suffix)
            try:
                if os.path.isfile(fp) and os.path.getsize(fp)>0: score+=weight
            except OSError: pass
    return score
def _last_saved(folder):
    times = [0.0]
    for name in ('settings.json', 'schedule.json', 'riwaq-study.json', 'lockin.json', 'alarms.json', 'emergency.json'):
        try: times.append(os.path.getmtime(os.path.join(folder, name)))
        except OSError: pass
    return max(times)

def get_app_dir():
    """يختار مجلد البيانات اللي فيه محتوى أكتر (NexaGuard أو Riwaq) ويقرا ويحفظ فيه."""
    explicit = _env('RIWAQ_DATA_DIR') or _env('NEXAGUARD_DATA_DIR')
    bases = [b for b in (_env('APPDATA'), _env('LOCALAPPDATA')) if b]
    target = os.path.join(bases[0], 'Riwaq') if bases else os.path.join(os.path.expanduser('~'), 'AppData', 'Roaming', 'Riwaq')
    legacy = [os.path.join(b, 'LockIn') for b in bases] + [os.path.join(b, 'NexaGuard') for b in bases]
    old = [os.path.join(b, 'Riwaq') for b in bases] + legacy + [os.path.join(os.path.dirname(SELF), 'RiwaqData'), os.path.join(os.path.expanduser('~'), 'RiwaqData'), os.path.join(os.path.expanduser('~'), 'LockInData')]
    cands = [explicit] if explicit else [target]
    def amount(d):
        total = 0
        for n in ('settings.json', 'schedule.json', 'riwaq-study.json', 'lockin.json', 'alarms.json', 'tasks.json', 'notes.txt'):
            try: total += os.path.getsize(os.path.join(d, n))
            except OSError: pass
        return total
    known = [os.path.join(b, 'NexaGuard') for b in bases] + old
    cands += sorted([d for d in known if amount(d) > 0], key=amount, reverse=True)
    cands += [target] + [os.path.join(os.path.expanduser('~'), 'NexaGuardData')]
    for c in cands:
        try:
            os.makedirs(c, exist_ok=True)
            # Migrate old settings into the new Riwaq AppData folder, preserving originals and newer files.
            if os.path.normcase(os.path.abspath(c)) == os.path.normcase(os.path.abspath(target)):
                legacy_li = os.path.join(c, 'lockin.json'); renamed_li = os.path.join(c, 'riwaq-study.json')
                if os.path.isfile(legacy_li) and not os.path.exists(renamed_li):
                    try: shutil.copy2(legacy_li, renamed_li)
                    except OSError: pass
                for legacy_dir in old:
                    if os.path.abspath(legacy_dir) == os.path.abspath(c) or not os.path.isdir(legacy_dir): continue
                    for fn in os.listdir(legacy_dir):
                        src, dst = os.path.join(legacy_dir, fn), os.path.join(c, 'riwaq-study.json' if fn.lower() == 'lockin.json' else fn)
                        if os.path.isfile(src) and (not os.path.exists(dst) or os.path.getsize(dst) == 0):
                            try: shutil.copy2(src, dst)
                            except OSError: pass
            tf = os.path.join(c, 'write-test.tmp')
            with open(tf, 'w', encoding='utf-8') as f: f.write('ok')
            os.remove(tf); return c
        except OSError: continue
    return None

APP_DIR = get_app_dir()

def _real_lock_pending(d):
    if os.path.exists(os.path.join(d, 'state.json')): return True
    try:
        with open(os.path.join(d, 'emergency.json'), 'r', encoding='utf-8-sig') as f: e = json.load(f)
        return bool(e.get('Active')) and dtm.date.fromisoformat(e['EndDate']) >= dtm.date.today()
    except Exception: return False

def _make_safe_dir(real):
    d = os.path.join(real, 'safe-demo'); os.makedirs(d, exist_ok=True)
    for n in ('settings.json', 'schedule.json', 'riwaq-study.json', 'lockin.json'):
        src, dst = os.path.join(real, n), os.path.join(d, n)
        if os.path.exists(src) and not os.path.exists(dst):
            try: shutil.copyfile(src, dst)
            except OSError: pass
    return d

if SAFE and APP_DIR:
    if '--restore' in sys.argv or _real_lock_pending(APP_DIR): SAFE = False
    else: APP_DIR = _make_safe_dir(APP_DIR)

def P(name): return os.path.join(APP_DIR or '.', name)
STATE_FILE, BACKUP_FILE, SETTINGS_FILE = P('state.json'), P('sys-backup.json'), P('settings.json')
SCHEDULE_FILE, ALARMS_FILE, TASKS_FILE = P('schedule.json'), P('alarms.json'), P('tasks.json')
ALARM_WAV, ADHAN_WAV, LOG_FILE, DISTRACT_LOG = P('alarm_soft.wav'), P('adhan_soft.wav'), P('study-log.csv'), P('distract-log.csv')
ALERT_WAV = P('alert_soft.wav')
NOTES_FILE, WATCH_PID_FILE, FW_BACKUP, STUDY_PROFILE = P('notes.txt'), P('watch.pid'), P('fw-backup.json'), P('study-profile')
FIRST_RUN_FILE, PRAYER_CACHE_FILE, HADITH_SEEN_FILE = P('first_run_v3.json'), P('prayer_cache.json'), P('hadith_seen.json')
CITY_FILE, TASBEEH_COUNT_FILE = P('city.json'), P('tasbeeh_count.json')
PRAYER_LOG_FILE, SUNNAH_LOG_FILE = P('prayer_log.json'), P('sunnah_log.json')
QURAN_STATE_FILE, SURAH_PAGES_FILE = P('quran_state.json'), P('surah_pages.json')
EMG_FILE = P('emergency.json')
QURAN_IMG_DIR, ADHAN_DIR = P('quran_mushaf_png'), P('adhan')
DEBUG_PORT = 47654
for _d in (ADHAN_DIR, QURAN_IMG_DIR):
    try: os.makedirs(_d, exist_ok=True)
    except Exception: pass
YT_IDS = {}; UIREF = {'parent': None, 'lock_win': None, 'full_app': None}
PHONE_BRIDGE = None

def dbg(m):
    try:
        lf = P('save-debug.log')
        if os.path.exists(lf) and os.path.getsize(lf) > 200000: os.remove(lf)
        with open(lf, 'a', encoding='utf-8') as f: f.write('%s  %s\n' % (dtm.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), m))
    except Exception: pass

def load_json(path, default=None, backup=True):
    for p in ([path, path + '.bak'] if backup else [path]):
        try:
            with open(p, 'r', encoding='utf-8-sig') as f: raw = f.read()
            if raw.strip(): return json.loads(raw)
        except Exception: continue
    return default

_save_err_shown = [False]
def save_json(obj, path, backup=True):
    try:
        d = os.path.dirname(path)
        if d: os.makedirs(d, exist_ok=True)
        data = json.dumps(obj, ensure_ascii=False, indent=2)
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f: f.write(data); f.flush(); os.fsync(f.fileno())
        for _ in range(5):
            try: os.replace(tmp, path); break
            except PermissionError: time.sleep(0.05)
        else:
            with open(path, 'w', encoding='utf-8') as f: f.write(data); f.flush()
            try: os.remove(tmp)
            except OSError: pass
        if backup:
            try: shutil.copyfile(path, path + '.bak')
            except Exception: pass
        return True
    except Exception as e:
        dbg('FAILED %s: %s' % (path, e))
        if not _save_err_shown[0]:
            _save_err_shown[0] = True
            if QtWidgets.QApplication.instance(): show_msg('FAILED: %s\n%s' % (path, e), 'error')
        return False

def delete_json(path):
    for p in (path, path + '.bak', path + '.tmp'):
        try: os.remove(p)
        except OSError: pass

def any_lock_running():
    lw = UIREF.get('lock_win')
    if lw is not None and _qt_valid(lw) and getattr(lw, 'active', False): return True
    return os.path.exists(STATE_FILE) or (emg_active() and emg_day_info()['started'])

GAME_EXES = {
    'valorant-win64-shipping.exe', 'fortniteclient-win64-shipping.exe', 'cs2.exe', 'csgo.exe', 'dota2.exe', 'league of legends.exe', 'gta5.exe', 'gtav.exe',
    'robloxplayerbeta.exe', 'tslgame.exe', 'r5apex.exe', 'overwatch.exe', 'rocketleague.exe', 'eldenring.exe', 'witcher3.exe', 'cyberpunk2077.exe',
    'eafc24.exe', 'eafc25.exe', 'fc25.exe', 'fc26.exe', 'fifa23.exe', 'fifa22.exe', 'pes2021.exe', 'efootball.exe', 'genshinimpact.exe', 'yuanshen.exe',
    'rainbowsix.exe', 'rainbowsix_vulkan.exe', 'minecraft.windows.exe', 'brawlhalla.exe', 'among us.exe', 'fallguys_client_game.exe', 'warzone.exe',
    'hd-player.exe', 'dnplayer.exe', 'aow_exe.exe', 'ldplayer.exe', 'bluestacks.exe', 'nfs.exe', 'needforspeedheat.exe', 'forzahorizon5.exe', 'rdr2.exe',
}
GAME_DIRS = ('\\steamapps\\', '\\epic games\\', '\\riot games\\', '\\origin games\\', '\\ea games\\', '\\ubisoft game launcher\\', '\\battle.net\\',
             '\\gog galaxy\\games\\', '\\xboxgames\\', '\\rockstar games\\', '\\garena\\', '\\games\\')
_GAME_CACHE = {'t': 0.0, 'v': False}

def _exe_of_pid(pid):
    try:
        k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        k32.OpenProcess.restype = ctypes.c_void_p; k32.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
        k32.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
        k32.CloseHandle.argtypes = [ctypes.c_void_p]
        h = k32.OpenProcess(0x1000, 0, int(pid))
        if not h: return ''
        try:
            buf = ctypes.create_unicode_buffer(1024); n = ctypes.c_ulong(1024)
            return buf.value if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ''
        finally: k32.CloseHandle(h)
    except Exception: return ''

def _is_fullscreen_or_game_raw():
    if not IS_WIN: return False
    try:
        st = ctypes.c_int(0)
        if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(st)) == 0:
            if st.value in (2, 3, 4, 7): return True
    except Exception: pass
    try:
        u = ctypes.windll.user32; hwnd = u.GetForegroundWindow()
        if not hwnd: return False
        pid = ctypes.c_ulong(); u.GetWindowThreadProcessId(ctypes.c_void_p(hwnd), ctypes.byref(pid))
        if pid.value == os.getpid(): return False
        cls = ctypes.create_unicode_buffer(64); u.GetClassNameW(ctypes.c_void_p(hwnd), cls, 64)
        if cls.value in ('Progman', 'WorkerW', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd'): return False
        path = _exe_of_pid(pid.value).lower()
        if path:
            if os.path.basename(path) in GAME_EXES: return True
            if any(d in path for d in GAME_DIRS): return True
        rc = ctypes.wintypes.RECT()
        if not u.GetWindowRect(ctypes.c_void_p(hwnd), ctypes.byref(rc)): return False
        mon = u.MonitorFromWindow(ctypes.c_void_p(hwnd), 2)
        class MONITORINFO(ctypes.Structure):
            _fields_ = [('cbSize', ctypes.wintypes.DWORD), ('rcMonitor', ctypes.wintypes.RECT),
                        ('rcWork', ctypes.wintypes.RECT), ('dwFlags', ctypes.wintypes.DWORD)]
        mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
        if u.GetMonitorInfoW(ctypes.c_void_p(mon), ctypes.byref(mi)):
            mr = mi.rcMonitor
            if rc.left <= mr.left + 2 and rc.top <= mr.top + 2 and rc.right >= mr.right - 2 and rc.bottom >= mr.bottom - 2:
                return True
    except Exception: pass
    return False

def is_fullscreen_or_game():
    '''True لو فيه لعبة أو شاشة كاملة قدامك — الإشعارات ما بتظهرش وقتها (النتيجة بتتخزن ثانية ونص)'''
    now = time.monotonic()
    if now - _GAME_CACHE['t'] > 1.5:
        _GAME_CACHE['v'] = _is_fullscreen_or_game_raw(); _GAME_CACHE['t'] = now
    return _GAME_CACHE['v']

class _UiInvoker(QtCore.QObject):
    _sig = QtCore.Signal(object)
    def __init__(self):
        super().__init__(); self._sig.connect(self._run, QtCore.Qt.QueuedConnection)
    @QtCore.Slot(object)
    def _run(self, fn):
        try: fn()
        except RuntimeError: pass
        except Exception as e: dbg('ui_post err %r' % e)
    def post(self, fn): self._sig.emit(fn)

_UI_INVOKER = None
REMINDERS = None

def pick_win11_font():
    try:
        fams = set(QtGui.QFontDatabase.families())
        for f in ('Segoe UI Variable Text', 'Segoe UI Variable', 'Segoe UI', 'Tahoma'):
            if f in fams: return f
    except Exception: pass
    return 'Segoe UI'

def build_qss():
    gradients = {
        'aurora': 'stop:0 #092f3f, stop:0.48 #27346d, stop:1 #512e61',
        'ocean': 'stop:0 #052f48, stop:0.55 #075b70, stop:1 #163e78',
        'sunset': 'stop:0 #5b2442, stop:0.5 #713e59, stop:1 #243b68',
        'forest': 'stop:0 #123a32, stop:0.52 #245747, stop:1 #263d59',
        'illustration': 'stop:0 #18234c, stop:0.52 #44305d, stop:1 #13515a',
        'photo': 'stop:0 #111827, stop:1 #29334c'
    }
    if BG_STYLE == 'illustration' and os.path.isfile(BG_ART):
        art = BG_ART.replace('\\','/').replace(' ','%20')
        APP_BG = f'background-image: url("{art}"); background-position: center; background-repeat: no-repeat; background-attachment: fixed; background-color: #111827'
    elif BG_STYLE == 'photo' and BG_IMAGE and os.path.isfile(BG_IMAGE):
        safe_img = BG_IMAGE.replace('\\','/').replace(' ','%20')
        APP_BG = f'background-image: url("{safe_img}"); background-position: center; background-repeat: no-repeat; background-attachment: fixed; background-color: #111827'
    else:
        APP_BG = 'background: qlineargradient(x1:0,y1:0,x2:1,y2:1,' + gradients.get(BG_STYLE, gradients['aurora']) + ')'
    return f"""
    QMainWindow, QDialog, QWidget#RootWin {{ {APP_BG}; color: {N['TextMain']}; font-family: "{FONT}", "Segoe UI", "Tahoma", sans-serif; }}
    QWidget {{ color: {N['TextMain']}; font-family: "{FONT}", "Segoe UI", "Tahoma", sans-serif; }}
    QLabel {{ background: transparent; }}
    QFrame#HeaderBar, QFrame#SideBar {{ background-color: rgba(13, 21, 38, 170); border: none; }}
    QFrame#Card {{ background-color: rgba(14, 22, 38, 155); border: 1px solid rgba(151, 190, 255, 100); border-radius: 14px; }}
    QFrame#RowCard {{ background-color: rgba(12, 20, 34, 115); border: 1px solid rgba(155, 190, 255, 75); border-radius: 10px; }}
    QFrame#HighlightCard {{ background-color: rgba(12, 20, 34, 145); border: 1px solid {N['Green']}; border-radius: 12px; }}
    QFrame#AccentLine {{ border-top-left-radius: 12px; border-top-right-radius: 12px; border: none; }}
    QFrame#LockRoot {{ {APP_BG}; }}
    QPushButton {{ background-color: {N['BgInput']}; color: {N['Green']}; border: 1px solid {N['Line']}; border-radius: 10px; padding: 6px 12px; font-weight: bold; }}
    QPushButton:hover {{ border-color: {N['Green']}; background-color: {N['BgPanel']}; }}
    QPushButton:pressed {{ background-color: {N['Green']}; color: {N['BgDark']}; }}
    QPushButton:disabled {{ opacity: 0.45; color: {N['TextDim']}; border-color: {N['Line']}; }}
    QPushButton#NavBtn {{ background-color: transparent; color: {N['TextMain']}; border: none; border-radius: 10px; padding: 9px 10px; text-align: {'right' if LANG == 'ar' else 'left'}; font-size: 10.5pt; font-weight: bold; }}
    QPushButton#NavBtn:hover {{ background-color: {N['BgInput']}; }}
    QPushButton#NavBtn[active="true"] {{ background-color: {N['BgInput']}; color: {N['Green']}; }}
    QPushButton#SideTabBtn {{ background-color: {N['BgInput']}; color: {N['TextDim']}; border: 1px solid transparent; border-radius: 10px; padding: 8px 8px; font-weight: bold; font-size: 9.5pt; }}
    QPushButton#SideTabBtn:hover {{ color: {N['TextMain']}; border-color: {N['Line']}; }}
    QPushButton#SideTabBtn[active="true"] {{ background-color: {N['BgPanel']}; color: {N['Green']}; border: 1px solid {N['Green']}; }}
    QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit {{ background-color: {N['BgInput']}; color: {N['Green']}; border: 1px solid {N['Line']}; border-radius: 9px; padding: 5px 10px; selection-background-color: {N['Green']}; selection-color: {N['BgDark']}; }}
    QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus {{ border: 1px solid {N['Green']}; }}
    QComboBox::drop-down, QDateEdit::drop-down {{ border: none; width: 24px; }}
    QComboBox QAbstractItemView {{ background-color: {N['BgInput']}; color: {N['Green']}; border: 1px solid {N['Line']}; border-radius: 8px; selection-background-color: {N['Green']}; selection-color: {N['BgDark']}; outline: none; padding: 4px; }}
    QSpinBox::up-button, QSpinBox::down-button, QTimeEdit::up-button, QTimeEdit::down-button {{ background: transparent; border: none; width: 18px; }}
    QListWidget {{ background-color: {N['BgInput']}; color: {N['Cyan']}; border: 1px solid {N['Line']}; border-radius: 10px; padding: 4px; outline: none; }}
    QListWidget::item {{ border-radius: 7px; padding: 5px 8px; }}
    QListWidget::item:selected {{ background-color: {N['Green']}; color: {N['BgDark']}; }}
    QSlider {{ background: transparent; }}
    QSlider::groove:horizontal {{ height: 5px; border-radius: 2px; background: {N['Line']}; }}
    QSlider::handle:horizontal {{ width: 13px; margin: -5px 0; border-radius: 6px; background: {N['Green']}; }}
    QCheckBox {{ spacing: 8px; background: transparent; font-weight: bold; }}
    QCheckBox::indicator {{ width: 17px; height: 17px; border-radius: 5px; border: 1px solid {N['Line']}; background-color: {N['BgInput']}; }}
    QCheckBox::indicator:checked {{ background-color: {N['Green']}; border-color: {N['Green']}; }}
    QTabWidget::pane {{ background-color: {N['BgPanel']}; border: 1px solid {N['Line']}; border-radius: 12px; top: -1px; }}
    QTabBar::tab {{ background-color: {N['BgInput']}; color: {N['TextDim']}; border: 1px solid {N['Line']}; border-radius: 8px; padding: 6px 14px; margin: 2px; font-weight: bold; }}
    QTabBar::tab:selected {{ background-color: {N['BgPanel']}; color: {N['Green']}; border-color: {N['Green']}; }}
    QProgressBar {{ background-color: {N['BgInput']}; border: none; border-radius: 6px; min-height: 10px; max-height: 12px; text-align: center; }}
    QProgressBar::chunk {{ background-color: {N['Green']}; border-radius: 6px; }}
    QScrollArea, QScrollArea > QWidget > QWidget {{ border: none; background-color: transparent; }}
    QStackedWidget, QStackedWidget > QWidget {{ background-color: transparent; }}
    QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {N['Line']}; border-radius: 4px; min-height: 24px; }}
    QScrollBar::handle:vertical:hover {{ background: {N['TextDim']}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical, QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; height: 0px; }}
    QScrollBar:horizontal {{ background: transparent; height: 8px; margin: 2px; }}
    QScrollBar::handle:horizontal {{ background: {N['Line']}; border-radius: 4px; min-width: 24px; }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal, QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: none; width: 0px; }}
    QMenu {{ background-color: {N['BgPanel']}; color: {N['TextMain']}; border: 1px solid {N['Line']}; border-radius: 10px; padding: 6px; }}
    QMenu::item {{ padding: 7px 18px; border-radius: 6px; }}
    QMenu::item:selected {{ background-color: {N['BgInput']}; color: {N['Green']}; }}
    """

def scroll_wrap(inner):
    sa = QtWidgets.QScrollArea(); sa.setWidgetResizable(True); sa.setFrameShape(QtWidgets.QFrame.NoFrame)
    sa.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff); sa.setWidget(inner); return sa

def make_dialog_scroll(dlg, w, h):
    """ينقل محتوى النافذة جوه منطقة بتنزل ببكرة الماوس ويصغّرها على قد الشاشة."""
    inner = QtWidgets.QWidget(); inner.setLayout(dlg.layout())
    outer = QtWidgets.QVBoxLayout(dlg); outer.setContentsMargins(0, 0, 0, 0); outer.addWidget(scroll_wrap(inner))
    scr = QtWidgets.QApplication.primaryScreen().availableGeometry()
    dlg.resize(min(w, scr.width() - 40), min(h, scr.height() - 80))

def ensure_qapp():
    global FONT, _UI_INVOKER, REMINDERS
    app = QtWidgets.QApplication.instance()
    if app is None:
        try: QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
        except Exception: pass
        app = QtWidgets.QApplication(sys.argv); app.setStyle('Fusion'); app.setQuitOnLastWindowClosed(False)
        FONT = pick_win11_font(); f = QtGui.QFont(FONT, 10); f.setStyleStrategy(QtGui.QFont.PreferAntialias); app.setFont(f)
        _UI_INVOKER = _UiInvoker(); REMINDERS = ReminderCenter()
    return app

def set_win_dark_bar(w, dark=True):
    if not IS_WIN or w is None: return
    try:
        hwnd = int(w.winId()); val = ctypes.c_int(1 if dark else 0)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), 20, ctypes.byref(val), ctypes.sizeof(val))
    except Exception: pass

def apply_qpalette(app):
    pal = QtGui.QPalette()
    bg, panel, inp = QtGui.QColor(N['BgDark']), QtGui.QColor(N['BgPanel']), QtGui.QColor(N['BgInput'])
    txt, dim, acc = QtGui.QColor(N['TextMain']), QtGui.QColor(N['TextDim']), QtGui.QColor(N['Green'])
    for role, col in ((QtGui.QPalette.Window, bg), (QtGui.QPalette.WindowText, txt), (QtGui.QPalette.Base, inp),
                      (QtGui.QPalette.AlternateBase, panel), (QtGui.QPalette.ToolTipBase, panel), (QtGui.QPalette.ToolTipText, txt),
                      (QtGui.QPalette.Text, txt), (QtGui.QPalette.Button, inp), (QtGui.QPalette.ButtonText, txt),
                      (QtGui.QPalette.BrightText, acc), (QtGui.QPalette.Highlight, acc), (QtGui.QPalette.HighlightedText, bg),
                      (QtGui.QPalette.PlaceholderText, dim)):
        pal.setColor(role, col)
    app.setPalette(pal)

def apply_qapp_style():
    app = ensure_qapp(); apply_qpalette(app)
    app.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
    app.setStyleSheet(build_qss())

def ui_post(fn):
    if _UI_INVOKER is not None: _UI_INVOKER.post(fn)

def _visible_parent():
    p = UIREF['parent']
    try: return p if (p is not None and _qt_valid(p) and p.isVisible()) else None
    except Exception: return None

def _bring_to_front(dlg):
    dlg.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.CustomizeWindowHint | QtCore.Qt.WindowTitleHint)
    def _top():
        try:
            if not _qt_valid(dlg): return
            if IS_WIN:
                try: ctypes.windll.user32.AllowSetForegroundWindow(-1)
                except Exception: pass
            dlg.showNormal(); dlg.raise_(); dlg.activateWindow()
            QtWidgets.QApplication.alert(dlg, 0)
            if IS_WIN:
                hwnd = int(dlg.winId())
                ctypes.windll.user32.SetWindowPos(ctypes.c_void_p(hwnd), ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0043)
                ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
        except Exception: pass
    QtCore.QTimer.singleShot(40, _top); QtCore.QTimer.singleShot(200, _top)

def show_msg(text, icon='info'):
    ensure_qapp()
    box = QtWidgets.QMessageBox(_visible_parent())
    box.setWindowTitle(APP_NAME); box.setText(T(text))
    box.setIcon({'info': QtWidgets.QMessageBox.Information, 'warning': QtWidgets.QMessageBox.Warning, 'error': QtWidgets.QMessageBox.Critical}.get(icon, QtWidgets.QMessageBox.Information))
    box.setStandardButtons(QtWidgets.QMessageBox.Ok)
    box.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
    box.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)
    box.exec()

def ask_yes_no(text):
    ensure_qapp()
    box = QtWidgets.QMessageBox(_visible_parent())
    box.setWindowTitle(APP_NAME); box.setText(T(text)); box.setIcon(QtWidgets.QMessageBox.Question)
    box.setStandardButtons(QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No); box.setDefaultButton(QtWidgets.QMessageBox.Yes)
    box.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
    box.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)
    return box.exec() == QtWidgets.QMessageBox.Yes

def to_ascii_digits(s): return str(s).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
def fmt_12h(hh, mm, ss=None):
    ap = ('AM' if int(hh) < 12 else 'PM') if LANG == 'en' else ('ص' if int(hh) < 12 else 'م')
    h12 = int(hh) % 12 or 12
    return ('%02d:%02d:%02d %s' % (h12, int(mm), int(ss), ap)) if ss is not None else ('%02d:%02d %s' % (h12, int(mm), ap))
def fmt_str_12h(t_str):
    try: hh, mm = map(int, t_str.split(':')[:2]); return fmt_12h(hh, mm)
    except Exception: return t_str
def normalize_url(u):
    u = (u or '').strip()
    return '' if not u else (u if re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*://', u) else 'https://' + u)
def get_domain(u):
    u = normalize_url(u)
    if not u: return None
    try: h = urllib.parse.urlparse(u).hostname
    except Exception: return None
    if not h: return None
    try: h = h.encode('idna').decode('ascii')
    except Exception: pass
    return (h[4:] if h.startswith('www.') else h).lower()
def get_allow_entry(u):
    d = get_domain(u)
    if not d: return None
    try: path = urllib.parse.urlparse(normalize_url(u)).path.rstrip('/')
    except Exception: path = ''
    return d + path if path and path != '/' else d
def normalize_ar(s): return '' if s is None else re.sub(r'\s+', '', re.sub('[أإآ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')).strip()
def split_list(text): return [x.strip() for x in re.split(r'[,،;\s]+', text or '') if x.strip()]
def get_playlist_id(url):
    url = normalize_url(url); m = re.search(r'[?&]list=([A-Za-z0-9_-]+)', url)
    if m: return m.group(1)
    raw = (url or '').strip(); return raw if re.match(r'^[A-Za-z0-9_-]{10,}$', raw) else None

PL_CACHE_FILE, PL_PROGRESS_FILE = P('playlist_cache.json'), P('playlist_progress.json')
_UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
       'Accept-Language': 'ar,ar-EG;q=0.9,en-US;q=0.8,en;q=0.7', 'Cookie': 'CONSENT=YES+1; SOCS=CAI'}
def _http(url, data=None, headers=None, timeout=15):
    h = dict(_UA); h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout).read().decode('utf-8', 'replace')
def _walk(o, key):
    if isinstance(o, dict):
        if key in o: yield o[key]
        for v in o.values(): yield from _walk(v, key)
    elif isinstance(o, list):
        for v in o: yield from _walk(v, key)
def _initial_data(html_s):
    m = re.search(r'ytInitialData\s*=\s*', html_s)
    if not m: return None
    try: return json.JSONDecoder().raw_decode(html_s[m.end():])[0]
    except Exception: return None
def _txt(t):
    if isinstance(t, str): return t
    if not isinstance(t, dict): return ''
    if t.get('content'): return str(t['content'])
    if t.get('simpleText'): return str(t['simpleText'])
    return ''.join(str(r.get('text', '')) for r in (t.get('runs') or []) if isinstance(r, dict))
def _published_timestamp(text):
    text = str(text or '').strip().lower()
    if not text: return 0
    try:
        return dtm.datetime.fromisoformat(text.replace('z', '+00:00')).timestamp()
    except Exception: pass
    m = re.search(r'(\d+)\s*(second|minute|hour|day|week|month|year)s?\s+ago', text)
    if m:
        n = int(m.group(1)); unit = m.group(2)
        days = {'second': 0, 'minute': 0, 'hour': 0, 'day': 1, 'week': 7, 'month': 30, 'year': 365}[unit] * n
        secs = {'second': 1, 'minute': 60, 'hour': 3600}.get(unit, 0) * n
        return time.time() - days * 86400 - secs
    m = re.search(r'\u0645\u0646\u0630\s*(\d+)\s*(\u062B\u0627\u0646\u064A\u0629|\u062B\u0648\u0627\u0646|\u062F\u0642\u064A\u0642\u0629|\u062F\u0642\u0627\u0626\u0642|\u0633\u0627\u0639\u0629|\u0633\u0627\u0639\u0627\u062A|\u064A\u0648\u0645|\u0623\u064A\u0627\u0645|\u0623\u0633\u0628\u0648\u0639|\u0623\u0633\u0627\u0628\u064A\u0639|\u0627\u0633\u0628\u0648\u0639|\u0634\u0647\u0631|\u0623\u0634\u0647\u0631|\u0633\u0646\u0629|\u0633\u0646\u0648\u0627\u062A)', text)
    if not m: return 0
    n = int(m.group(1)); unit = m.group(2)
    if '\u0633\u0646' in unit: days = 365 * n
    elif '\u0634\u0647\u0631' in unit: days = 30 * n
    elif '\u0633\u0628\u0648\u0639' in unit or '\u0627\u0633\u0628\u0648\u0639' in unit: days = 7 * n
    elif '\u064A\u0648\u0645' in unit or '\u0623\u064A\u0627\u0645' in unit: days = n
    else: days = 0
    secs = 3600 if '\u0633\u0627\u0639' in unit else (60 if '\u062F\u0642\u064A' in unit else 1)
    return time.time() - days * 86400 - (secs * n if not days else 0)
def _pl_items(data):
    out, tok, seen = [], None, set()
    def add(vid, title):
        if vid and vid not in seen and re.match(r'^[A-Za-z0-9_-]{6,20}$', vid):
            seen.add(vid); out.append(dict(Id=vid, Title=str(title or vid), Url='https://www.youtube.com/watch?v=' + vid))
    for key in ('playlistVideoRenderer', 'playlistPanelVideoRenderer'):
        for r in _walk(data, key):
            if isinstance(r, dict):
                add(r.get('videoId'), _txt(r.get('title')))
                if out and r.get('videoId') == out[-1].get('Id'):
                    out[-1]['PublishedText'] = _txt(r.get('publishedTimeText') or r.get('videoPublishedTimeText'))
                    out[-1]['PublishedTs'] = _published_timestamp(out[-1]['PublishedText'])
    for r in _walk(data, 'lockupViewModel'):
        if not isinstance(r, dict) or r.get('contentType') not in (None, 'LOCKUP_CONTENT_TYPE_VIDEO'): continue
        title = ''
        for m in _walk(r.get('metadata') or {}, 'title'):
            title = _txt(m)
            if title: break
        add(r.get('contentId'), title)
        if out and r.get('contentId') == out[-1].get('Id'):
            out[-1]['PublishedText'] = _txt(r.get('publishedTimeText') or r.get('videoPublishedTimeText'))
            out[-1]['PublishedTs'] = _published_timestamp(out[-1]['PublishedText'])
    for c in _walk(data, 'continuationItemRenderer'):
        if not isinstance(c, dict): continue
        for cmd in _walk(c, 'continuationCommand'):
            t = cmd.get('token') if isinstance(cmd, dict) else None
            if t: tok = t
    return out, tok
_PUB_KEY = 'AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8'
def _browse_pages(vids, tok, key, cv, seen):
    pages, empty = 0, 0
    while tok and pages < 400:
        pages += 1
        body = json.dumps({'context': {'client': {'clientName': 'WEB', 'clientVersion': cv, 'hl': 'ar'}}, 'continuation': tok}).encode('utf-8')
        try: resp = json.loads(_http('https://www.youtube.com/youtubei/v1/browse?key=%s&prettyPrint=false' % key, data=body, headers={'Content-Type': 'application/json'}, timeout=20))
        except Exception:
            try: time.sleep(1); resp = json.loads(_http('https://www.youtube.com/youtubei/v1/browse?key=%s&prettyPrint=false' % key, data=body, headers={'Content-Type': 'application/json'}, timeout=25))
            except Exception: break
        items, ntok = _pl_items(resp)
        fresh = [i for i in items if i['Id'] not in seen]
        for i in fresh: seen.add(i['Id'])
        vids += fresh; empty = 0 if fresh else empty + 1
        if empty >= 2 or ntok == tok: break
        tok = ntok
    return vids
def _fetch_via_html(pid):
    ht = _http('https://www.youtube.com/playlist?list=%s&hl=ar' % pid, timeout=20)
    data = _initial_data(ht); km = re.search(r'"INNERTUBE_API_KEY"\s*:\s*"([^"]+)"', ht); cm = re.search(r'"INNERTUBE_CLIENT_VERSION"\s*:\s*"([^"]+)"', ht)
    key, cv = (km.group(1) if km else _PUB_KEY), (cm.group(1) if cm else '2.20241126.01.00')
    if not data: return [], key, cv
    vids, tok = _pl_items(data); seen = set(v['Id'] for v in vids)
    return _browse_pages(vids, tok, key, cv, seen), key, cv
def _fetch_via_api(pid, key=_PUB_KEY, cv='2.20241126.01.00'):
    body = json.dumps({'context': {'client': {'clientName': 'WEB', 'clientVersion': cv, 'hl': 'ar'}}, 'browseId': 'VL' + pid}).encode('utf-8')
    resp = json.loads(_http('https://www.youtube.com/youtubei/v1/browse?key=%s&prettyPrint=false' % key, data=body, headers={'Content-Type': 'application/json'}, timeout=20))
    vids, tok = _pl_items(resp); seen = set(v['Id'] for v in vids)
    return _browse_pages(vids, tok, key, cv, seen)
def _fetch_via_watch(pid):
    ht = _http('https://www.youtube.com/watch?list=%s&hl=ar' % pid, timeout=20); data = _initial_data(ht)
    if not data: return []
    for pl in _walk(data, 'playlist'):
        if isinstance(pl, dict) and pl.get('playlistId') == pid and pl.get('contents'): return _pl_items(pl.get('contents'))[0]
    return []
def fetch_playlist_full(pid):
    best, key, cv = [], _PUB_KEY, '2.20241126.01.00'
    try: best, key, cv = _fetch_via_html(pid)
    except Exception as e: dbg('playlist html fail: %r' % e)
    if len(best) <= 100:
        for fn in (lambda: _fetch_via_api(pid, key, cv), lambda: _fetch_via_api(pid), lambda: _fetch_via_watch(pid)):
            try: r = fn()
            except Exception as e: dbg('playlist alt fail: %r' % e); r = []
            if len(r) > len(best): best = r
    return best
def _rss_videos(pid):
    try:
        req = urllib.request.Request('https://www.youtube.com/feeds/videos.xml?playlist_id=' + pid, headers={'User-Agent': 'Mozilla/5.0'})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=10).read())
    except Exception: return []
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}; out = []
    for e in root.findall('a:entry', ns):
        v = e.find('yt:videoId', ns); t = e.find('a:title', ns)
        if v is not None and v.text: out.append(dict(Id=v.text, Title=t.text if t is not None else v.text, Url='https://www.youtube.com/watch?v=' + v.text))
    return out
def get_playlist_videos(pid, cache_only=False):
    if not pid: return []
    cache = load_json(PL_CACHE_FILE, {}, backup=False) or {}
    if not isinstance(cache, dict): cache = {}
    if not cache_only:
        vids = []
        try: vids = fetch_playlist_full(pid)
        except Exception: vids = []
        rss = [] if vids else _rss_videos(pid); vids = vids or rss
        if vids:
            old = cache.get(pid) or []
            if len(old) > len(vids) and (rss or len(vids) <= 15): vids = old
            cache[pid] = [dict(Id=v['Id'], Title=v['Title'], Published=v.get('Published') or v.get('PublishedText') or '', PublishedTs=v.get('PublishedTs') or _published_timestamp(v.get('Published'))) for v in vids]
            cache.setdefault('_ts', {})[pid] = time.time(); save_json(cache, PL_CACHE_FILE, backup=False)
            return [dict(Id=v['Id'], Title=v['Title'], Published=v.get('Published') or v.get('PublishedText') or '', PublishedTs=v.get('PublishedTs') or _published_timestamp(v.get('Published')), Url='https://www.youtube.com/watch?v=' + v['Id']) for v in cache[pid]]
    old = cache.get(pid) or []
    return [dict(Id=v['Id'], Title=v.get('Title', v['Id']), Published=v.get('Published') or v.get('PublishedText') or '', PublishedTs=v.get('PublishedTs') or _published_timestamp(v.get('Published')), Url='https://www.youtube.com/watch?v=' + v['Id']) for v in old if isinstance(v, dict) and v.get('Id')]

def playlist_cache_fresh(pid, max_age=21600):
    cache = load_json(PL_CACHE_FILE, {}, backup=False) or {}
    return bool(cache.get(pid)) and (time.time() - float((cache.get('_ts') or {}).get(pid, 0)) < max_age)

class _FetchWorker(QtCore.QThread):
    done = QtCore.Signal(list)
    def __init__(self, pid): super().__init__(); self.pid = pid
    def run(self):
        try: res = get_playlist_videos(self.pid)
        except Exception: res = []
        self.done.emit(res)

def fetch_with_dialog(parent, pid):
    dlg = QtWidgets.QDialog(parent); dlg.setWindowTitle(APP_NAME); dlg.setModal(True); dlg.setFixedSize(360, 100)
    dlg.setWindowFlags(dlg.windowFlags() & ~QtCore.Qt.WindowCloseButtonHint | QtCore.Qt.WindowStaysOnTopHint)
    lay = QtWidgets.QVBoxLayout(dlg)
    l = QtWidgets.QLabel(T('جاري تحميل فيديوهات البلاي ليست...')); l.setAlignment(QtCore.Qt.AlignCenter)
    l.setStyleSheet(f'color: {N["Cyan"]}; font-weight: bold; font-size: 11pt;'); lay.addWidget(l)
    res_holder = [None]; worker = _FetchWorker(pid)
    def finished(v): res_holder[0] = v; dlg.accept()
    worker.done.connect(finished); QtCore.QTimer.singleShot(120000, dlg.accept); worker.start(); dlg.exec()
    if worker.isRunning(): worker.wait(500)
    return res_holder[0] if res_holder[0] is not None else get_playlist_videos(pid, cache_only=True)

def load_progress():
    d = load_json(PL_PROGRESS_FILE, {}, backup=False); return d if isinstance(d, dict) else {}
def save_progress(pid, vid):
    d = load_progress(); d[pid] = vid; save_json(d, PL_PROGRESS_FILE, backup=False)
def playlist_start_url(S):
    pls = S.get('Playlists') or []
    if not pls: return ''
    pid = pls[0]['Id']; ids = [v['Id'] for v in pls[0].get('Videos', [])]; last = (S.get('LastVid') or {}).get(pid) or load_progress().get(pid)
    vid = last if last in ids else (ids[0] if ids else '')
    return ('https://www.youtube.com/watch?v=%s&list=%s' % (vid, pid)) if vid else ('https://www.youtube.com/playlist?list=' + pid)
def fmt_time(sec): sec = max(0, math.ceil(sec)); return '%02d:%02d:%02d' % (sec // 3600, (sec % 3600) // 60, sec % 60)
def today_idx(): return (dtm.datetime.now().weekday() + 1) % 7
def new_secret_code(): c = string.ascii_uppercase + string.digits; return ''.join(random.SystemRandom().choice(c) for _ in range(CODE_LEN))
def reg_get(sub, name):
    if not winreg: return None
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub) as k: return winreg.QueryValueEx(k, name)[0]
    except OSError: return None
def reg_set(sub, name, val, kind=None):
    if not winreg: return
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, sub, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, name, 0, kind or (winreg.REG_DWORD if isinstance(val, int) else winreg.REG_SZ), val)
    except OSError as e: dbg('reg_set failed %s %s' % (sub, e))
def reg_del_val(sub, name):
    if not winreg: return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub, 0, winreg.KEY_SET_VALUE) as k: winreg.DeleteValue(k, name)
    except OSError: pass
def reg_del_tree(sub):
    if not winreg: return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try: child = winreg.EnumKey(k, 0)
                except OSError: break
                reg_del_tree(sub + '\\' + child)
    except OSError: return
    try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, sub)
    except OSError: pass
def reg_key_empty(sub):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub) as k: ns, nv, _ = winreg.QueryInfoKey(k); return ns == 0 and nv == 0
    except OSError: return False
def restore_reg_val(sub, name, prev):
    if prev is not None: reg_set(sub, name, int(prev), winreg.REG_DWORD if winreg else None)
    else: reg_del_val(sub, name)

def _schtasks(*args):
    try:
        r = subprocess.run(['schtasks'] + list(args), capture_output=True, text=True, timeout=25, creationflags=0x08000000)
        return r.returncode == 0
    except Exception: return False
def _task_xml(user):
    from xml.sax.saxutils import escape
    cmd = self_cmd('--tray', '--elevated')
    return ('<?xml version="1.0" encoding="UTF-16"?>\n<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
            '<RegistrationInfo><Description>Riwaq autostart</Description></RegistrationInfo>\n'
            '<Triggers><LogonTrigger><Enabled>true</Enabled><UserId>%(u)s</UserId><Delay>PT10S</Delay></LogonTrigger></Triggers>\n'
            '<Principals><Principal id="Author"><UserId>%(u)s</UserId><LogonType>InteractiveToken</LogonType><RunLevel>HighestAvailable</RunLevel></Principal></Principals>\n'
            '<Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>'
            '<StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><AllowHardTerminate>true</AllowHardTerminate><StartWhenAvailable>true</StartWhenAvailable>'
            '<ExecutionTimeLimit>PT0S</ExecutionTimeLimit><Enabled>true</Enabled></Settings>\n'
            '<Actions Context="Author"><Exec><Command>%(c)s</Command><Arguments>%(a)s</Arguments><WorkingDirectory>%(w)s</WorkingDirectory></Exec></Actions>\n</Task>\n'
            % dict(u=escape(user), c=escape(cmd[0]), a=escape(subprocess.list2cmdline(cmd[1:])), w=escape(os.path.dirname(SELF) or '.')))
def _whoami():
    try: return subprocess.run(['whoami'], capture_output=True, text=True, timeout=10, creationflags=0x08000000).stdout.strip()
    except Exception: return '%s\\%s' % (os.environ.get('USERDOMAIN', ''), os.environ.get('USERNAME', ''))
def create_logon_task():
    try:
        xp = P('autostart-task.xml')
        with open(xp, 'w', encoding='utf-16') as f: f.write(_task_xml(_whoami()))
        ok = _schtasks('/Create', '/TN', TASK_NAME, '/XML', xp, '/F')
        try: os.remove(xp)
        except OSError: pass
        return ok
    except Exception: return False
def sync_autostart(enabled):
    if SAFE or not winreg: return
    if enabled:
        ok = create_logon_task() if is_admin() else False
        if ok: reg_del_val(RUN_KEY, AUTOSTART_NAME)
        else: reg_set(RUN_KEY, AUTOSTART_NAME, subprocess.list2cmdline(self_cmd('--tray')), winreg.REG_SZ)
    else:
        reg_del_val(RUN_KEY, AUTOSTART_NAME); _schtasks('/Delete', '/TN', TASK_NAME, '/F')

def backup_system_state():
    if os.path.exists(BACKUP_FILE): return
    save_json(dict(PrevToast=(1 if reg_get(TOAST_KEY, 'ToastEnabled') in (None, 0) else reg_get(TOAST_KEY, 'ToastEnabled')), PrevTaskMgr=reg_get(SYSPOL_KEY, 'DisableTaskMgr'),
                   PrevRegTools=reg_get(SYSPOL_KEY, 'DisableRegistryTools'), PrevMmc=reg_get(MMC_KEY, 'RestrictToPermittedSnapins'),
                   PrevCmd=reg_get(WINPOL_KEY, 'DisableCMD')), BACKUP_FILE, backup=False)
def apply_system_restrictions():
    if SAFE or not winreg: return
    backup_system_state(); reg_set(TOAST_KEY, 'ToastEnabled', 0); reg_set(SYSPOL_KEY, 'DisableTaskMgr', 1)
    reg_set(SYSPOL_KEY, 'DisableRegistryTools', 1); reg_set(MMC_KEY, 'RestrictToPermittedSnapins', 1); reg_set(WINPOL_KEY, 'DisableCMD', 2)
def restore_system_restrictions():
    if SAFE: return
    bk = load_json(BACKUP_FILE, None, backup=False); g = (lambda k: bk.get(k)) if bk else (lambda k: None)
    if bk: restore_reg_val(TOAST_KEY, 'ToastEnabled', g('PrevToast'))
    restore_reg_val(SYSPOL_KEY, 'DisableTaskMgr', g('PrevTaskMgr')); restore_reg_val(SYSPOL_KEY, 'DisableRegistryTools', g('PrevRegTools'))
    restore_reg_val(MMC_KEY, 'RestrictToPermittedSnapins', g('PrevMmc')); restore_reg_val(WINPOL_KEY, 'DisableCMD', g('PrevCmd'))
    delete_json(BACKUP_FILE)
def set_list_key(sub, items):
    reg_del_tree(sub)
    for i, it in enumerate((x for x in items if x), 1): reg_set(sub, str(i), str(it), winreg.REG_SZ if winreg else None)
def yt_policy_lists(S):
    pls = [p for p in ((S or {}).get('Playlists') or []) if p.get('Id')]
    review_id = youtube_video_id((S or {}).get('ReviewUrl', '')) if S else ''
    if not pls and not review_id: return [], []
    block = ['youtube.com', 'youtu.be', 'youtube-nocookie.com', 'm.youtube.com', 'music.youtube.com']; allow = ['youtube.com/embed', 'youtube-nocookie.com/embed']
    if review_id: allow += ['youtube.com/watch?v=' + review_id + '*', 'youtu.be/' + review_id + '*']
    for p in pls:
        allow += ['youtube.com/playlist?list=' + p['Id']]
        for v in set([x['Id'] for x in p.get('Videos', []) if isinstance(x, dict) and x.get('Id')] + list(YT_IDS.get(p['Id'], ()))):
            allow += ['youtube.com/watch?v=%s&list=%s' % (v, p['Id'])]
    return block, allow
def apply_browser_policies(browser, domains, S=None):
    if SAFE or not winreg: return
    yb, ya = yt_policy_lists(S); allow = []
    for e in domains or []:
        host, rest = _entry_parts(e)
        if ya and (YT_HOST_RX.search(host) or host == 'youtu.be'): continue
        allow.append(host + rest.split('@')[0])
    yb = ['*', 'devtools://*'] + yb; ya = list(dict.fromkeys(allow + ya))
    for key in BROWSERS[browser]['RegKeys']:
        set_list_key(key + r'\URLBlocklist', yb + ['chrome://settings*', 'chrome://extensions*', 'chrome://flags*', 'edge://settings*', 'edge://extensions*', 'edge://flags*', 'brave://settings*', 'brave://extensions*', 'brave://flags*', 'vivaldi://settings*', 'vivaldi://extensions*', 'vivaldi://flags*', 'view-source:*', 'file://*', 'ftp://*'])
        reg_del_tree(key + r'\URLAllowlist'); reg_del_tree(key + r'\ExtensionInstallBlocklist'); reg_del_tree(key + r'\ExtensionInstallAllowlist')
        if ya: set_list_key(key + r'\URLAllowlist', ya)
        reg_set(key, 'DefaultNotificationsSetting', 2); reg_set(key, 'IncognitoModeAvailability', 1)
        reg_del_val(key, 'DeveloperToolsAvailability'); reg_set(key, 'BrowserGuestModeEnabled', 0); reg_set(key, 'BrowserAddPersonEnabled', 0)
        if browser == 'Brave': reg_set(key, 'TorDisabled', 1)
def remove_browser_policies():
    if SAFE: return
    for b in BROWSERS.values():
        for key in b['RegKeys']:
            for sub in ('URLBlocklist', 'URLAllowlist', 'ExtensionInstallBlocklist', 'ExtensionInstallAllowlist'): reg_del_tree(key + '\\' + sub)
            for v in ('DefaultNotificationsSetting', 'IncognitoModeAvailability', 'DeveloperToolsAvailability', 'BrowserGuestModeEnabled', 'BrowserAddPersonEnabled', 'TorDisabled'): reg_del_val(key, v)
            if winreg and reg_key_empty(key):
                try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key)
                except OSError: pass
def restore_toast(st):
    if SAFE: return
    prev = st.get('PrevToast') if st else None
    if prev is not None: reg_set(TOAST_KEY, 'ToastEnabled', int(prev))
    else: reg_del_val(TOAST_KEY, 'ToastEnabled')
def find_browser_exe(name):
    b = BROWSERS.get(name)
    if not b: return None
    for p in b['Paths']:
        if p and os.path.exists(p): return p
    if winreg:
        for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(root, r'SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\%s.exe' % b['Proc']) as k:
                    v = str(winreg.QueryValueEx(k, '')[0]).strip('"')
                    if os.path.exists(v): return v
            except OSError: pass
    return None

FW_PROFILES = {'domainprofile': 'DomainProfile', 'privateprofile': 'StandardProfile', 'publicprofile': 'PublicProfile'}
FW_BASE = r'SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy'
FW_RULES = ('FocusLock-Allow', 'FocusLock-Svc')
def is_admin():
    try: return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception: return False
def _netsh(*a):
    try: return subprocess.run(['netsh', 'advfirewall'] + list(a), capture_output=True, creationflags=0x08000000, timeout=30).returncode == 0
    except Exception: return False
def firewall_restore():
    if not winreg or not os.path.exists(FW_BACKUP) or not is_admin(): return
    bk = load_json(FW_BACKUP, None, backup=False) or {}
    for prof, k in FW_PROFILES.items():
        v = bk.get(prof, dict(In=1, Out=0, On=1))
        _netsh('set', prof, 'firewallpolicy', '%s,%s' % ('blockinbound' if v.get('In', 1) else 'allowinbound', 'blockoutbound' if v.get('Out', 0) else 'allowoutbound'))
        _netsh('set', prof, 'state', 'on' if v.get('On', 1) else 'off')
    for nm in FW_RULES: _netsh('firewall', 'delete', 'rule', 'name=' + nm)
    delete_json(FW_BACKUP)
def restore_all():
    st = load_json(STATE_FILE, None, backup=False)
    firewall_restore(); remove_browser_policies(); restore_system_restrictions()
    if st: restore_toast(st)
    if not SAFE: reg_del_val(RUN_KEY, RUN_NAME)
    delete_json(STATE_FILE)
    reopen_closed_apps()

DEFAULTS = dict(StudyMin=50, BreakMin=5, LongBreakMin=15, LongBreakEvery=2, Cycles=4, DailyGoal=6, BreakDataMB=0, TimerMin=25, TimerSec=0)
NUM_RANGES = dict(StudyMin=(1, 300), BreakMin=(1, 120), LongBreakMin=(1, 180), LongBreakEvery=(1, 12), Cycles=(1, 24), DailyGoal=(1, 24),
                  BreakDataMB=(0, 100000), TimerMin=(0, 300), TimerSec=(0, 59))

def add_log(kind, value, subject=''):
    try:
        n = dtm.datetime.now(); subj = str(subject or '').replace(',', ' ').replace('\n', ' ').replace('\r', ' ')
        with open(LOG_FILE, 'a', encoding='utf-8') as f: f.write('%s,%s,%s,%s,%s\n' % (n.strftime('%Y-%m-%d'), n.strftime('%H:%M'), kind, value, subj))
    except Exception: pass
def get_log_rows():
    rows = []
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                c = line.strip().split(',')
                if len(c) >= 4:
                    try: rows.append((c[0], c[1], c[2], float(c[3]), c[4] if len(c) > 4 else ''))
                    except ValueError: pass
    except OSError: pass
    return rows
def get_study_rows(): return [r for r in get_log_rows() if r[2] in ('study', 'partial')]
def minutes_by_day():
    d = {}
    for r in get_study_rows(): d[r[0]] = d.get(r[0], 0.0) + r[3]
    return d
def open_minutes_by_day():
    d = {}
    for r in get_log_rows():
        if r[2] == 'emg_open': d[r[0]] = d.get(r[0], 0.0) + r[3]
    return d
def get_today_minutes(): return minutes_by_day().get(dtm.date.today().isoformat(), 0.0)
def minutes_by_subject(days):
    since = (dtm.date.today() - dtm.timedelta(days=days - 1)).isoformat(); d = {}
    for r in get_study_rows():
        if r[0] >= since: k = r[4] or 'مذاكرة حرة'; d[k] = d.get(k, 0.0) + r[3]
    return d
def distracts_by_day():
    d = {}
    try:
        with open(DISTRACT_LOG, 'r', encoding='utf-8') as f:
            for line in f:
                c = line.strip().split(',')
                if len(c) >= 2 and c[0]: d[c[0]] = d.get(c[0], 0) + 1
    except OSError: pass
    return d
def goal_hours():
    try: return max(1, int((load_json(SETTINGS_FILE, {}) or {}).get('DailyGoal') or DEFAULTS['DailyGoal']))
    except Exception: return DEFAULTS['DailyGoal']
def get_streak():
    mins = minutes_by_day(); goal = goal_hours() * 60; streak = 0
    for i in range(365):
        d = (dtm.date.today() - dtm.timedelta(days=i)).isoformat()
        if mins.get(d, 0.0) >= goal: streak += 1
        elif i == 0: continue
        else: break
    return streak
def log_distract(name):
    try:
        n = dtm.datetime.now()
        with open(DISTRACT_LOG, 'a', encoding='utf-8') as f: f.write('%s,%s,%s\n' % (n.strftime('%Y-%m-%d'), n.strftime('%H:%M'), name))
    except Exception: pass
def get_today_cycles(): t = dtm.date.today().isoformat(); return sum(1 for r in get_log_rows() if r[0] == t and r[2] == 'study')
def get_today_distracts():
    t = dtm.date.today().isoformat()
    try:
        with open(DISTRACT_LOG, 'r', encoding='utf-8') as f: return sum(1 for l in f if l.startswith(t + ','))
    except OSError: return 0
def fmt_dur(minutes, compact=False):
    # بيحوّل الدقايق لصيغة س / د / ث (الاختصار للرسومات الضيقة)
    sec = int(round(max(0.0, float(minutes or 0)) * 60.0)); h, r = divmod(sec, 3600); m, sc = divmod(r, 60)
    u = ('س', 'د', 'ث') if LANG == 'ar' else ('h', 'm', 's')
    if compact:
        if h: return '%d%s%02d%s' % (h, u[0], m, u[1])
        if m: return '%d%s%02d%s' % (m, u[1], sc, u[2])
        return '%d%s' % (sc, u[2])
    if h: return '%d %s %02d %s %02d %s' % (h, u[0], m, u[1], sc, u[2])
    if m: return '%d %s %02d %s' % (m, u[1], sc, u[2])
    return '%d %s' % (sc, u[2])
def hour_label(h):
    return ('%d%s' % (h % 12 or 12, 'ص' if h < 12 else 'م')) if LANG == 'ar' else ('%d%s' % (h % 12 or 12, 'am' if h < 12 else 'pm'))
def minutes_by_hour(days):
    # وقت المذاكرة موزّع على ساعات اليوم (الجلسة بتتوزع على الساعات اللي غطّتها)
    since = (dtm.date.today() - dtm.timedelta(days=days - 1)).isoformat(); out = [0.0] * 24
    for r in get_study_rows():
        if r[0] < since: continue
        try: hh, mm = [int(x) for x in r[1].split(':')[:2]]
        except Exception: continue
        end = float(hh * 60 + mm); t = end - float(r[3])
        while t < end - 1e-9:
            nxt = min(end, (math.floor(t / 60.0) + 1) * 60.0); out[int(math.floor(t / 60.0)) % 24] += nxt - t; t = nxt
    return out
def distracts_by_hour(days):
    since = (dtm.date.today() - dtm.timedelta(days=days - 1)).isoformat(); out = [0] * 24
    try:
        with open(DISTRACT_LOG, 'r', encoding='utf-8') as f:
            for line in f:
                c = line.strip().split(',')
                if len(c) >= 2 and c[0] >= since:
                    try: out[int(c[1].split(':')[0]) % 24] += 1
                    except Exception: pass
    except OSError: pass
    return out
def best_focus_hours(days, top=3):
    # الدرجة = دقايق المذاكرة ÷ (1 + عدد محاولات التشتت) في نفس الساعة، ولازم 5 دقايق مذاكرة على الأقل
    mins, dist = minutes_by_hour(days), distracts_by_hour(days)
    sc = [(mins[h] / (1.0 + dist[h]), h) for h in range(24) if mins[h] >= 5.0]
    return [h for _, h in sorted(sc, reverse=True)[:top]]
def suggest_text(subjects):
    names = [x.get('Name') for x in (subjects or []) if isinstance(x, dict) and x.get('Name')]
    if not names: return ''
    week = minutes_by_subject(7); nm = min(names, key=lambda n: week.get(n, 0.0)); v = week.get(nm, 0.0)
    return (T('💡 اقتراح المادة الجاية: %s — %s الأسبوع ده') % (nm, fmt_dur(v))) if v > 0 else (T('💡 اقتراح المادة الجاية: %s — لسه مذاكرتش منها الأسبوع ده') % nm)
def ask_focus_rating(subject=''):
    try:
        dlg = QtWidgets.QDialog(None); dlg.setWindowTitle(T('تقييم التركيز')); dlg.setModal(True); dlg.setMinimumWidth(380)
        dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight); _bring_to_front(dlg)
        lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(18, 14, 18, 14); lay.setSpacing(10); res = [0]
        lay.addWidget(mk_lbl('قيّم تركيزك في الجلسة دي من 1 لـ 5', N['Cyan'], 11, True, QtCore.Qt.AlignCenter, wrap=True)); row = QtWidgets.QHBoxLayout()
        for i in range(1, 6): row.addWidget(mk_btn('%d ⭐' % i, lambda _=False, v=i: (res.__setitem__(0, v), dlg.accept()), N['Orange'], size=10, pad_y=8))
        lay.addLayout(row); lay.addWidget(mk_btn('تخطي', dlg.reject, N['TextDim'], size=9, pad_y=5)); dlg.exec()
        if res[0]: add_log('focus', res[0], subject)
        return res[0]
    except Exception: return 0
def session_summary_extra(S, rate):
    tasks = load_tasks(); done = sum(1 for t in tasks if isinstance(t, dict) and t.get('Done'))
    d = max(0, get_today_distracts() - int(S.get('DistractBase', 0) or 0))
    L = ['', T('📋 المهام المنجزة: %d من %d') % (done, len(tasks)), T('⚠ محاولات التشتت في الجلسة: %d') % d]
    if rate: L.append(T('🎯 تقييم تركيزك: %d / 5') % rate)
    return '\n'.join(L)
def load_tasks(): t = load_json(TASKS_FILE, []); return t if isinstance(t, list) else []
def add_task(text): l = load_tasks(); l.append(dict(Text=text, Done=False, Created=dtm.datetime.now().strftime('%Y-%m-%d %H:%M'))); save_json(l, TASKS_FILE)
def toggle_task(i):
    l = load_tasks()
    if 0 <= i < len(l): l[i]['Done'] = not l[i].get('Done'); save_json(l, TASKS_FILE)
def load_schedule():
    raw = load_json(SCHEDULE_FILE, []) or []; m = {}
    for r in raw if isinstance(raw, list) else []:
        if isinstance(r, dict) and r.get('DayIndex') is not None: m[int(r['DayIndex'])] = r
    return [dict(DayIndex=di, DayName=nm, Sub1=str(m.get(di, {}).get('Sub1', '') or ''), Sub2=str(m.get(di, {}).get('Sub2', '') or ''), Sub3=str(m.get(di, {}).get('Sub3', '') or '')) for di, nm in WEEKDAYS]
def load_alarms():
    raw = load_json(ALARMS_FILE, []) or []; out = []
    for a in raw if isinstance(raw, list) else []:
        if not isinstance(a, dict): continue
        try:
            out.append(dict(Id=str(a.get('Id') or uuid.uuid4().hex), Label=str(a.get('Label') or 'منبه المذاكرة'), Hour=int(a.get('Hour', 0)),
                            Minute=int(a.get('Minute', 0)), Mode=str(a.get('Mode') or 'Daily'), Days=[int(x) for x in (a.get('Days') or [])],
                            Enabled=bool(a.get('Enabled', True)), LastFiredDate=str(a.get('LastFiredDate') or ''), SnoozeUntil=str(a.get('SnoozeUntil') or '')))
        except (ValueError, TypeError): continue
    return out
def save_alarms(al): save_json(al, ALARMS_FILE)
def format_alarm_text(a):
    t = fmt_12h(a['Hour'], a['Minute'])
    if a['Mode'] == 'Once': mode = 'مرة واحدة'
    elif a['Mode'] == 'Days': names = [n for di, n in WEEKDAYS if di in a['Days']]; mode = '، '.join(names) if names else 'بدون أيام'
    else: mode = 'يوميًا'
    return '%s %s — %s — %s%s' % ('[مفعّل]' if a['Enabled'] else '[موقوف]', t, mode, a['Label'], ' (غفوة)' if a['SnoozeUntil'] else '')

_winmm = ctypes.WinDLL('winmm') if IS_WIN else None
def _mci(cmd):
    if not _winmm: return -1
    buf = ctypes.create_unicode_buffer(256)
    return _winmm.mciSendStringW(cmd, buf, 256, None)

SR = 44100
_WAV_LOCK = threading.Lock()

def _write_wav(path, samples):
    data = array.array('h', (int(max(-0.98, min(0.98, v)) * 32767) for v in samples))
    if sys.byteorder == 'big': data.byteswap()
    tmp = path + '.tmp'
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    os.replace(tmp, path)

def _bells(notes, total, ring=0.9):
    out = [0.0] * int(SR * total)
    for start, freq in notes:
        a = int(SR * start); n = min(len(out) - a, int(SR * ring * 2))
        for i in range(n):
            t = i / SR; x = 2 * math.pi * freq * t
            env = min(1.0, t / 0.012) * math.exp(-t * 3.2 / ring) * min(1.0, (n - i) / (SR * 0.08))
            out[a + i] += env * (math.sin(x) + 0.28 * math.sin(2 * x) * math.exp(-t * 4) + 0.10 * math.sin(3 * x) * math.exp(-t * 7))
    peak = max(abs(v) for v in out) or 1.0
    return [v / peak for v in out]

def _ensure_wav(path, make):
    with _WAV_LOCK:
        if not (os.path.exists(path) and os.path.getsize(path) > 10000):
            try: _write_wav(path, make())
            except Exception as e: dbg('wav %r' % e)
    return path

def ensure_alarm_wav():
    def make():
        phrase = _bells([(0.0, 659.25), (0.26, 830.61), (0.52, 987.77), (0.78, 1318.51)], 2.4)
        out = []
        for k in range(16):
            g = min(0.85, 0.18 + k * 0.085); out += [v * g for v in phrase]
        return out
    return _ensure_wav(ALARM_WAV, make)

def ensure_adhan_chime_wav():
    return _ensure_wav(ADHAN_WAV, lambda: [v * 0.6 for v in _bells([(0.0, 523.25), (0.55, 659.25), (1.1, 783.99), (1.75, 659.25)], 3.8, 1.2)])

def ensure_alert_wav():
    return _ensure_wav(ALERT_WAV, lambda: [v * 0.5 for v in _bells([(0.0, 783.99), (0.22, 1046.5)], 1.5, 0.7)])

def start_alarm_sound():
    AUDIO.hold('alarm'); ensure_alarm_wav()
    if winsound:
        try: winsound.PlaySound(ALARM_WAV, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
        except Exception: pass
def stop_alarm_sound():
    if winsound:
        try: winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception: pass
    AUDIO.release('alarm')
def play_alert(times=3):
    if ALARM_STATE['ringing'] or not winsound: return
    try: winsound.PlaySound(ensure_alert_wav(), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception: pass

ADHAN_VOICES = [
    ('أذان مكة المكرمة (الحرم المكي)', 'makkah.mp3', 'https://www.islamcan.com/audio/adhan/azan1.mp3'),
    ('أذان المدينة المنورة (المسجد النبوي)', 'madinah.mp3', 'https://www.islamcan.com/audio/adhan/azan2.mp3'),
    ('أذان الشيخ مشاري العفاسي', 'afasy.mp3', 'https://www.islamcan.com/audio/adhan/azan8.mp3'),
    ('أذان مصري كلاسيكي', 'egypt.mp3', 'https://www.islamcan.com/audio/adhan/azan6.mp3'),
    ('أذان هادئ', 'calm.mp3', 'https://www.islamcan.com/audio/adhan/azan20.mp3'),
    ('نغمة أذان محلية (بدون نت)', 'local', ''),
    ('ملف صوتي من جهازك (.mp3 / .wav)', 'custom', ''),
    ('بدون صوت أذان (تنبيه فقط)', 'none', ''),
]
ADHAN_NAMES = [x[0] for x in ADHAN_VOICES]

def download_adhan_voice(voice_name):
    for nm, fname, url in ADHAN_VOICES:
        if nm == voice_name and url:
            dest = os.path.join(ADHAN_DIR, fname)
            if os.path.exists(dest) and os.path.getsize(dest) > 10000: return dest
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 FocusLock/11.0'})
                data = urllib.request.urlopen(req, timeout=20).read()
                if len(data) > 10000:
                    with open(dest, 'wb') as f: f.write(data)
                    return dest
            except Exception as e: dbg('adhan dl fail %s' % e)
    return None

def stop_adhan_sound():
    _mci('stop fl_adhan'); _mci('close fl_adhan'); stop_alarm_sound(); AUDIO.release('adhan')

def play_adhan_audio(voice_name, custom_path=''):
    stop_adhan_sound()
    path = None
    for nm, fname, url in ADHAN_VOICES:
        if nm != voice_name: continue
        if fname == 'none': return
        if fname == 'custom' and custom_path and os.path.exists(custom_path): path = custom_path
        elif url:
            cand = os.path.join(ADHAN_DIR, fname)
            if os.path.exists(cand) and os.path.getsize(cand) > 10000: path = cand
        break
    AUDIO.hold('adhan')
    if not path: ensure_adhan_chime_wav(); path = ADHAN_WAV
    if _winmm:
        _mci('close fl_adhan')
        if (_mci('open "%s" type mpegvideo alias fl_adhan' % path) == 0 or _mci('open "%s" alias fl_adhan' % path) == 0) and _mci('play fl_adhan') == 0:
            return
    ensure_adhan_chime_wav()
    if winsound:
        try: winsound.PlaySound(path if path.lower().endswith('.wav') else ADHAN_WAV, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception: pass

def pname(p):
    try: n = p.info.get('name') or p.name()
    except Exception: return ''
    return n[:-4] if n.lower().endswith('.exe') else n
def enum_windows():
    pids, explorers = set(), []
    if not IS_WIN: return pids, explorers
    u = ctypes.windll.user32; u.IsWindowVisible.argtypes = [ctypes.c_void_p]; u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
    u.GetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int]; u.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
    u.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]; proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(hwnd, lp):
        try:
            if u.IsWindowVisible(hwnd):
                buf = ctypes.create_unicode_buffer(64); u.GetClassNameW(hwnd, buf, 64)
                if buf.value == 'CabinetWClass': explorers.append(hwnd)
                if u.GetWindowTextLengthW(hwnd) > 0 and not (u.GetWindowLongW(hwnd, -20) & 0x80):
                    pid = ctypes.c_ulong(); u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid)); pids.add(pid.value)
        except Exception: pass
        return True
    u.EnumWindows(proto(cb), 0); return pids, explorers
def skip_pids():
    s = {os.getpid()}
    try: s |= {p.pid for p in psutil.Process().parents()}
    except Exception: pass
    try:
        with open(WATCH_PID_FILE, 'r') as f: s.add(int(f.read().strip()))
    except Exception: pass
    return s
def current_user():
    try: return psutil.Process().username()
    except Exception: return None
def study_browser_pids(S):
    mybr = BROWSERS[S['Browser']]['Proc'].lower(); prof = STUDY_PROFILE.lower(); ok = set()
    for p in psutil.process_iter(['pid', 'name']):
        if pname(p).lower() != mybr: continue
        try: cl = ' '.join(p.cmdline()).lower()
        except Exception: continue
        if prof in cl: ok.add(p.pid)
    return ok
CLOSED_APPS_FILE = P('closed-apps.json')
def _reopen_skipped(exe):
    # أسماء البرامج اللي المستخدم مش عايزها تتفتح تاني (من الإعدادات)
    base = os.path.splitext(os.path.basename(str(exe)))[0].lower()
    for tok in re.split(r'[,،;\n]+', str(li_get().get('ReopenSkip', '') or '')):
        t = tok.strip().lower()
        if t.endswith('.exe'): t = t[:-4]
        if t and t == base: return True
    return False
def _record_closed(p):
    # بيسجل البرنامج اللي القفل هيقفله (مسار + أوامر تشغيله) عشان نفتحه تاني لما القفل يتفك
    try:
        if not IS_WIN or not li_get().get('ReopenApps', True): return
        exe = p.exe()
        if not exe or not os.path.isfile(exe): return
        low = exe.lower(); base = os.path.splitext(os.path.basename(low))[0]
        if low.startswith(os.environ.get('WINDIR', r'C:\Windows').lower() + os.sep): return
        if base in TOOLS_BLOCKED_L or base in PROTECTED_L or low == os.path.abspath(sys.executable).lower() or _reopen_skipped(exe): return
        data = load_json(CLOSED_APPS_FILE, [], backup=False) or []
        if any(str(d.get('Exe', '')).lower() == low for d in data): return
        try: cmd = list(p.cmdline())
        except Exception: cmd = []
        try: cwd = p.cwd()
        except Exception: cwd = ''
        data.append(dict(Exe=exe, Args=cmd[1:], Cwd=cwd)); save_json(data, CLOSED_APPS_FILE, backup=False)
    except Exception: pass
def reopen_closed_apps():
    # بيفتح البرامج اللي اتقفلت وقت القفل (لو الميزة شغالة)
    try:
        data = load_json(CLOSED_APPS_FILE, [], backup=False) or []
        delete_json(CLOSED_APPS_FILE)
        if SAFE or not IS_WIN or not data or not li_get().get('ReopenApps', True): return
        running = set()
        for q in psutil.process_iter(['exe']):
            try:
                if q.info.get('exe'): running.add(q.info['exe'].lower())
            except Exception: pass
        for d in data:
            exe = str(d.get('Exe', ''))
            if not exe or exe.lower() in running or not os.path.isfile(exe) or _reopen_skipped(exe): continue
            try:
                cwd = d.get('Cwd') or None
                subprocess.Popen([exe] + [str(a) for a in (d.get('Args') or [])], cwd=cwd if cwd and os.path.isdir(cwd) else None, close_fds=True, creationflags=0x00000008 | 0x00000200)
            except Exception as e: dbg('reopen err %r' % e)
    except Exception as e: dbg('reopen_closed_apps err %r' % e)
def _kill(p, name, rec=False):
    if SAFE: return
    log_distract(name)
    if rec: _record_closed(p)
    try: p.kill()
    except Exception: pass
def _is_root(p):
    try: return SELF.lower() in ' '.join(p.cmdline()).lower()
    except Exception: return False

def invoke_enforce(S):
    if not psutil: return
    skip = skip_pids(); me = current_user()
    no_browser = bool(S.get('NoBrowser'))
    mybr = BROWSERS.get(S.get('Browser', ''), {}).get('Proc', '').lower()
    prof = STUDY_PROFILE.lower()
    apps = set(os.path.splitext(os.path.basename(a))[0].lower() for a in S.get('Apps', []) if a)
    procs, children_map, expand, allowed = [], {}, [], set()
    for p in psutil.process_iter(['pid', 'name', 'ppid', 'username']):
        pid = p.pid; ppid = p.info.get('ppid')
        if ppid is not None: children_map.setdefault(ppid, []).append(pid)
        nl = pname(p).lower(); procs.append((p, pid, nl))
        if nl in SYSTEM_ALLOWED_L: allowed.add(pid)
        if nl in apps:
            allowed.add(pid); expand.append(pid)
        elif (not no_browser) and mybr and nl == mybr:
            try:
                if prof in ' '.join(p.cmdline()).lower(): allowed.add(pid); expand.append(pid)
            except Exception: pass
    q = list(expand)
    while q:
        cur = q.pop()
        for ch in children_map.get(cur, ()):
            if ch not in allowed: allowed.add(ch); q.append(ch)
    cands = [p for p, pid, nl in procs if pid not in skip and pid not in allowed and nl not in PROTECTED_L and (nl in TOOLS_BLOCKED_L or (me and p.info.get('username') == me))]
    safe = set()
    try: safe |= {c.pid for c in psutil.Process().children(recursive=True)}
    except Exception: pass
    for p in cands:
        if _is_root(p):
            safe.add(p.pid); q2 = [p.pid]
            while q2:
                cur = q2.pop()
                for ch in children_map.get(cur, ()):
                    if ch not in safe: safe.add(ch); q2.append(ch)
    try: win_pids = enum_windows()[0]
    except Exception: win_pids = set()
    for p in cands:
        if p.pid not in safe: _kill(p, pname(p), rec=(p.pid in win_pids))
    if not SAFE and IS_WIN:
        for h in enum_windows()[1]:
            try: ctypes.windll.user32.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)
            except Exception: pass

def enforce_tools_only():
    if not psutil: return
    skip = skip_pids()
    for p in psutil.process_iter(['pid', 'name']):
        if p.pid in skip: continue
        n = pname(p)
        if n.lower() in TOOLS_BLOCKED_L: _kill(p, n)
def youtube_video_id(url):
    try:
        u = urllib.parse.urlparse((url or '').strip())
        host = (u.hostname or '').lower()
        if host in ('youtu.be', 'www.youtu.be'):
            vid = u.path.strip('/').split('/')[0]
        elif host.endswith('youtube.com') or host.endswith('youtube-nocookie.com'):
            q = urllib.parse.parse_qs(u.query); vid = (q.get('v') or [''])[0]
            if not vid and u.path.startswith('/shorts/'): vid = u.path.split('/')[2]
        else: return ''
        return vid if re.fullmatch(r'[A-Za-z0-9_-]{11}', vid or '') else ''
    except Exception: return ''
def youtube_video_title(url):
    vid = youtube_video_id(url)
    if not vid: return ''
    try:
        api = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + vid, safe='')
        req = urllib.request.Request(api, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=7) as r: return str(json.loads(r.read().decode('utf-8')).get('title') or '')
    except Exception: return ''
def _fold_ar(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', str(s or '')).lower()
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.translate(str.maketrans({'أ':'ا','إ':'ا','آ':'ا','ى':'ي','ة':'ه','ؤ':'و','ئ':'ي'}))
def is_review_title(title, subject=''):
    t = _fold_ar(title)
    if not t: return False
    review_words = ('مراجعه','مراجعات','مراجعه نهائيه','مراجعه شامله','حل نماذج','حل امتحانات','ليله الامتحان','revision','review','final review','exam prep','recap')
    grade_terms = ('ابتدائي','ابتدائيه','ابتدائى','ابتدائيه','اعدادي','اعداديه','اعداد','ثانوي','ثانويه','ثانوى','متوسط','تحضيري','تحضيريه','primary','preparatory','secondary','grade','year')
    ordinals = ('اولى','الاولى','الاول','اول','ثانيه','الثانيه','الثاني','ثاني','تانيه','التانيه','تاني','ثالثه','الثالثه','الثالث','تالتة','تالته','رابعه','الرابعه','خامسه','الخامسه','سادسه','السادسه','سابع','ثامن','تاسع','عاشر','حادي عشر','ثاني عشر','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','11th','12th')
    # Allow known subject OR review keywords OR a recognizable grade + ordinal (Arabic or English).
    if subject and _fold_ar(subject) in t: return True
    if any(w in t for w in review_words): return True
    has_grade = any(w in t for w in grade_terms)
    has_ordinal = any(w in t for w in ordinals)
    return has_grade and has_ordinal

YT_HOST_RX = re.compile(r'(^|\.)(youtube\.com|youtu\.be|youtube-nocookie\.com)$')
def session_video_ids(S):
    ids = set()
    for p in S.get('Playlists', []) or []:
        ids.update(v['Id'] for v in p.get('Videos', []) if isinstance(v, dict) and v.get('Id'))
        ids.update(YT_IDS.get(p.get('Id'), ()))
    rid = youtube_video_id(S.get('ReviewUrl', ''))
    if rid: ids.add(rid)
    return ids
def yt_url_allowed(u, S):
    try: pu = urllib.parse.urlparse(u)
    except Exception: return False
    h = (pu.hostname or '').lower().rstrip('.')
    if not YT_HOST_RX.search(h): return True
    pls = [p['Id'] for p in (S.get('Playlists') or []) if p.get('Id')]; path = pu.path.rstrip('/') or '/'
    q = urllib.parse.parse_qs(pu.query); l = (q.get('list') or [''])[0]; v = (q.get('v') or [''])[0]; allv = session_video_ids(S)
    if not pls:
        if h == 'youtu.be': return path.lstrip('/') in allv
        return (path == '/watch' and v in allv) or (path.startswith('/embed/') and path.split('/')[-1] in allv)
    if path.startswith('/embed'):
        parts = [x for x in path.split('/') if x]; vid = parts[1] if len(parts) > 1 else ''
        return (l in pls) if (not vid or vid == 'videoseries') else (vid in allv and (not l or l in pls))
    if h == 'youtu.be': return path.lstrip('/') in allv
    if not h.endswith('youtube.com'): return False
    if path == '/watch':
        if l and l not in pls: return False
        if v in allv: return True
        if l and 'index' in q and re.match(r'^[A-Za-z0-9_-]{6,20}$', v): YT_IDS.setdefault(l, set()).add(v); return True
        return False
    if path == '/playlist': return l in pls
    return False
def _entry_parts(e): m = re.match(r'^([^/?@]+)(.*)$', str(e or '').strip().lower()); return (m.group(1), m.group(2)) if m else (str(e).lower(), '')
def url_allowed(u, S):
    try: pu = urllib.parse.urlparse(u)
    except Exception: return False
    sch = (pu.scheme or '').lower()
    if sch in ('about', 'chrome-error', 'blob', 'data'): return True
    if sch not in ('http', 'https'): return False
    h = (pu.hostname or '').lower().rstrip('.')
    if not h: return False
    if YT_HOST_RX.search(h): return yt_url_allowed(u, S)
    path = (pu.path or '/').lower()
    for e in S.get('Domains', []):
        d, rest = _entry_parts(e)
        if not d or not (h == d or h.endswith('.' + d)): continue
        p = re.split(r'[?@]', rest, 1)[0].rstrip('/')
        if not p or path.startswith(p): return True
    return False
_NOPROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def _cdp_get(path, timeout=1):
    last = None
    for host in ('127.0.0.1', 'localhost'):
        try:
            with _NOPROXY.open('http://%s:%d%s' % (host, DEBUG_PORT, path), timeout=timeout) as r: body = r.read().decode('utf-8')
            if body.strip(): return body
            last = OSError('empty response')
        except Exception as e: last = e
    raise last
def _ws_call(ws_url, method, params, timeout=3):
    pu = urllib.parse.urlparse(ws_url); s = socket.create_connection((pu.hostname, pu.port), timeout=timeout)
    try:
        key = base64.b64encode(os.urandom(16)).decode()
        s.sendall(('GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n' % (pu.path, pu.hostname, pu.port, key)).encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            c = s.recv(4096)
            if not c: raise OSError('closed')
            buf += c
        head, _, data = buf.partition(b'\r\n\r\n')
        if b' 101' not in head.split(b'\r\n')[0]: raise OSError('ws')
        payload = json.dumps(dict(id=1, method=method, params=params)).encode('utf-8'); n = len(payload); hdr = bytearray([0x81])
        if n < 126: hdr.append(0x80 | n)
        elif n < 65536: hdr.append(0x80 | 126); hdr += struct.pack('>H', n)
        else: hdr.append(0x80 | 127); hdr += struct.pack('>Q', n)
        mask = os.urandom(4); hdr += mask; s.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))
        def need(k):
            nonlocal data
            while len(data) < k:
                c = s.recv(4096)
                if not c: raise OSError('closed')
                data += c
            out, data = data[:k], data[k:]; return out
        while True:
            b1, b2 = need(2); op = b1 & 0x0F; ln = b2 & 0x7F
            if ln == 126: ln = struct.unpack('>H', need(2))[0]
            elif ln == 127: ln = struct.unpack('>Q', need(8))[0]
            body = need(ln)
            if op == 8: raise OSError('closed')
            if op == 1:
                m = json.loads(body.decode('utf-8'))
                if m.get('id') == 1: return m
    finally:
        try: s.close()
        except Exception: pass
def _close_window_by_title(title, S):
    if not IS_WIN or not title or not psutil: return False
    title = title.strip().lower()[:40]
    if len(title) < 3: return False
    u = ctypes.windll.user32; pids = study_browser_pids(S); hit = []
    u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]; u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
    u.IsWindowVisible.argtypes = [ctypes.c_void_p]; u.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(hwnd, lp):
        try:
            if u.IsWindowVisible(hwnd):
                n = u.GetWindowTextLengthW(hwnd)
                if n > 0:
                    buf = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(hwnd, buf, n + 1)
                    pid = ctypes.c_ulong(); u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    if pid.value in pids and title in buf.value.lower(): hit.append(hwnd)
        except Exception: pass
        return True
    u.EnumWindows(proto(cb), 0)
    for h in hit: u.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)
    return bool(hit)
def close_tab(tid, title, S):
    try:
        ws = json.loads(_cdp_get('/json/version'))['webSocketDebuggerUrl']
        r = _ws_call(ws, 'Target.closeTarget', {'targetId': tid})
        if 'error' not in r and r.get('result', {}).get('success', True): return True
    except Exception: pass
    try: _cdp_get('/json/close/' + tid, 2); return True
    except Exception: pass
    try:
        if _close_window_by_title(title, S): return True
    except Exception: pass
    return False
_logged = set(); _redir = {}
def _yt_note(S, u):
    try:
        pu = urllib.parse.urlparse(u); q = urllib.parse.parse_qs(pu.query); v = (q.get('v') or [''])[0]; l = (q.get('list') or [''])[0]
        if pu.path == '/watch' and v and l and (S.setdefault('LastVid', {})).get(l) != v: S['LastVid'][l] = v; save_progress(l, v)
    except Exception: pass
def redirect_tab(t, url):
    try:
        ws = t.get('webSocketDebuggerUrl')
        if not ws or not url: return False
        return 'error' not in _ws_call(ws, 'Page.navigate', {'url': url})
    except Exception: return False
def enforce_pages(S):
    try: tabs = json.loads(_cdp_get('/json', 2))
    except Exception: return
    for t in tabs:
        if t.get('type') == 'app': t['type'] = 'page'
    pages = {t.get('id'): t for t in tabs if t.get('type') == 'page'}; bad = {}; sdom = get_domain(S.get('StudyUrl', '')); now = time.time()
    _logged.intersection_update(set(t.get('id') for t in tabs))
    for t in tabs:
        ty, u = t.get('type'), t.get('url', '')
        try: host = (urllib.parse.urlparse(u).hostname or '').lower()
        except Exception: host = ''
        if ty == 'page':
            if url_allowed(u, S):
                if YT_HOST_RX.search(host): _yt_note(S, u)
                continue
            if YT_HOST_RX.search(host) and S.get('Playlists'):
                if now - _redir.get(t['id'], 0) < 2: continue
                _redir[t['id']] = now
                try: tgt = playlist_start_url(S)
                except Exception: tgt = ''
                if tgt and redirect_tab(t, tgt): log_distract('blocked-video'); continue
            bad[t['id']] = 'tab ' + u[:140]
        elif ty == 'iframe':
            try: pu = urllib.parse.urlparse(u)
            except Exception: continue
            if YT_HOST_RX.search((pu.hostname or '').lower()) and pu.path.startswith('/embed') and not yt_url_allowed(u, S):
                par = t.get('parentId')
                if par in pages and par not in bad:
                    par_host = (urllib.parse.urlparse(pages[par].get('url', '')).hostname or '').lower()
                    if sdom and (par_host == sdom or par_host.endswith('.' + sdom)): continue
                    if par_host == '127.0.0.1' and (urllib.parse.parse_qs(pu.query).get('list') or [''])[0] in [p['Id'] for p in (S.get('Playlists') or [])]: continue
                    bad[par] = 'youtube-embed ' + u[:140]
    for tid in bad:
        if tid not in _logged: _logged.add(tid)
        if close_tab(tid, (pages.get(tid) or {}).get('title', ''), S): log_distract('blocked-page')

class Enforcer(threading.Thread):
    def __init__(self, get_state): super().__init__(daemon=True); self.get_state = get_state; self.stop_evt = threading.Event()
    def run(self):
        while not self.stop_evt.wait(2.0):
            S = self.get_state()
            if not S: continue
            try:
                if S.get('Phase') == 'study':
                    try: invoke_enforce(S)
                    except Exception as e: dbg('invoke_enforce err %r' % e)
                    if not (S.get('NoBrowser') or SAFE):
                        try: enforce_pages(S)
                        except Exception as e: dbg('enforce_pages err %r' % e)
                elif S.get('EmergencyCaps'):
                    enforce_emergency_caps(S)
                elif not S.get('OpenFree'):
                    enforce_tools_only()
            except Exception as e: dbg('enforcer err %r' % e)


EMG_BLOCKED_TOOLS={'powershell.exe','powershell_ise.exe','pwsh.exe','cmd.exe','wt.exe','windowsterminal.exe','taskmgr.exe','regedit.exe'}
EMG_BROWSER_NAMES={'chrome.exe','msedge.exe','firefox.exe','brave.exe','opera.exe','vivaldi.exe'}
EMG_MEDIA_NAMES={'vlc.exe','wmplayer.exe','moviesandtv.exe','potplayer.exe','mpc-hc.exe','mpc-hc64.exe','mpc-be.exe','foobar2000.exe','musicbee.exe','groove.exe'}
def _path_under(path,roots):
    try:
        p=os.path.normcase(os.path.abspath(path))
        return any(os.path.commonpath([p,os.path.normcase(os.path.abspath(r))])==os.path.normcase(os.path.abspath(r)) for r in roots if r)
    except Exception: return False
def _emg_category(proc,S):
    try:
        info=getattr(proc,'info',None) or proc.as_dict(['name','exe'])
        name=(info.get('name') or '').lower(); exe=os.path.abspath(info.get('exe') or '')
        if name in EMG_MEDIA_NAMES or exe in [os.path.abspath(x) for x in S.get('MediaExePaths',[]) if x] or _path_under(exe,S.get('MediaFolders',[])): return 'Media'
        if name in EMG_BROWSER_NAMES or exe in [os.path.abspath(x) for x in S.get('BrowserExePaths',[]) if x]: return 'Browser'
        if exe in [os.path.abspath(x) for x in S.get('GameExePaths',[]) if x] or _path_under(exe,S.get('GameFolders',[])): return 'Game'
    except Exception: pass
    return None
def enforce_emergency_caps(S):
    if not psutil: return
    caps=S.get('CategoryCaps') or {}; used=S.get('CategoryUsedSec') or {}
    for p in psutil.process_iter(['pid','name','exe']):
        try:
            cat=_emg_category(p,S)
            if (p.info.get('name') or '').lower() in EMG_BLOCKED_TOOLS: p.terminate(); continue
            if p.pid!=os.getpid() and cat and float(used.get(cat,0))>=float(caps.get(cat,0)): p.terminate()
        except Exception: pass

def net_bytes():
    try: c = psutil.net_io_counters(); return c.bytes_sent + c.bytes_recv
    except Exception: return 0
def popen_hidden(args):
    try: return subprocess.Popen(args, creationflags=0x08000000 if IS_WIN else 0, close_fds=True)
    except Exception: return None

ADBLOCK_KEY = 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAwjwFcSUo2EMmtTcMWcRSyhrB8KA+77dwqlTfmA275Y2mxr69zH9L+TEQjloltgz2ZnbfJbQ4Z1N4zr6H9UHHcqsqjnuHkMjksRY3hxg1KN9YwU0WiTyMLIULS6X1bwrdg4TYhRGt7OpqTqz8FpZvMvQYNT1qIuZ0vx+BWDNkCJmmugDTU3lk5tdmAzEnJePmVoMgjNc0vX95BQ/YmHtBUmOyvwbL9zOmeCrEo82ReHXiJrZZeWotvoNsMQGB1o8iESHJLkevOM2QdzGjrAuaeaoMMQTjp02g4/hT8wYlPM3fYWqFzTkQJNQwgN0n2BC6lDu3H67m85mAFhQJsUW91wIDAQAB'
ADBLOCK_DIR = P('adblock_ext')
_ADB_JS = r"""(function(){var css='.video-ads,.ytp-ad-module,.ytp-ad-overlay-container,.ytp-ad-image-overlay,ytd-ad-slot-renderer,ytd-in-feed-ad-layout-renderer,ytd-display-ad-renderer,ytd-promoted-sparkles-web-renderer,ytd-banner-promo-renderer,#masthead-ad,#player-ads,ytd-companion-slot-renderer,ytd-action-companion-ad-renderer,ytd-statement-banner-renderer{display:none!important}';
var st=document.createElement('style');st.textContent=css;(document.head||document.documentElement).appendChild(st);var muted=false;
function tick(){var v=document.querySelector('video'),pl=document.querySelector('.html5-video-player');
if(pl&&v&&pl.classList.contains('ad-showing')){try{if(!muted){v.muted=true;muted=true;v.playbackRate=8;if(isFinite(v.duration)&&v.duration>1)v.currentTime=v.duration-0.2}}catch(e){}}
else if(muted&&v){try{v.muted=false;v.playbackRate=1}catch(e){}muted=false}
var b=document.querySelector('.ytp-ad-skip-button,.ytp-ad-skip-button-modern,.ytp-skip-ad-button,.ytp-ad-overlay-close-button');if(b)b.click()}
setInterval(tick,250)})();
(function(){if(!/(^|\.)youtube\.com$/.test(location.hostname)||location.pathname.indexOf('/embed')==0)return;
var st=document.createElement('style');st.textContent='#related,#comments,.ytp-endscreen-content,.ytp-ce-element,ytd-masthead,#guide,ytd-mini-guide-renderer{display:none!important}';(document.head||document.documentElement).appendChild(st);
function key(){var q=new URLSearchParams(location.search);return location.pathname+'|'+q.get('v')+'|'+q.get('list')}var last=key();setInterval(function(){if(key()!==last){last=key();location.reload()}},300)})();"""
def ensure_adblock_ext():
    try:
        os.makedirs(ADBLOCK_DIR, exist_ok=True)
        man = dict(manifest_version=3, name='Riwaq AdBlock', version='1.0', key=ADBLOCK_KEY, permissions=['declarativeNetRequest'], host_permissions=['*://*.youtube.com/*'],
                   content_scripts=[dict(matches=['*://*.youtube.com/*', '*://*.youtube-nocookie.com/*'], js=['content.js'], run_at='document_start', all_frames=True)],
                   declarative_net_request=dict(rule_resources=[dict(id='r1', enabled=True, path='rules.json')]))
        rules = [dict(id=i, priority=1, action=dict(type='block'), condition=dict(urlFilter=flt, resourceTypes=['script', 'xmlhttprequest', 'image', 'sub_frame', 'media', 'ping', 'other']))
                 for i, flt in enumerate(('||doubleclick.net^', '||googlesyndication.com^', '||googleadservices.com^', '||youtube.com/pagead/', '||youtube.com/api/stats/ads', '||youtube.com/get_midroll_', '||youtube.com/ptracking', '||youtube.com/api/stats/atr'), 1)]
        for name, data in (('manifest.json', json.dumps(man)), ('rules.json', json.dumps(rules)), ('content.js', _ADB_JS)):
            fp = os.path.join(ADBLOCK_DIR, name); old = None
            try:
                with open(fp, 'r', encoding='utf-8') as f: old = f.read()
            except OSError: pass
            if old != data:
                with open(fp, 'w', encoding='utf-8') as f: f.write(data)
        return ADBLOCK_DIR
    except Exception: return None
def clear_study_tabs():
    d = os.path.join(STUDY_PROFILE, 'Default')
    shutil.rmtree(os.path.join(d, 'Sessions'), ignore_errors=True)
    for n in ('Current Session', 'Current Tabs', 'Last Session', 'Last Tabs'):
        try: os.remove(os.path.join(d, n))
        except OSError: pass
def browser_args():
    a = ['--user-data-dir=' + STUDY_PROFILE, '--remote-debugging-port=%d' % DEBUG_PORT, '--no-first-run', '--no-default-browser-check', '--disable-sync', '--lang=ar', '--accept-lang=ar,ar-EG,en-US', '--disable-features=DisableLoadExtensionCommandLineSwitch,SigninIntercept']
    d = ensure_adblock_ext()
    if d: a.append('--load-extension=' + d)
    return a
def open_url(browser, url):
    exe = find_browser_exe(browser)
    if exe and url: popen_hidden([exe] + browser_args() + ['--app=' + url])
def close_browser(proc):
    if SAFE or not psutil: return
    def alive(): return [p for p in psutil.process_iter(['name']) if pname(p).lower() == proc.lower()]
    if not alive(): return
    if IS_WIN: popen_hidden(['taskkill', '/IM', proc + '.exe'])
    for _ in range(25):
        if not alive(): break
        time.sleep(0.12)
    for p in alive():
        try: p.kill()
        except Exception: pass
    time.sleep(0.2)

_k32 = ctypes.WinDLL('kernel32', use_last_error=True) if IS_WIN else None
_mutex_handles = []
def create_mutex(name):
    if not _k32: return True
    _k32.CreateMutexW.restype = ctypes.c_void_p; h = _k32.CreateMutexW(None, False, name)
    if ctypes.get_last_error() == 183: _k32.CloseHandle(ctypes.c_void_p(h)); return False
    _mutex_handles.append(h); return True
def mutex_alive(name):
    if not _k32: return False
    _k32.OpenMutexW.restype = ctypes.c_void_p; h = _k32.OpenMutexW(0x00100000, False, name)
    if h: _k32.CloseHandle(ctypes.c_void_p(h)); return True
    return False
def start_self(*flags):
    p = popen_hidden(self_cmd(*flags))
    if p and '--watchdog' in flags:
        try:
            with open(WATCH_PID_FILE, 'w') as f: f.write(str(p.pid))
        except Exception: pass
def ensure_watchdog():
    if SAFE: return
    if not mutex_alive(MUTEX_WATCH): start_self('--watchdog', *(['--safe'] if SAFE else []))
def run_watchdog():
    if not create_mutex(MUTEX_WATCH): return
    try:
        with open(WATCH_PID_FILE, 'w') as f: f.write(str(os.getpid()))
    except Exception: pass
    while os.path.exists(STATE_FILE) or emg_active():
        if not mutex_alive(MUTEX_MAIN): start_self('--resume', *(['--safe'] if SAFE else [])); time.sleep(6)
        time.sleep(2)
    try: os.remove(WATCH_PID_FILE)
    except OSError: pass

def _icon_pixels(s):
    def rr(u, v, cx, cy, hw, hh, r):
        qx, qy = abs(u - cx) - (hw - r), abs(v - cy) - (hh - r)
        return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r <= 0
    navy, teal, blue, gold = (0x0e, 0x11, 0x16), (0x2d, 0xd4, 0xa8), (0x60, 0xa5, 0xfa), (0xfb, 0xbf, 0x24); out = []
    def book(u, v):
        du = abs(u - 0.5)
        return 0.012 <= du <= 0.34 and 0.50 - 0.06 * du / 0.34 <= v <= 0.76 - 0.08 * du / 0.34
    def lock_shape(u, v, g):
        body = rr(u, v, 0.5, 0.70, 0.10 + g, 0.085 + g, 0.025 + g / 2); rad = math.hypot(u - 0.5, v - 0.605)
        inner = 0.045 if g == 0 else 0.0
        return body or (v <= 0.605 and inner <= rad <= 0.077 + g) or (0.605 < v <= 0.63 and inner <= abs(u - 0.5) <= 0.077 + g)
    for py in range(s):
        for px in range(s):
            acc = [0, 0, 0, 0]
            for sy in range(3):
                for sx in range(3):
                    u, v = (px + (sx + 0.5) / 3) / s, (py + (sy + 0.5) / 3) / s
                    if not rr(u, v, 0.5, 0.5, 0.5, 0.5, 0.2): continue
                    c = (0x16 + int(6 * (1 - v)), 0x1b + int(8 * (1 - v)), 0x22 + int(14 * (1 - v)))
                    if book(u, v): c = blue if v < 0.76 - 0.08 * abs(u - 0.5) / 0.34 - 0.035 or v > 0.76 - 0.08 * abs(u - 0.5) / 0.34 - 0.024 else (0x2b, 0x5a, 0xa8)
                    if lock_shape(u, v, 0.022): c = navy
                    if math.hypot(u - 0.5, v - 0.24) <= 0.15 and math.hypot(u - 0.57, v - 0.21) > 0.125: c = gold
                    if lock_shape(u, v, 0.0): c = teal
                    if math.hypot(u - 0.5, v - 0.69) <= 0.022 or (0.488 <= u <= 0.512 and 0.69 <= v <= 0.75): c = navy
                    acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; acc[3] += 1
            out.append(tuple(a // acc[3] for a in acc[:3]) + (int(255 * acc[3] / 9),) if acc[3] else (0, 0, 0, 0))
    return out

def make_riwaq_ico(path):
    entries = []
    for s in (16, 32, 48, 256):
        px = _icon_pixels(s)
        if s == 256:
            raw = b''.join(b'\x00' + b''.join(bytes(px[y * s + x]) for x in range(s)) for y in range(s))
            def chunk(t, d): c = struct.pack('>I', len(d)) + t + d; return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
            data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', s, s, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
        else:
            body = b''.join(bytes((b_, g, r, a)) for y in range(s - 1, -1, -1) for (r, g, b_, a) in px[y * s:(y + 1) * s])
            data = struct.pack('<IIIHHIIIIII', 40, s, s * 2, 1, 32, 0, len(body), 0, 0, 0, 0) + body + b'\x00' * (((s + 31) // 32) * 4 * s)
        entries.append((s, data))
    head = struct.pack('<HHH', 0, 1, len(entries)); off = 6 + 16 * len(entries); dirs = b''; blobs = b''
    for s, data in entries:
        dirs += struct.pack('<BBBBHHII', 0 if s >= 256 else s, 0 if s >= 256 else s, 0, 0, 1, 32, len(data), off + len(blobs)); blobs += data
    with open(path, 'wb') as f: f.write(head + dirs + blobs)

def ensure_app_ico():
    for cand in (os.path.join(getattr(sys, '_MEIPASS', ''), 'riwaq.ico'), os.path.join(os.path.dirname(SELF), 'riwaq.ico')):
        if os.path.exists(cand): return cand
    p = P('riwaq.ico')
    if not (os.path.exists(p) and os.path.getsize(p) > 100):
        try: make_riwaq_ico(p)
        except Exception: pass
    return p if os.path.exists(p) and os.path.getsize(p) > 100 else None

_LAST_TRAY = {'ref': None}
_OPEN_NOTIFS = []

def notify_user(parent, title, msg):
    if is_fullscreen_or_game(): return
    try:
        tr = getattr(parent, 'tray', None) or _LAST_TRAY.get('ref')
        if tr: tr.balloon(title, msg)
    except Exception: pass

class TrayIcon:
    def __init__(self, on_action, get_exit_label=None, allow_exit=True, open_label=None, extra_open_app=False):
        self.on_action = on_action; self.get_exit_label = get_exit_label
        ico_path = ensure_app_ico()
        icon = QtGui.QIcon(ico_path) if ico_path else QtWidgets.QApplication.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon)
        self.tray = QtWidgets.QSystemTrayIcon(icon)
        self.tray.setToolTip('Riwaq — رِواق للمذاكرة')
        self.menu = QtWidgets.QMenu()
        self.act_open = self.menu.addAction(T(open_label or '🔓  فتح Riwaq'))
        self.act_open.triggered.connect(lambda: self.on_action('open'))
        if extra_open_app:
            self.act_app = self.menu.addAction(T('🔓  فتح التطبيق كامل'))
            self.act_app.triggered.connect(lambda: self.on_action('open_app'))
        self.act_isl = self.menu.addAction(T('🕌  القسم الديني والمواقيت'))
        self.act_stop = self.menu.addAction(T('🔔  إيقاف المنبه / الأذان'))
        self.act_about = self.menu.addAction(T('ℹ  عن البرنامج'))
        self.act_isl.triggered.connect(lambda: self.on_action('islamic'))
        self.act_stop.triggered.connect(lambda: (stop_alarm_sound(), stop_adhan_sound(), stop_focus(False)))
        self.act_about.triggered.connect(lambda: self.on_action('about'))
        self.act_exit = None
        if allow_exit:
            self.menu.addSeparator()
            self.act_exit = self.menu.addAction(self.get_exit_label() if self.get_exit_label else T('🚪  إغلاق البرنامج (كودين)'))
            self.act_exit.triggered.connect(lambda: self.on_action('exit'))
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(lambda r: self.on_action('open') if r in (QtWidgets.QSystemTrayIcon.Trigger, QtWidgets.QSystemTrayIcon.DoubleClick) else None)
        _LAST_TRAY['ref'] = self
        self.tray.show()
    def set_tip(self, text): self.tray.setToolTip(text[:127])
    def balloon(self, title, msg): self.tray.showMessage(title, msg, QtWidgets.QSystemTrayIcon.Information, 4000)
    def stop(self):
        if _LAST_TRAY.get('ref') is self: _LAST_TRAY['ref'] = None
        try: self.tray.hide(); self.tray.deleteLater()
        except Exception: pass

PLAYER_HTML = r"""<!doctype html><html lang="@@LANG@@" dir="@@DIR@@"><head><meta charset="utf-8"><title>مشغّل المذاكرة</title>
<style>html,body{margin:0;height:100%;background:#0e1116;color:#e6edf3;font-family:"Segoe UI Variable Text",Segoe UI,Tahoma,sans-serif}body{display:flex;flex-direction:column}#bar{display:flex;gap:8px;padding:10px;background:#161b22;border-bottom:2px solid #2dd4a8}#bar button{flex:1;padding:10px;font-size:15px}#lst{display:none;position:fixed;top:0;bottom:0;inset-inline-start:0;width:360px;max-width:90%;overflow:auto;background:#161b22;border-inline-end:2px solid #2dd4a8;z-index:9;box-shadow:6px 0 20px #0008}#lst.show{display:block}#lst h3{margin:0;padding:12px;background:#21262d;position:sticky;top:0;font-size:15px}#tools{display:flex;gap:8px;padding:10px;position:sticky;top:42px;background:#@@PANEL@@;z-index:1;border-bottom:1px solid #@@LINE@@}#tools select,#tools button{min-width:0;padding:8px 10px;font-size:13px}#tools select{flex:1;background:#@@INPUT@@;color:#@@TEXT@@;border:1px solid #@@LINE@@;border-radius:9px}#lst .it{display:block;width:100%;text-align:start;border:0;border-bottom:1px solid #21262d;border-radius:0;background:transparent;color:#e6edf3;padding:10px 12px;font-weight:normal;font-size:14px}#lst .it:hover{background:#21262d}#lst .it.cur{background:#2dd4a8;color:#0e1116;font-weight:bold}#lst .it.bl{color:#fbbf24}#bar .lb{flex:0 0 auto;padding:10px 16px}#nums{display:none!important;flex-wrap:wrap;gap:4px;padding:6px 10px;background:#12161c;max-height:90px;overflow:auto}#nums:empty{display:none}#nums button{min-width:38px;padding:5px 9px}button{border:1px solid #2dd4a8;border-radius:10px;background:#21262d;color:#2dd4a8;cursor:pointer;font-weight:bold}button:hover,button.on{background:#2dd4a8;color:#0e1116}#msg{padding:8px 12px;font-size:13px;color:#ff9660}#wrap{flex:1;min-height:0}#wrap iframe,#wrap #p{width:100%;height:100%;border:0}</style></head><body>
<div id="lst"></div><div id="bar"></div><div id="msg"></div><div id="nums"></div><div id="wrap"><div id="p"></div></div>
<script>
var PL=@@JSON@@,player=null,mode='',cur=0,sortKey='order',sortDesc=false;var AR=document.documentElement.lang=='ar';function tr(a,e){return AR?a:e}function $(i){return document.getElementById(i)}
function drawBar(){$('bar').innerHTML='';PL.forEach(function(p,i){var b=document.createElement('button');b.id='b'+i;b.textContent=p.n;b.onclick=function(){load(i)};$('bar').appendChild(b)});var lb=document.createElement('button');lb.className='lb';lb.textContent='\u2630 '+tr('\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u0641\u064A\u062F\u064A\u0648\u0647\u0627\u062A','Playlist videos');lb.onclick=showList;$('bar').appendChild(lb)}
function mark(i){PL.forEach(function(_,k){var e=$('b'+k);if(e)e.className=(k==i?'on':'')})}
var BL={},LST=[],OPD={};
function openYT(vid,auto){if(auto&&OPD[vid])return;OPD[vid]=1;fetch('/open?l='+PL[cur].id+(vid?('&v='+vid):'')).then(function(){$('msg').textContent='الفيديو ده مانع التضمين — اتفتح في نافذة جديدة (مسموح فقط فيديوهات البلاي ليست)'})}
function onErr(e){var c=e.data,m=$('msg');m.innerHTML='';if(c==101||c==150||c==153){var vid='',ix=-1;try{var pl=player.getPlaylist();ix=player.getPlaylistIndex();if(pl&&ix>=0)vid=pl[ix];}catch(x){}if(ix>=0){BL[vid]=1;var nb=$('nums').children[ix];if(nb){nb.style.borderColor='#fbbf24';nb.style.color='#fbbf24'}}var bt=document.createElement('button');bt.style.padding='8px 12px';bt.textContent='الفيديو ده مانع التضمين — اضغط لفتحه';bt.onclick=function(){openYT(vid,false)};m.appendChild(bt);openYT(vid,true);}else{m.textContent='خطأ في الفيديو ('+c+') — جرّب فيديو تاني';}}
function load(i){cur=i;mark(i);$('nums').innerHTML='';$('msg').innerHTML='';if(mode=='api'&&window.YT&&YT.Player){if(player){try{player.destroy()}catch(e){}$('wrap').innerHTML='<div id="p"></div>'}player=new YT.Player('p',{width:'100%',height:'100%',playerVars:{listType:'playlist',list:PL[i].id,rel:0,hl:'ar',cc_lang_pref:'ar'},events:{onReady:function(){setTimeout(fillNums,2500);var L=PL[i].last;if(L>0){setTimeout(function(){try{player.playVideoAt(L)}catch(x){}},900)}},onStateChange:function(e){fillNums();if(e&&e.data==1){try{var vd=player.getVideoData();if(vd&&vd.video_id)fetch('/prog?l='+PL[cur].id+'&v='+vd.video_id)}catch(x){}}},onError:onErr}});}else{$('wrap').innerHTML='<iframe allow="autoplay; encrypted-media; fullscreen" allowfullscreen src="https://www.youtube.com/embed/videoseries?hl=ar&list='+PL[i].id+'"></iframe>';var bt=document.createElement('button');bt.style.padding='6px 10px';bt.textContent='فتح البلاي ليست على يوتيوب';bt.onclick=function(){fetch('/open?l='+PL[i].id)};$('msg').appendChild(bt);}}
function showList(){var p=$('lst');if(p.className=='show'){p.className='';return}
var pl=PL[cur]||{},ids=(LST&&LST.length)?LST:(pl.ids||[]),ci=-1;try{ci=player.getPlaylistIndex()}catch(e){}
p.innerHTML='';
var h=document.createElement('h3');h.textContent='\u2630 '+(pl.n||'')+' \u2014 '+ids.length+' '+tr('\u0641\u064A\u062F\u064A\u0648','videos');p.appendChild(h);
var tools=document.createElement('div');tools.id='tools';var sel=document.createElement('select');
[['order',tr('\u062A\u0631\u062A\u064A\u0628 \u064A\u0648\u062A\u064A\u0648\u0628','YouTube order')],['name',tr('\u0627\u0644\u0627\u0633\u0645','Name')],['date',tr('\u062A\u0627\u0631\u064A\u062E \u0627\u0644\u0646\u0634\u0631','Publish date')]].forEach(function(x){var o=document.createElement('option');o.value=x[0];o.textContent=x[1];sel.appendChild(o)});sel.value=sortKey;sel.onchange=function(){sortKey=sel.value;showList()};tools.appendChild(sel);
var dir=document.createElement('button');dir.textContent=sortKey=='name'?(sortDesc?'Z \u2192 A':'A \u2192 Z'):(sortDesc?tr('\u0627\u0644\u0623\u062D\u062F\u062B \u0623\u0648\u0644\u0627\u064B \u2193','Newest first \u2193'):tr('\u0627\u0644\u0623\u0642\u062F\u0645 \u0623\u0648\u0644\u0627\u064B \u2191','Oldest first \u2191'));dir.disabled=sortKey=='order';dir.onclick=function(){sortDesc=!sortDesc;showList()};tools.appendChild(dir);p.appendChild(tools);
var entries=ids.map(function(v,k){var j=(pl.ids||[]).indexOf(v),t=(j>=0&&pl.ts&&pl.ts[j])?pl.ts[j]:tr('\u0641\u064A\u062F\u064A\u0648 ','Video ')+(k+1),d=(j>=0&&pl.dates)?Number(pl.dates[j]||0):0;return {v:v,k:k,j:j,t:t,d:d}});
if(sortKey=='name')entries.sort(function(a,b){return a.t.localeCompare(b.t,AR?'ar':'en')*(sortDesc?-1:1)||a.k-b.k});
if(sortKey=='date')entries.sort(function(a,b){if(!a.d&&!b.d)return (a.k-b.k)*(sortDesc?-1:1);if(!a.d)return 1;if(!b.d)return -1;if(a.d==b.d)return (a.k-b.k)*(sortDesc?-1:1);return (a.d-b.d)*(sortDesc?-1:1)});
entries.forEach(function(it,k){var b=document.createElement('button');b.className='it'+(it.k==ci?' cur':'')+(BL[it.v]?' bl':'');b.textContent=(k+1)+'. '+it.t+(it.d?'  \u00b7  '+new Date(it.d*1000).toLocaleDateString(AR?'ar-EG':'en-US'):'')+(BL[it.v]?'  \u2197':'');b.onclick=function(){p.className='';var ix=(LST||[]).indexOf(it.v);if(ix<0)ix=it.j;if(BL[it.v]||!(player&&player.playVideoAt)||ix<0)openYT(it.v,false);else player.playVideoAt(ix)};p.appendChild(b)});
if(!ids.length){var m=document.createElement('div');m.style.padding='14px';m.textContent=tr('\u0627\u0644\u0642\u0627\u0626\u0645\u0629 \u0644\u0633\u0647 \u0628\u062A\u062A\u062D\u0645\u0644... \u062C\u0631\u0651\u0628 \u0628\u0639\u062F \u062B\u0648\u0627\u0646\u064A','Playlist is still loading. Try again in a moment.');p.appendChild(m)}p.className='show'}
document.addEventListener('keydown',function(e){if(e.key=='Escape')$('lst').className=''});
function fillNums(){var n=$('nums');if(n.children.length||!player||!player.getPlaylist)return;var l=player.getPlaylist();if(!l||!l.length)return;l.forEach(function(v,k){var b=document.createElement('button');b.textContent=k+1;b.onclick=function(){if(BL[v])openYT(v,false);else player.playVideoAt(k)};n.appendChild(b)});LST=l;fetch('/ids?l='+PL[cur].id+'&v='+encodeURIComponent(l.join(',')));}
function start(m){if(mode)return;mode=m;drawBar();if(PL.length)load(0);else $('msg').textContent='مفيش بلاي ليست مختارة';}
function onYouTubeIframeAPIReady(){start('api')}setTimeout(function(){start('plain')},5000);var sc=document.createElement('script');sc.src='https://www.youtube.com/iframe_api';sc.onerror=function(){start('plain')};document.head.appendChild(sc);
setInterval(function(){fetch('/cmd').then(function(r){return r.text()}).then(function(t){if(!player)return;try{if(t=='pause')player.pauseVideo();else if(t=='play')player.playVideo()}catch(e){}}).catch(function(){})},1000);
</script></body></html>
"""

class PlayerServer:
    def __init__(self, playlists):
        js = json.dumps([dict(n=str(p.get('Name', '')), id=str(p['Id']), ids=[str(v['Id']) for v in (p.get('Videos') or [])], ts=[str(v.get('Title', '')) for v in (p.get('Videos') or [])], dates=[float(v.get('PublishedTs') or _published_timestamp(v.get('Published'))) for v in (p.get('Videos') or [])], last=_last_idx(p)) for p in playlists if p and p.get('Id')], ensure_ascii=False).replace('<', '\\u003c')
        page = PLAYER_HTML
        for old, key in (('#0e1116', 'BgDark'), ('#161b22', 'BgPanel'), ('#21262d', 'BgInput'), ('#12161c', 'BgRowAlt'), ('#2dd4a8', 'Green'), ('#e6edf3', 'TextMain')): page = page.replace(old, N[key])
        page = page.replace('@@JSON@@', js).replace('@@LANG@@', 'ar' if LANG == 'ar' else 'en').replace('@@DIR@@', 'rtl' if LANG == 'ar' else 'ltr')
        for token, key in (('@@PANEL@@', 'BgPanel'), ('@@INPUT@@', 'BgInput'), ('@@TEXT@@', 'TextMain'), ('@@LINE@@', 'Line')): page = page.replace(token, N[key])
        self.body = page.encode('utf-8'); self.pending = None; self.port = None; self.srv = None; self.cmd = ''; self.prog = None
    def start(self, first=PLAYER_PORT, count=40):
        outer = self
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                u = urllib.parse.urlparse(self.path)
                if u.path == '/':
                    self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(outer.body))); self.end_headers(); self.wfile.write(outer.body)
                else:
                    if u.path == '/cmd':
                        c = outer.cmd; outer.cmd = ''; bb = c.encode()
                        self.send_response(200); self.send_header('Content-Type', 'text/plain'); self.send_header('Content-Length', str(len(bb))); self.end_headers(); self.wfile.write(bb); return
                    if u.path == '/open': outer.pending = u.query
                    elif u.path == '/prog': outer.prog = u.query
                    elif u.path == '/ids':
                        q = urllib.parse.parse_qs(u.query); l = (q.get('l') or [''])[0]; v = (q.get('v') or [''])[0]
                        if re.match(r'^[A-Za-z0-9_-]+$', l): YT_IDS[l] = set(YT_IDS.get(l) or ()) | set(x for x in v.split(',') if re.match(r'^[A-Za-z0-9_-]{6,20}$', x))
                    self.send_response(204); self.end_headers()
            def log_message(self, *a): pass
        for p in range(first, first + count):
            try: self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', p), H); self.port = p; break
            except OSError: continue
        if not self.srv: return False
        threading.Thread(target=self.srv.serve_forever, daemon=True).start(); return True
    def stop(self):
        try:
            if self.srv: self.srv.shutdown(); self.srv.server_close()
        except Exception: pass
        self.srv = None
GREG_MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
PRAYER_NAMES = {'Fajr': 'الفجر', 'Sunrise': 'الشروق', 'Dhuhr': 'الظهر', 'Asr': 'العصر', 'Maghrib': 'المغرب', 'Isha': 'العشاء'}
PRAYER_KEYS = ['Fajr', 'Sunrise', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']
FARD_KEYS = ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']

SUNNAH_PRAYERS = [
    ('fajr_sunnah', 'سنة الفجر القبلية (ركعتان)', 'قبل صلاة الفجر — «ركعتا الفجر خير من الدنيا وما فيها»'),
    ('dhuhr_pre', 'سنة الظهر القبلية (4 ركعات)', 'قبل صلاة الظهر — مثنى مثنى (من السنن الرواتب)'),
    ('dhuhr_post', 'سنة الظهر البعدية (ركعتان)', 'بعد صلاة الظهر (من السنن الرواتب)'),
    ('asr_pre', 'سنة العصر القبلية (4 ركعات)', 'قبل العصر — «رحم الله امرأً صلى قبل العصر أربعًا»'),
    ('maghrib_post', 'سنة المغرب البعدية (ركعتان)', 'بعد صلاة المغرب (من السنن الرواتب)'),
    ('isha_post', 'سنة العشاء البعدية (ركعتان)', 'بعد صلاة العشاء (من السنن الرواتب)'),
    ('duha', 'صلاة الضحى (2 إلى 8 ركعات)', 'من بعد الشروق بـ 15 دقيقة إلى قبل الظهر — صدقة عن كل سلامى'),
    ('witr', 'صلاة الوتر (ركعة أو 3 ركعات)', 'بعد صلاة العشاء إلى الفجر — «اجعلوا آخر صلاتكم بالليل وترًا»'),
    ('qiyam', 'قيام الليل / التهجد (ركعتان فأكثر)', 'في جوف الليل — أفضل الصلاة بعد الفريضة صلاة الليل'),
    ('istikhara', 'تحية المسجد / الاستخارة / التوبة', 'ركعتان عند دخول المسجد أو طلب الخير أو التوبة'),
]

LOCAL_HADITHS = [
    "قال رسول الله ﷺ: «إنما الأعمال بالنيات، وإنما لكل امرئ ما نوى»",
    "قال ﷺ: «من كان يؤمن بالله واليوم الآخر فليقل خيراً أو ليصمت»",
    "قال ﷺ: «المسلم من سلم المسلمون من لسانه ويده»",
    "قال ﷺ: «لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه»",
    "قال ﷺ: «من سلك طريقاً يلتمس فيه علماً سهّل الله له به طريقاً إلى الجنة»",
    "قال ﷺ: «إن الله يحب إذا عمل أحدكم عملاً أن يتقنه»",
    "قال ﷺ: «الكلمة الطيبة صدقة»",
    "قال ﷺ: «تبسمك في وجه أخيك صدقة»",
    "قال ﷺ: «الدال على الخير كفاعله»",
    "قال ﷺ: «خيركم من تعلم القرآن وعلمه»",
    "قال ﷺ: «اقرؤوا القرآن فإنه يأتي يوم القيامة شفيعاً لأصحابه»",
    "قال ﷺ: «أفضل الذكر لا إله إلا الله، وأفضل الدعاء الحمد لله»",
    "قال ﷺ: «كلمتان خفيفتان على اللسان، ثقيلتان في الميزان: سبحان الله وبحمده، سبحان الله العظيم»",
    "قال ﷺ: «من صلى عليّ صلاة صلى الله عليه بها عشراً»",
    "قال ﷺ: «اتق الله حيثما كنت، وأتبع السيئة الحسنة تمحها، وخالق الناس بخلق حسن»",
    "قال ﷺ: «الطهور شطر الإيمان، والحمد لله تملأ الميزان»",
    "قال ﷺ: «ركعتا الفجر خير من الدنيا وما فيها»",
    "قال ﷺ: «أقرب ما يكون العبد من ربه وهو ساجد، فأكثروا الدعاء»",
    "قال ﷺ: «الدعاء مخ العبادة»",
    "قال ﷺ: «المؤمن القوي خير وأحب إلى الله من المؤمن الضعيف»",
    "قال ﷺ: «من قال سبحان الله وبحمده في يوم مائة مرة حُطت خطاياه»",
    "قال ﷺ: «الصلاة نور، والصدقة برهان، والصبر ضياء»",
    "قال ﷺ: «من كان في حاجة أخيه كان الله في حاجته»",
    "قال ﷺ: «من نفس عن مؤمن كربة من كرب الدنيا نفس الله عنه كربة من كرب يوم القيامة»",
]

AZKAR_SABAH = [
    ("أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ\n\nاللَّهُ لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُومُ... (آية الكرسي)", 1),
    ("أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا شَرِيكَ لَهُ، لَا إِلَهَ إِلَّا هُوَ، وَإِلَيْهِ الْمَصِيرُ", 1),
    ("اللَّهُمَّ بِكَ أَصْبَحْنَا، وَبِكَ أَمْسَيْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ النُّشُورُ", 1),
    ("اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ... (سيد الاستغفار)", 1),
    ("سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", 100),
    ("لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ", 10),
    ("أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ", 100),
    ("أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّاتِ مِنْ شَرِّ مَا خَلَقَ", 3),
    ("بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ", 3),
    ("رَضِيتُ بِاللَّهِ رَبًّا، وَبِالْإِسْلَامِ دِينًا، وَبِمُحَمَّدٍ ﷺ نَبِيًّا", 3),
    ("حَسْبِيَ اللَّهُ لَا إِلَهَ إِلَّا هُوَ عَلَيْهِ تَوَكَّلْتُ وَهُوَ رَبُّ الْعَرْشِ الْعَظِيمِ", 7),
    ("اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ", 10),
]

AZKAR_MASA = [
    ("أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ\n\nاللَّهُ لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُومُ... (آية الكرسي)", 1),
    ("أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا شَرِيكَ لَهُ، لَا إِلَهَ إِلَّا هُوَ، وَإِلَيْهِ الْمَصِيرُ", 1),
    ("اللَّهُمَّ بِكَ أَمْسَيْنَا، وَبِكَ أَصْبَحْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ الْمَصِيرُ", 1),
    ("اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ... (سيد الاستغفار)", 1),
    ("سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", 100),
    ("لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ", 10),
    ("أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ", 100),
    ("أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّاتِ مِنْ شَرِّ مَا خَلَقَ", 3),
    ("بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ", 3),
    ("رَضِيتُ بِاللَّهِ رَبًّا، وَبِالْإِسْلَامِ دِينًا، وَبِمُحَمَّدٍ ﷺ نَبِيًّا", 3),
    ("حَسْبِيَ اللَّهُ لَا إِلَهَ إِلَّا هُوَ عَلَيْهِ تَوَكَّلْتُ وَهُوَ رَبُّ الْعَرْشِ الْعَظِيمِ", 7),
    ("اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ", 10),
]

AZKAR_AFTER_PRAYER = [
    ("أَسْتَغْفِرُ اللَّهَ", 3),
    ("اللَّهُمَّ أَنْتَ السَّلَامُ وَمِنْكَ السَّلَامُ، تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَامِ", 1),
    ("لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ، اللَّهُمَّ لَا مَانِعَ لِمَا أَعْطَيْتَ، وَلَا مُعْطِيَ لِمَا مَنَعْتَ، وَلَا يَنْفَعُ ذَا الْجَدِّ مِنْكَ الْجَدُّ", 1),
    ("لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ، لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ", 1),
    ("سُبْحَانَ اللَّهِ", 33), ("الْحَمْدُ لِلَّهِ", 33), ("اللَّهُ أَكْبَرُ", 33),
    ("تَمَامَ الْمِائَةِ: لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ", 1),
    ("آيَةُ الْكُرْسِيِّ: اللَّهُ لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُومُ...", 1),
    ("قراءة المعوذات: الإخلاص + الفلق + الناس [مرة، و3 مرات بعد الفجر والمغرب]", 3),
    ("اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ، وَشُكْرِكَ، وَحُسْنِ عِبَادَتِكَ", 1),
    ("اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا، وَرِزْقًا طَيِّبًا، وَعَمَلًا مُتَقَبَّلًا (بعد الفجر)", 1),
]

QURAN_SURAHS = [
    'الفاتحة', 'البقرة', 'آل عمران', 'النساء', 'المائدة', 'الأنعام', 'الأعراف', 'الأنفال', 'التوبة', 'يونس',
    'هود', 'يوسف', 'الرعد', 'إبراهيم', 'الحجر', 'النحل', 'الإسراء', 'الكهف', 'مريم', 'طه',
    'الأنبياء', 'الحج', 'المؤمنون', 'النور', 'الفرقان', 'الشعراء', 'النمل', 'القصص', 'العنكبوت', 'الروم',
    'لقمان', 'السجدة', 'الأحزاب', 'سبأ', 'فاطر', 'يس', 'الصافات', 'ص', 'الزمر', 'غافر',
    'فصلت', 'الشورى', 'الزخرف', 'الدخان', 'الجاثية', 'الأحقاف', 'محمد', 'الفتح', 'الحجرات', 'ق',
    'الذاريات', 'الطور', 'النجم', 'القمر', 'الرحمن', 'الواقعة', 'الحديد', 'المجادلة', 'الحشر', 'الممتحنة',
    'الصف', 'الجمعة', 'المنافقون', 'التغابن', 'الطلاق', 'التحريم', 'الملك', 'القلم', 'الحاقة', 'المعارج',
    'نوح', 'الجن', 'المزمل', 'المدثر', 'القيامة', 'الإنسان', 'المرسلات', 'النبأ', 'النازعات', 'عبس',
    'التكوير', 'الانفطار', 'المطففين', 'الانشقاق', 'البروج', 'الطارق', 'الأعلى', 'الغاشية', 'الفجر', 'البلد',
    'الشمس', 'الليل', 'الضحى', 'الشرح', 'التين', 'العلق', 'القدر', 'البينة', 'الزلزلة', 'العاديات',
    'القارعة', 'التكاثر', 'العصر', 'الهمزة', 'الفيل', 'قريش', 'الماعون', 'الكوثر', 'الكافرون', 'النصر',
    'المسد', 'الإخلاص', 'الفلق', 'الناس'
]
JUZ_START_PAGES = [1, 22, 42, 62, 82, 102, 121, 142, 162, 182, 201, 222, 242, 262, 282, 302, 322, 342, 362, 382, 402, 422, 442, 462, 482, 502, 522, 542, 562, 582]
MUSHAF_URLS = [
    'https://quran.islam-db.com/data/pages/quranpages_1024/images/page%03d.png',
    'https://android.quran.com/data/width_1024/page%03d.png',
    'https://assets.iqraquran.com/mushaf/v1/classic/page%03d.png',
    'https://raw.githubusercontent.com/maknon/Quran/main/pages-hafs/%d.png',
]
def juz_of_page(page):
    j = 1
    for i, sp in enumerate(JUZ_START_PAGES, 1):
        if page >= sp: j = i
    return j

TASBEEH_TYPES = [
    ("سُبْحَانَ اللَّهِ", 33), ("الْحَمْدُ لِلَّهِ", 33), ("اللَّهُ أَكْبَرُ", 34), ("لَا إِلَهَ إِلَّا اللَّهُ", 100),
    ("أَسْتَغْفِرُ اللَّهَ", 100), ("سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", 100), ("سُبْحَانَ اللَّهِ الْعَظِيمِ", 100),
    ("اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ", 100), ("لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ", 100), ("الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ", 100),
]

class TasbeehModel:
    def __init__(self):
        d = load_json(TASBEEH_COUNT_FILE, {}) or {}
        self.idx = int(d.get('idx', 0)) % len(TASBEEH_TYPES)
        self.count = int(d.get('count', 0)); self.total = int(d.get('total', 0)); self.rounds = int(d.get('rounds', 0))
    def tap(self):
        target = TASBEEH_TYPES[self.idx][1]; self.count += 1; self.total += 1; completed = False
        if self.count >= target: self.count = 0; self.rounds += 1; self.idx = (self.idx + 1) % len(TASBEEH_TYPES); completed = True
        self.save(); return completed
    def reset_current(self): self.count = 0; self.save()
    def reset_all(self): self.count = 0; self.total = 0; self.rounds = 0; self.idx = 0; self.save()
    def select_type(self, i): self.idx = i % len(TASBEEH_TYPES); self.count = 0; self.save()
    def save(self): save_json(dict(idx=self.idx, count=self.count, total=self.total, rounds=self.rounds), TASBEEH_COUNT_FILE, backup=False)
    def current(self): return TASBEEH_TYPES[self.idx]
    def progress(self): target = self.current()[1]; return min(1.0, self.count / target) if target else 0
def _http_get_json(url, timeout=8):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 Riwaq/2.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))
    except Exception: return None
def _load_hadith_state():
    d = load_json(HADITH_SEEN_FILE, {}) or {}
    return dict(seen=list(d.get('seen') or []), last_fetch=float(d.get('last_fetch') or 0), cached=list(d.get('cached') or []))
def _save_hadith_state(s): save_json(dict(seen=s['seen'][-200:], last_fetch=s['last_fetch'], cached=s['cached'][-500:]), HADITH_SEEN_FILE, backup=False)
def _fetch_hadith_from_api():
    d = _http_get_json('https://random-hadith-generator.vercel.app/bukhari/')
    if d and isinstance(d.get('data'), dict):
        arab = (d['data'].get('hadith_arabic') or '').strip()
        if arab: return arab
    return None
def get_next_hadith():
    s = _load_hadith_state(); seen_set = set(s['seen'])
    if time.time() - s['last_fetch'] > 3600:
        api_h = _fetch_hadith_from_api(); s['last_fetch'] = time.time()
        if api_h:
            key = api_h[:60]
            if key not in seen_set and all(key not in c for c in s['cached']):
                s['cached'].append(api_h); s['seen'].append(key); _save_hadith_state(s); return api_h
            _save_hadith_state(s)
    avail = [i for i in range(len(LOCAL_HADITHS)) if ('local#%d' % i) not in seen_set]
    if not avail: s['seen'] = [x for x in s['seen'] if not x.startswith('local#')]; avail = list(range(len(LOCAL_HADITHS)))
    i = avail[0]; s['seen'].append('local#%d' % i); _save_hadith_state(s); return LOCAL_HADITHS[i]
def _get_city_from_ip():
    d = _http_get_json('http://ip-api.com/json/?fields=status,city,country,lat,lon,timezone', timeout=6)
    if d and d.get('status') == 'success' and d.get('lat') and d.get('lon'):
        return dict(city=d.get('city', '?'), country=d.get('country', '?'), lat=d['lat'], lon=d['lon'], tz=d.get('timezone', 'UTC'))
    return None
def _load_city():
    c = load_json(CITY_FILE, None, backup=False)
    return c if (c and c.get('lat') and c.get('lon')) else None
def _save_city(c): save_json(c, CITY_FILE, backup=False)
def get_city(force_refresh=False):
    if not force_refresh:
        c = _load_city()
        if c: return c
    c = _get_city_from_ip() or dict(city='القاهرة', country='مصر', lat=30.0444, lon=31.2357, tz='Africa/Cairo')
    _save_city(c); return c
def fetch_prayer_times(city, date=None, force=False):
    date = date or dtm.date.today()
    key = '%s_%s_%.3f_%.3f' % (date.isoformat(), city.get('city', '?'), city.get('lat', 0), city.get('lon', 0))
    cache = load_json(PRAYER_CACHE_FILE, {}) or {}
    if not force and cache.get('key') == key and cache.get('data'): return cache['data']
    url = 'http://api.aladhan.com/v1/timings/%s?latitude=%s&longitude=%s&method=5&school=0' % (date.strftime('%d-%m-%Y'), city['lat'], city['lon'])
    d = _http_get_json(url, timeout=12)
    if not d or d.get('code') != 200: return cache.get('data') if isinstance(cache.get('data'), dict) else None
    data = d.get('data', {}); timings = data.get('timings', {}); hijri = data.get('date', {}).get('hijri', {})
    result = dict(
        timings={k: (timings.get(k) or '').split(' ')[0] for k in PRAYER_KEYS if timings.get(k)},
        hijri=dict(day=hijri.get('day'), month=hijri.get('month', {}).get('ar'), mnum=hijri.get('month', {}).get('number'), year=hijri.get('year')),
        city=city.get('city', '?'), country=city.get('country', '?'), fetched=time.time(),
    )
    save_json(dict(key=key, data=result), PRAYER_CACHE_FILE, backup=False); return result

def fetch_mushaf_page_png(page):
    page = max(1, min(604, int(page)))
    dest = os.path.join(QURAN_IMG_DIR, 'page_%03d.png' % page)
    try:
        if os.path.exists(dest) and os.path.getsize(dest) > 2000:
            with open(dest, 'rb') as f:
                if f.read(8) == b'\x89PNG\r\n\x1a\n': return dest
    except Exception: pass
    for tmpl in MUSHAF_URLS:
        url = tmpl % page
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 Riwaq/2.0'})
            data = urllib.request.urlopen(req, timeout=15).read()
            if len(data) > 2000 and data[:8] == b'\x89PNG\r\n\x1a\n':
                tmp = dest + '.tmp'
                with open(tmp, 'wb') as f: f.write(data)
                os.replace(tmp, dest)
                return dest
        except Exception: pass
    return None

def fetch_surah_start_page(surah_num):
    surah_num = max(1, min(114, int(surah_num)))
    cache = load_json(SURAH_PAGES_FILE, {}, backup=False) or {}
    if str(surah_num) in cache: return int(cache[str(surah_num)])
    for url in ('https://api.alquran.cloud/v1/ayah/%d:1' % surah_num, 'https://alquran.api.islamic.network/v1/ayah/%d:1' % surah_num):
        d = _http_get_json(url, timeout=10)
        if d and d.get('code') == 200 and (d.get('data') or {}).get('page'):
            pg = int(d['data']['page']); cache[str(surah_num)] = pg; save_json(cache, SURAH_PAGES_FILE, backup=False); return pg
    return None

def get_study_tips_list():
    return [T(a) for a, _ in STUDY_TIPS]

LI_FILE = P('riwaq-study.json')
HIJRI_AR = ['محرم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان', 'رمضان', 'شوال', 'ذو القعدة', 'ذو الحجة']
HIJRI_EN = ['Muharram', 'Safar', "Rabi' I", "Rabi' II", 'Jumada I', 'Jumada II', 'Rajab', "Sha'ban", 'Ramadan', 'Shawwal', "Dhu al-Qi'dah", 'Dhu al-Hijjah']
GREG_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

def export_settings_bundle(path):
    bundle = dict(app=APP_NAME, version=APP_VERSION, exported=dtm.datetime.now().isoformat(), files={})
    for key, fp in (('settings', SETTINGS_FILE), ('schedule', SCHEDULE_FILE), ('alarms', ALARMS_FILE), ('city', CITY_FILE), ('lockin', LI_FILE)):
        d = load_json(fp, None, backup=False)
        if d is not None: bundle['files'][key] = d
    save_json(bundle, path, backup=False)

def import_settings_bundle(path):
    d = load_json(path, None, backup=False)
    if not isinstance(d, dict) or not isinstance(d.get('files'), dict): return False
    fmap = {'settings': SETTINGS_FILE, 'schedule': SCHEDULE_FILE, 'alarms': ALARMS_FILE, 'city': CITY_FILE, 'lockin': LI_FILE}
    wrote = False
    for k, fp in fmap.items():
        if k in d['files'] and d['files'][k] is not None:
            save_json(d['files'][k], fp); wrote = True
    return wrote

class FloatingTimerPill(QtWidgets.QWidget):
    '''عدّاد عايم صغير فوق كل النوافذ يفتح القفل أو التطبيق كامل'''
    def __init__(self, lock_win):
        super().__init__(None, QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        self.lock_win = lock_win; self._drag = None
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        outer = QtWidgets.QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        self.box = QtWidgets.QFrame(); self.box.setObjectName('PillBox')
        self.box.setStyleSheet(f'QFrame#PillBox {{ background-color: {N["BgPanel"]}; border: 2px solid {N["Green"]}; border-radius: 14px; }}')
        outer.addWidget(self.box)
        row = QtWidgets.QHBoxLayout(self.box); row.setContentsMargins(10, 5, 10, 5); row.setSpacing(8)
        self.l_phase = mk_lbl('🔒', N['Green'], 9, True); self.l_time = mk_lbl('00:00:00', N['Green'], 11, True, mono=True)
        btn_lock = mk_btn('🔒', lock_win.bring_front, N['Cyan'], size=9, pad_y=3); btn_lock.setToolTip(T('🔓  إظهار نافذة القفل'))
        btn_app = mk_btn('📱', open_full_app_window, N['Green'], size=9, pad_y=3); btn_app.setToolTip(T('📱 فتح التطبيق كامل'))
        row.addWidget(self.l_phase); row.addWidget(self.l_time); row.addWidget(btn_lock); row.addWidget(btn_app)
        scr = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.adjustSize(); self.move(scr.x() + scr.width() - self.width() - 16, scr.y() + 14)
    def sync(self, phase_text, time_text, color):
        if is_fullscreen_or_game():
            if self.isVisible(): self.hide()
            return
        if not self.isVisible(): self.show(); self.raise_()
        self.l_phase.setText(phase_text); self.l_phase.setStyleSheet(f'color: {color};')
        self.l_time.setText(time_text); self.l_time.setStyleSheet(f'color: {color};')
        self.box.setStyleSheet(f'QFrame#PillBox {{ background-color: {N["BgPanel"]}; border: 2px solid {color}; border-radius: 14px; }}')
        self.adjustSize()
    def mousePressEvent(self, e):
        if e.button() == QtCore.Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft(); e.accept()
    def mouseMoveEvent(self, e):
        if self._drag is not None and (e.buttons() & QtCore.Qt.LeftButton):
            self.move(e.globalPosition().toPoint() - self._drag); e.accept()
    def mouseReleaseEvent(self, e): self._drag = None
    def mouseDoubleClickEvent(self, e): self.lock_win.bring_front()

def open_full_app_window():
    existing = UIREF.get('full_app')
    if existing is not None and _qt_valid(existing):
        existing.showNormal(); existing.raise_(); existing.activateWindow(); return
    form = MainForm(start_in_tray=False, locked_mode=True)
    if not form.valid: return
    UIREF['full_app'] = form
    form.show(); form.raise_(); form.activateWindow()

def close_full_app_window():
    existing = UIREF.get('full_app')
    if existing is not None and _qt_valid(existing):
        try: existing._closing_by_lock = True; existing.close()
        except Exception: pass
    UIREF['full_app'] = None

class TrayHost:
    '''أيقونة جنب الساعة لشاشات القفل: ترجّع النافذة لو اختفت وتفتح التطبيق كامل والقسم الديني'''
    def make_tray(self, tip):
        self._tray_busy = False
        self.tray = TrayIcon(lambda act: ui_post(lambda: self._on_tray(act) if _qt_valid(self) else None), None, allow_exit=False, open_label='🔓  إظهار نافذة القفل', extra_open_app=True)
        self.tray.set_tip(tip)
    def bring_front(self):
        try: self.showNormal(); self.raise_(); self.activateWindow()
        except Exception: pass
    def _on_tray(self, act):
        if act == 'open': self.bring_front(); return
        if act == 'open_app': open_full_app_window(); return
        if self._tray_busy: return
        self._tray_busy = True
        try:
            parent = self if self.isVisible() else None
            if act == 'islamic':
                dlg = IslamicDialog(parent); _bring_to_front(dlg); dlg.exec()
            elif act == 'about':
                show_about_dialog(parent)
        finally: self._tray_busy = False

LI_DEFAULT = dict(Exams=[], Syllabus={}, Sound='بيانو هادئ', WirdPages=1, WirdPage=1, WirdDone='', NotifyOn=False, NotifyTimes='',
                  HealthOn=True, HealthMin=45, RemindOn=True, RemindPrayerMin=20, RemindSalawatMin=30, RemindDuaMin=45, RemindSound=True, ReopenApps=True, ReopenSkip='', PrayerMin=15, PrayerAuto=True, ExamMin=120, LastReport='', HijriCache={})

def li_get():
    out = json.loads(json.dumps(LI_DEFAULT)); d = load_json(LI_FILE, {}, backup=False)
    if isinstance(d, dict): out.update(d)
    return out
def li_set(**kw): d = li_get(); d.update(kw); save_json(d, LI_FILE, backup=False)
def li_int(key, lo, hi, default):
    try: x = int(to_ascii_digits(str(li_get().get(key, default))).strip())
    except ValueError: x = default
    return max(lo, min(hi, x))

def g2h(y, m, d):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    jd = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    l = jd - 1948440 + 10632; n = (l - 1) // 10631; l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    hm = (24 * l) // 709; hd = l - (709 * hm) // 24; hy = 30 * n + j - 30
    return hy, hm, hd
def hijri_of(date):
    c = (li_get().get('HijriCache') or {}).get(date.isoformat())
    if isinstance(c, dict) and c.get('n'): return int(c['d']), int(c['n']), int(c['y'])
    hy, hm, hd = g2h(date.year, date.month, date.day); return hd, hm, hy
def hijri_cache_put(entries):
    if not entries: return
    li = li_get(); cache = dict(li.get('HijriCache') or {}); cache.update(entries)
    lo = (dtm.date.today() - dtm.timedelta(days=120)).isoformat(); hi = (dtm.date.today() + dtm.timedelta(days=120)).isoformat()
    li_set(HijriCache={k: v for k, v in cache.items() if lo <= k <= hi})
def fetch_hijri_month(y, m):
    d = _http_get_json('http://api.aladhan.com/v1/gToHCalendar/%d/%d' % (m, y), timeout=10); out = {}
    if d and d.get('code') == 200:
        for it in d.get('data') or []:
            try:
                g, h = it['gregorian'], it['hijri']
                dt = dtm.date(int(g['year']), int(g['month']['number']), int(g['day']))
                out[dt.isoformat()] = dict(d=int(h['day']), n=int(h['month']['number']), y=int(h['year']))
            except Exception: continue
    return out
def month_name_h(n): return (HIJRI_EN if LANG == 'en' else HIJRI_AR)[(int(n) - 1) % 12]
def month_name_g(m): return (GREG_EN if LANG == 'en' else GREG_MONTHS_AR)[m - 1]
def today_full_str(dt=None):
    t = dt or dtm.date.today(); hd, hn, hy = hijri_of(t); wd = dict(WEEKDAYS)[(t.weekday() + 1) % 7]
    return '%s %d %s %d  •  %d %s %d %s' % (wd, t.day, month_name_g(t.month), t.year, hd, month_name_h(hn), hy, 'AH' if LANG == 'en' else 'هـ')
def upcoming_exams():
    out = []; today = dtm.date.today()
    for e in li_get().get('Exams') or []:
        try: d = dtm.date.fromisoformat(e['Date']); n = (d - today).days
        except Exception: continue
        if n >= 0: out.append((n, str(e.get('Name', '')), d))
    return sorted(out)
def _last_idx(p):
    ids = [str(v['Id']) for v in (p.get('Videos') or [])]; last = load_progress().get(str(p.get('Id')))
    return ids.index(last) if last in ids else -1
def syllabus_progress(subjects):
    manual = li_get().get('Syllabus') or {}; prog = load_progress(); out = []
    for s in subjects:
        m = manual.get(s['Name']) or {}; tot = int(m.get('total') or 0); done = int(m.get('done') or 0); last = ''
        pid = get_playlist_id(s['Url'])
        if pid:
            try: vids = get_playlist_videos(pid, cache_only=True) or []
            except Exception: vids = []
            ids = [v['Id'] for v in vids]; lv = prog.get(pid)
            if lv in ids:
                i = ids.index(lv); last = '%d. %s' % (i + 1, str(vids[i].get('Title', ''))[:48])
                if tot <= 0: done = i + 1
            if tot <= 0: tot = len(ids)
        out.append(dict(Name=s['Name'], Done=max(0, min(done, tot)), Total=tot, Last=last))
    return out

def weekly_report_data():
    today = dtm.date.today(); days = [today - dtm.timedelta(days=i) for i in range(6, -1, -1)]; prev = [today - dtm.timedelta(days=i) for i in range(13, 6, -1)]
    mins, dist = minutes_by_day(), distracts_by_day(); tot = sum(mins.get(d.isoformat(), 0.0) for d in days); ptot = sum(mins.get(d.isoformat(), 0.0) for d in prev)
    since = days[0].isoformat(); rows = get_log_rows(); goal = goal_hours() * 60
    return dict(total=tot, prev=ptot, best=max(days, key=lambda d: mins.get(d.isoformat(), 0.0)), best_min=max(mins.get(d.isoformat(), 0.0) for d in days),
                sessions=sum(1 for r in rows if r[0] >= since and r[2] == 'study'), solve=sum(r[3] for r in rows if r[0] >= since and r[2] == 'solve'),
                dist=sum(dist.get(d.isoformat(), 0) for d in days), goal_days=sum(1 for d in days if mins.get(d.isoformat(), 0.0) >= goal),
                subj=sorted(minutes_by_subject(7).items(), key=lambda kv: -kv[1])[:3], streak=get_streak(), focus=[x[3] for x in rows if x[0] >= since and x[2] == 'focus'], start=days[0], end=today)
def weekly_report_text():
    r = weekly_report_data(); L = [T('📅 من %s إلى %s') % (r['start'].strftime('%d/%m'), r['end'].strftime('%d/%m')), '']
    L.append(T('⏱ إجمالي المذاكرة: %s (متوسط %s/يوم)') % (fmt_dur(r['total']), fmt_dur(r['total'] / 7.0)))
    if r['prev'] > 0: L.append(T('📈 مقارنة بالأسبوع اللي فات: %+d%%') % int(round((r['total'] - r['prev']) * 100.0 / r['prev'])))
    if r['best_min'] > 0: L.append(T('🏆 أحسن يوم: %s (%s)') % (dict(WEEKDAYS)[(r['best'].weekday() + 1) % 7], fmt_dur(r['best_min'])))
    L.append(T('🎯 أيام حققت فيها الهدف: %d من 7') % r['goal_days']); L.append(T('📚 عدد الجلسات: %d') % r['sessions'])
    if r['solve'] > 0: L.append(T('📝 وقت الحل: %s') % fmt_dur(r['solve']))
    L.append(T('⚠ محاولات التشتت: %d') % r['dist']); L.append(T('🔥 سلسلة: %d يوم') % r['streak'])
    if r.get('focus'): L.append(T('🎯 متوسط تقييم التركيز: %.1f / 5') % (sum(r['focus']) / float(len(r['focus']))))
    if r['subj']:
        L += ['', T('أكتر المواد مذاكرة:')] + ['   %d) %s — %s' % (i + 1, k, fmt_dur(v)) for i, (k, v) in enumerate(r['subj'])]
    if r['total'] <= 0: L += ['', T('مفيش مذاكرة متسجلة الأسبوع ده — ابدأ جلسة النهارده! 💪')]
    return '\n'.join(L)
def week_key(d=None):
    d = d or dtm.date.today(); return (d - dtm.timedelta(days=(d.weekday() + 2) % 7)).isoformat()
def parse_times(s):
    out = []
    for part in re.split(r'[,،;]+', to_ascii_digits(s or '')):
        m = re.match(r'^\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm|ص|م)?\s*$', part.strip().lower())
        if not m: continue
        h, mi, suf = int(m.group(1)), int(m.group(2) or 0), m.group(3)
        if suf in ('pm', 'م') and h < 12: h += 12
        if suf in ('am', 'ص') and h == 12: h = 0
        if 0 <= h < 24 and 0 <= mi < 60: out.append('%02d:%02d' % (h, mi))
    return out
def preflight_text(total_min, exam=False):
    L = []
    try: socket.create_connection(('1.1.1.1', 53), timeout=2).close(); L.append('✔ ' + T('الإنترنت شغال'))
    except OSError: L.append('⚠ ' + T('مفيش إنترنت — البلاي ليست ممكن متشتغلش'))
    try:
        b = psutil.sensors_battery() if (psutil and hasattr(psutil, 'sensors_battery')) else None
        if b and (not b.power_plugged) and b.percent is not None and b.percent < 30: L.append('⚠ ' + T('البطارية %d%% وغير موصول بالشاحن') % int(b.percent))
    except Exception: pass
    if not SAFE and not is_admin(): L.append('⚠ ' + T('مش شغّال بصلاحيات مسؤول — قفل النظام ممكن ميكتملش'))
    try:
        tm = ((load_json(PRAYER_CACHE_FILE, {}, backup=False) or {}).get('data') or {}).get('timings') or {}; now = dtm.datetime.now(); end = now + dtm.timedelta(minutes=total_min)
        auto = bool(li_get().get('PrayerAuto'))
        for k in FARD_KEYS:
            hh, mm = map(int, tm[k].split(':')[:2]); when = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if now < when <= end:
                L.append('ℹ ' + (T('أذان %s الساعة %s — العداد هيوقف وقت الصلاة') if auto else T('أذان %s الساعة %s وهيقع جوه الجلسة')) % (T(PRAYER_NAMES[k]), fmt_12h(when.hour, when.minute)))
    except Exception: pass
    return '\n'.join(L)

FOCUS_SOUNDS = [
    ('بدون', None),
    ('عصافير الصباح', 'birds'),
    ('بيانو هادئ', 'piano'),
    ('أرضية هادئة', 'pad'),
    ('جرس تأمل', 'bowl'),
    ('نغمات هادئة', 'chimes'),
    ('موسيقى من جهازك', 'files'),
]
AUDIO_EXT = ('.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.wma')
def focus_kind(label):
    for n, k in FOCUS_SOUNDS:
        if label in (n, T(n)): return k
    return None
def focus_label(kind):
    for n, k in FOCUS_SOUNDS:
        if k == kind: return T(n)
    return T('بدون')

def _synth_focus(kind):
    dur = 24
    n, F = SR * dur, SR * 2
    total = n + F
    out = [0.0] * total
    rnd = random.Random(42)

    if kind == 'birds':
        b0 = b1 = b2 = 0.0
        for i in range(total):
            w = rnd.random() * 2.0 - 1.0
            b0 = 0.996 * b0 + w * 0.015
            b1 = 0.985 * b1 + (b0 - b1) * 0.08
            b2 = 0.94 * b2 + b1 * 0.06
            out[i] = b2 * 0.25
        for _ in range(28):
            t0 = rnd.uniform(0.3, dur - 1.5)
            sylls = rnd.randint(2, 5)
            base_f = rnd.uniform(2200.0, 4200.0)
            style = rnd.choice(('chirp', 'trill', 'coo'))
            if style == 'coo':
                base_f = rnd.uniform(440.0, 560.0); sylls = 3
            cur_t = t0
            for s_idx in range(sylls):
                s_dur = rnd.uniform(0.18, 0.30) if style == 'coo' else rnd.uniform(0.055, 0.14)
                m = int(SR * s_dur); st = int(SR * cur_t)
                f0 = base_f * rnd.uniform(0.92, 1.08)
                f1 = f0 * (1.28 if (s_idx % 2 == 0) else 0.78) if style == 'chirp' else f0 * 1.05
                amp = rnd.uniform(0.12, 0.22) if style == 'coo' else rnd.uniform(0.10, 0.20)
                phase = 0.0
                for j in range(m):
                    u = j / float(max(1, m - 1))
                    env = math.sin(math.pi * u) ** 1.4
                    freq = (f0 + 180.0 * math.sin(2 * math.pi * 28.0 * j / SR)) if style == 'trill' else (f0 + (f1 - f0) * u)
                    phase += 2 * math.pi * freq / SR
                    sig = math.sin(phase) + 0.18 * math.sin(2.0 * phase)
                    out[(st + j) % total] += sig * env * amp
                cur_t += s_dur + (0.09 if style == 'coo' else rnd.uniform(0.03, 0.08))
        d1, d2 = int(SR * 0.09), int(SR * 0.21)
        wet = list(out)
        for i in range(d2, total):
            wet[i] += out[i - d1] * 0.16 + out[i - d2] * 0.08
        out = wet

    elif kind == 'piano':
        chords = [
            [174.61, 220.00, 261.63, 329.63, 392.00],
            [146.83, 220.00, 261.63, 329.63, 349.23],
            [130.81, 196.00, 246.94, 293.66, 329.63],
            [164.81, 220.00, 261.63, 329.63, 392.00],
        ]
        t_pos = 0.2
        for ch in chords:
            for freq in ch + [ch[2], ch[1]]:
                if t_pos >= dur: break
                st = int(SR * t_pos); m = int(SR * 3.2)
                for j in range(min(m, total - st)):
                    t = j / SR
                    env = min(1.0, t / 0.035) * math.exp(-t * 1.35)
                    x = 2 * math.pi * freq * t
                    val = math.sin(x) + 0.28 * math.sin(2 * x) * math.exp(-t * 2.5) + 0.08 * math.sin(3 * x) * math.exp(-t * 4.5)
                    out[st + j] += val * env * 0.22
                t_pos += 0.85

    elif kind == 'pad':
        voices = [(130.81, 0.30, 0.07), (196.00, 0.22, 0.09), (246.94, 0.18, 0.11), (329.63, 0.18, 0.08), (392.00, 0.12, 0.13)]
        for i in range(total):
            t = i / SR; v = 0.0
            for f, amp, lfo in voices:
                swell = 0.55 + 0.45 * math.sin(2 * math.pi * lfo * t)
                v += amp * swell * (math.sin(2 * math.pi * f * t) + 0.35 * math.sin(2 * math.pi * (f * 1.003) * t))
            out[i] = v * 0.35

    elif kind == 'bowl':
        for st_s, f in zip((0.5, 6.5, 12.5, 18.5), (220.0, 246.94, 196.0, 220.0)):
            st = int(SR * st_s); m = int(SR * 7.5)
            for j in range(min(m, total - st)):
                t = j / SR
                env = min(1.0, t / 0.06) * math.exp(-t * 0.55)
                beat = 0.85 + 0.15 * math.sin(2 * math.pi * 1.4 * t)
                v = (math.sin(2 * math.pi * f * t) * beat +
                     0.42 * math.sin(2 * math.pi * (f * 2.756) * t) * math.exp(-t * 0.6) +
                     0.18 * math.sin(2 * math.pi * (f * 5.404) * t) * math.exp(-t * 1.1))
                out[st + j] += v * env * 0.25

    else:
        notes = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50]
        t_pos = 0.25
        while t_pos < dur - 0.5:
            f = rnd.choice(notes); st = int(SR * t_pos); m = int(SR * 2.8)
            for j in range(min(m, total - st)):
                t = j / SR
                env = min(1.0, t / 0.015) * math.exp(-t * 1.8)
                v = math.sin(2 * math.pi * f * t) + 0.20 * math.sin(2 * math.pi * f * 2 * t) * math.exp(-t * 3.5)
                out[st + j] += v * env * 0.22
            t_pos += rnd.uniform(0.75, 1.45)

    res = out[:n]
    for i in range(F):
        a = i / F * math.pi / 2
        res[i] = out[n + i] * math.cos(a) + out[i] * math.sin(a)
    rms = math.sqrt(sum(v * v for v in res) / n) or 1.0
    g = 0.11 / rms
    peak = max(abs(v * g) for v in res) or 1.0
    if peak > 0.90: g *= 0.90 / peak
    return [v * g for v in res]

def ensure_focus_wav(kind):
    return _ensure_wav(P('focus_v3_%s.wav' % kind), lambda: _synth_focus(kind))

def music_files():
    d = li_get().get('MusicDir') or ''
    try: return [os.path.join(d, n) for n in sorted(os.listdir(d), key=str.lower) if n.lower().endswith(AUDIO_EXT)] if d else []
    except OSError: return []

class AudioHub:
    '''مشغّل الأصوات والموسيقى جوه البرنامج مع تدرّج ومؤقت نوم'''
    def __init__(self):
        self.kind = None; self.fx = None; self.mp = None; self.out = None; self.files = []; self.idx = 0; self.holds = set(); self.fails = 0
        self._fade_gain = 1.0; self._fade_target = 1.0; self._fade_step = 0.05; self._fade_cb = None; self._fade_tmr = None
        self.sleep_end = None; self._sleep_fading = False; self._sleep_tmr = None
    def volume(self): return li_int('Volume', 0, 100, 60)
    def set_volume(self, v):
        li_set(Volume=int(v)); self._apply_volume()
    def _apply_volume(self):
        v = (self.volume() / 100.0) * max(0.0, min(1.0, self._fade_gain))
        if self.fx: self.fx.setVolume(v)
        if self.out: self.out.setVolume(v)
    def _ensure_timers(self):
        if self._fade_tmr is None and QtWidgets.QApplication.instance():
            self._fade_tmr = QtCore.QTimer(); self._fade_tmr.timeout.connect(self._fade_tick)
        if self._sleep_tmr is None and QtWidgets.QApplication.instance():
            self._sleep_tmr = QtCore.QTimer(); self._sleep_tmr.timeout.connect(self._sleep_tick); self._sleep_tmr.start(1000)
    def _fade_to(self, target, ms=1400, cb=None):
        self._ensure_timers()
        self._fade_target = float(target); self._fade_cb = cb
        steps = max(1, ms // 50)
        self._fade_step = (self._fade_target - self._fade_gain) / steps
        if self._fade_tmr: self._fade_tmr.start(50)
        else: self._fade_gain = self._fade_target; self._apply_volume(); cb and cb()
    def _fade_tick(self):
        self._fade_gain += self._fade_step
        done = (self._fade_step >= 0 and self._fade_gain >= self._fade_target) or (self._fade_step <= 0 and self._fade_gain <= self._fade_target)
        if done:
            self._fade_gain = self._fade_target
            if self._fade_tmr: self._fade_tmr.stop()
            cb = self._fade_cb; self._fade_cb = None; self._apply_volume()
            if cb: cb()
        else:
            self._apply_volume()
    def set_sleep_timer(self, minutes):
        self._ensure_timers(); self._sleep_fading = False
        self.sleep_end = (time.monotonic() + int(minutes) * 60) if minutes and int(minutes) > 0 else None
        if self.kind and not self._sleep_fading and self._fade_target == 0.0:
            self._fade_to(1.0, 600)
    def sleep_remaining_sec(self):
        return max(0, int(self.sleep_end - time.monotonic())) if self.sleep_end else 0
    def _sleep_tick(self):
        if not self.sleep_end: return
        rem = self.sleep_end - time.monotonic()
        if rem <= 0:
            self.sleep_end = None; self._sleep_fading = False; self.stop(fade=False)
        elif rem <= 15 and not self._sleep_fading and self.kind:
            self._sleep_fading = True; self._fade_to(0.0, int(max(1000, rem * 1000)))
    def _player(self):
        if self.mp is None:
            self.mp = QtMultimedia.QMediaPlayer(); self.out = QtMultimedia.QAudioOutput(); self.mp.setAudioOutput(self.out)
            self.mp.mediaStatusChanged.connect(self._status)
        return self.mp
    def _status(self, st):
        M = QtMultimedia.QMediaPlayer
        if self.kind != 'files': return
        if st == M.EndOfMedia: self.fails = 0; QtCore.QTimer.singleShot(0, self.next)
        elif st == M.InvalidMedia:
            self.fails += 1
            if self.fails < len(self.files): QtCore.QTimer.singleShot(0, self.next)
    def play(self, kind):
        self.stop(fade=False)
        if not kind: return True
        self._fade_gain = 0.05; self._sleep_fading = False
        if kind == 'files':
            self.files = music_files()
            if not self.files or QtMultimedia is None: return False
            self.kind = kind; self.idx %= len(self.files); self._start_file()
            if not self.holds: self._fade_to(1.0, 1400)
            return True
        path = ensure_focus_wav(kind); self.kind = kind
        if QtMultimedia is None:
            if winsound:
                try: winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
                except Exception: pass
            return True
        self.fx = QtMultimedia.QSoundEffect(); self.fx.setSource(QtCore.QUrl.fromLocalFile(path)); self.fx.setLoopCount(-2); self._apply_volume()
        if not self.holds: self.fx.play(); self._fade_to(1.0, 1400)
        return True
    def _start_file(self):
        p = self._player(); self._apply_volume(); p.setSource(QtCore.QUrl.fromLocalFile(self.files[self.idx]))
        if not self.holds: p.play()
    def next(self):
        if self.kind != 'files' or not self.files: return
        self.idx = (self.idx + 1) % len(self.files); self._start_file()
    def track_name(self):
        return os.path.splitext(os.path.basename(self.files[self.idx]))[0] if self.kind == 'files' and self.files else ''
    def _hard_stop(self):
        if self._fade_tmr: self._fade_tmr.stop()
        if self.fx: self.fx.stop(); self.fx = None
        if self.mp: self.mp.stop()
        if self.kind and self.kind != 'files' and QtMultimedia is None and winsound:
            try: winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception: pass
        self.kind = None; self._sleep_fading = False
    def stop(self, fade=True):
        if not self.kind: return
        if fade and QtMultimedia is not None and not self.holds:
            self._fade_to(0.0, 800, self._hard_stop)
        else:
            self._hard_stop()
    def hold(self, tag):
        self.holds.add(tag)
        if self.fx: self.fx.stop()
        if self.mp and self.kind == 'files': self.mp.pause()
    def release(self, tag):
        if tag not in self.holds: return
        self.holds.discard(tag)
        if self.holds: return
        if self.fx: self.fx.play()
        if self.mp and self.kind == 'files': self.mp.play()

AUDIO = AudioHub()
def play_focus(kind): return AUDIO.play(kind)
def stop_focus(fade=True): AUDIO.stop(fade=fade)
SHORT_ADHKAR = ['سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، سُبْحَانَ اللَّهِ الْعَظِيمِ', 'لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ', 'أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ',
                'لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ',
                'اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ', 'رَبِّ زِدْنِي عِلْمًا', 'سُبْحَانَ اللَّهِ، وَالْحَمْدُ لِلَّهِ، وَلَا إِلَٰهَ إِلَّا اللَّهُ، وَاللَّهُ أَكْبَرُ']
HEALTH_MSGS = ['💧 اشرب شوية مية', '👀 بص بعيد عن الشاشة 20 ثانية', '🧍 قوم اتمدد شوية وظبّط قعدتك', '🌬 خد نفس عميق وريّح كتافك']
def wird_state():
    li = li_get(); return li_int('WirdPage', 1, 604, 1), li_int('WirdPages', 1, 20, 1), li.get('WirdDone') == dtm.date.today().isoformat()
def wird_advance():
    page, n, done = wird_state()
    if done: return
    nxt = page + n; nxt = nxt - 604 if nxt > 604 else nxt
    li_set(WirdPage=nxt, WirdDone=dtm.date.today().isoformat())

def emg_get():
    d=load_json(EMG_FILE,{},backup=False)
    if not isinstance(d,dict): d={}
    if d.get('DailyOpenLimitSec'): d['DailyOpenLimitSec']=max(60,min(EMG_MAX_OPEN_SEC,int(d['DailyOpenLimitSec'])))
    if not isinstance(d.get('CategoryCaps'),dict):
        d['CategoryCaps']={'Media':int(d.get('MediaLimitSec',9000) or 9000),'Browser':int(d.get('BrowserLimitSec',7200) or 7200),'Game':int(d.get('GameLimitSec',7200) or 7200)}
    if not isinstance(d.get('CategoryUsedSec'),dict): d['CategoryUsedSec']={'Media':0.0,'Browser':0.0,'Game':0.0}
    return d
def emg_set(**kw):
    d = emg_get(); d.update(kw)
    if d.get('DailyOpenLimitSec') is not None:
        d['DailyOpenLimitSec'] = max(60, min(EMG_MAX_OPEN_SEC, int(d['DailyOpenLimitSec'])))
    save_json(d, EMG_FILE, backup=False)
    return d
def emg_active():
    d = emg_get()
    if not d.get('Active'): return False
    try:
        sd = dtm.date.fromisoformat(d['StartDate']); ed = dtm.date.fromisoformat(d['EndDate'])
        return dtm.date.today() <= ed
    except Exception: return False
def emg_period(): return 0 if dtm.datetime.now().hour < 12 else 1

def emg_period_cap(d, i):
    caps = d.get('PeriodSec') or [10800, 10800]
    bonus = 3600 if d.get('SkipDay') == dtm.date.today().isoformat() and d.get('SkipPeriod') == i else 0
    return min(14400.0, float(caps[i]) + bonus)

def emg_period_used(d, i):
    if d.get('CurrentDate') != dtm.date.today().isoformat(): return 0.0
    return float((d.get('PeriodUsed') or [0.0, 0.0])[i])

def emg_day_info(d=None):
    d = d or emg_get(); today = dtm.date.today()
    try:
        sd = dtm.date.fromisoformat(d['StartDate']); ed = dtm.date.fromisoformat(d['EndDate'])
        total_days = max(1, (ed - sd).days + 1)
        if today < sd:
            return dict(started=False, days_until=(sd - today).days, day_num=0, total_days=total_days, sd=sd, ed=ed)
        day_num = min(total_days, max(1, (today - sd).days + 1))
        return dict(started=True, days_until=0, day_num=day_num, total_days=total_days, sd=sd, ed=ed)
    except Exception:
        return dict(started=False, days_until=0, day_num=1, total_days=1, sd=today, ed=today)
def _emg_day_remaining(d=None):
    d = d or emg_get()
    lim = min(EMG_MAX_OPEN_SEC, max(60, int(d.get('DailyOpenLimitSec') or EMG_MAX_OPEN_SEC)))
    today_s = dtm.date.today().isoformat()
    used = float(d.get('OpenUsedSec', 0.0)) if d.get('CurrentDate') == today_s else 0.0
    return max(0.0, lim - used), lim

def emg_remaining_open_sec(d=None):
    d = d or emg_get(); rem, lim = _emg_day_remaining(d); i = emg_period()
    return max(0.0, min(rem, emg_period_cap(d, i) - emg_period_used(d, i))), lim

def _min_of(x):
    try: return max(1, min(300, int(float(to_ascii_digits(x)))))
    except (ValueError, TypeError): return DEFAULTS['StudyMin']
def mk_lbl(text='', fg=None, size=10, bold=False, align=None, wrap=False, mono=False):
    w = QtWidgets.QLabel(T(text)); w.setWordWrap(wrap)
    w.setAlignment(align if align is not None else (QtCore.Qt.AlignLeading | QtCore.Qt.AlignVCenter))
    w.setFont(QtGui.QFont('Consolas' if mono else FONT, int(round(size)), QtGui.QFont.Bold if bold else QtGui.QFont.Normal))
    if fg: w.setStyleSheet(f'color: {fg};')
    return w
def mk_btn(text, cmd, color=None, bg=None, size=10, pad_y=7):
    b = QtWidgets.QPushButton(T(text).replace('&', '&&')); b.setCursor(QtCore.Qt.PointingHandCursor); c = color or N['Green']
    b.setFont(QtGui.QFont(FONT, int(round(size)), QtGui.QFont.Bold)); bg_col = bg or N['BgInput']
    b.setStyleSheet(f"QPushButton {{ background-color: {bg_col}; color: {c}; border: 1px solid {N['Line']}; border-radius: 10px; padding: {pad_y}px 14px; font-weight: bold; }} QPushButton:hover {{ border-color: {c}; }} QPushButton:pressed {{ background-color: {c}; color: {N['BgDark']}; }} QPushButton:disabled {{ color: {N['TextDim']}; border-color: {N['Line']}; }}")
    if cmd: b.clicked.connect(cmd)
    return b
def mk_ent(val='', fg=None, min_w=None):
    e = QtWidgets.QLineEdit(str(val or '')); e.setMinimumWidth(min(min_w, 100) if min_w else 60)
    if fg: e.setStyleSheet(f'color: {fg};')
    return e
def mk_spin(val, lo, hi, step=1, min_w=70):
    s = QtWidgets.QSpinBox(); s.setRange(lo, hi); s.setSingleStep(step)
    try: s.setValue(int(to_ascii_digits(val)))
    except Exception: s.setValue(lo)
    s.setAlignment(QtCore.Qt.AlignCenter); s.setMinimumWidth(min_w); return s
def mk_combo(values, editable=False, min_w=None):
    c = QtWidgets.QComboBox(); c.setEditable(editable); c.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
    c.setMinimumContentsLength(6); c.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed); c.addItems(list(values))
    if min_w: c.setMinimumWidth(min(min_w, 110))
    return c
def mk_card(accent=None):
    card = QtWidgets.QFrame(); card.setObjectName('Card'); lay = QtWidgets.QVBoxLayout(card); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
    if accent:
        line = QtWidgets.QFrame(); line.setObjectName('AccentLine'); line.setFixedHeight(3)
        line.setStyleSheet(f'background-color: {accent}; border-top-left-radius: 14px; border-top-right-radius: 14px;'); lay.addWidget(line)
    body = QtWidgets.QWidget(); body_lay = QtWidgets.QVBoxLayout(body); body_lay.setContentsMargins(14, 10, 14, 12); body_lay.setSpacing(6); lay.addWidget(body)
    return card, body_lay

class _TwoDigitSpin(QtWidgets.QSpinBox):
    def textFromValue(self, v): return '%02d' % v

class TimesPicker(QtWidgets.QWidget):
    '''اختيار المواعيد بسهولة: اختار الساعة واضغط إضافة، أو اضغط على ميعاد جاهز. اضغط على أي ميعاد في القايمة عشان تحذفه.'''
    changed = QtCore.Signal()
    PRESETS = ['07:00', '12:00', '16:00', '18:00', '20:00', '22:00']
    def __init__(self, text=''):
        super().__init__(); self._times = sorted(set(parse_times(text)))
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(6)
        row = QtWidgets.QHBoxLayout(); row.setSpacing(8)
        box = QtWidgets.QWidget(); box.setLayoutDirection(QtCore.Qt.LeftToRight)
        bl = QtWidgets.QHBoxLayout(box); bl.setContentsMargins(0, 0, 0, 0); bl.setSpacing(6)
        def spin(val, lo, hi):
            sp = _TwoDigitSpin(); sp.setRange(lo, hi); sp.setValue(val); sp.setWrapping(True); sp.setAlignment(QtCore.Qt.AlignCenter)
            sp.setMinimumWidth(72); sp.setFont(QtGui.QFont(FONT, 12, QtGui.QFont.Bold)); sp.setLayoutDirection(QtCore.Qt.LeftToRight); return sp
        self.sp_h = spin(4, 1, 12); self.sp_m = spin(0, 0, 59)
        colon = QtWidgets.QLabel(':'); colon.setFont(QtGui.QFont(FONT, 14, QtGui.QFont.Bold))
        grp = QtWidgets.QButtonGroup(self); self.b_am = QtWidgets.QPushButton('ص'); self.b_pm = QtWidgets.QPushButton('م')
        for bt in (self.b_am, self.b_pm):
            bt.setCheckable(True); bt.setCursor(QtCore.Qt.PointingHandCursor); bt.setFont(QtGui.QFont(FONT, 11, QtGui.QFont.Bold)); grp.addButton(bt)
            bt.setStyleSheet(f"QPushButton {{ background-color: {N['BgInput']}; color: {N['TextDim']}; border: 1px solid {N['Line']}; border-radius: 9px; padding: 6px 14px; }} QPushButton:checked {{ background-color: {N['Green']}; color: {N['BgDark']}; }}")
        grp.setExclusive(True); self.b_pm.setChecked(True)
        for w in (self.sp_h, colon, self.sp_m, self.b_am, self.b_pm): bl.addWidget(w)
        row.addWidget(box); row.addWidget(mk_btn('➕ إضافة', self._add_current, N['Green'], size=9, pad_y=6)); row.addStretch(1); lay.addLayout(row)
        lay.addWidget(mk_lbl('مواعيد جاهزة (اضغط للإضافة):', N['TextDim'], 9))
        pr = QtWidgets.QGridLayout(); pr.setSpacing(6)
        for i, p in enumerate(self.PRESETS): pr.addWidget(mk_btn(fmt_str_12h(p), lambda _=False, v=p: self._add(v), N['Cyan'], size=9, pad_y=4), i // 3, i % 3)
        lay.addLayout(pr)
        self.lbl_cur = mk_lbl('المواعيد المختارة (اضغط على الميعاد لحذفه):', N['TextDim'], 9); lay.addWidget(self.lbl_cur)
        self.grid = QtWidgets.QGridLayout(); self.grid.setSpacing(6); lay.addLayout(self.grid); self._rebuild()
    def text(self): return ', '.join(self._times)
    def _add_current(self):
        h = self.sp_h.value() % 12 + (12 if self.b_pm.isChecked() else 0); self._add('%02d:%02d' % (h, self.sp_m.value()))
    def _add(self, v):
        if v in self._times: return
        self._times = sorted(self._times + [v]); self._rebuild(); self.changed.emit()
    def _remove(self, v):
        if v in self._times: self._times.remove(v); self._rebuild(); self.changed.emit()
    def _rebuild(self):
        while self.grid.count():
            it = self.grid.takeAt(0); w = it.widget()
            if w is not None: w.hide(); w.setParent(None); w.deleteLater()
        if not self._times:
            self.grid.addWidget(mk_lbl('مفيش مواعيد لسه — ضيف ميعاد من فوق', N['Orange'], 9), 0, 0, 1, 3); return
        for i, v in enumerate(self._times): self.grid.addWidget(mk_btn('🕓 %s  ✖' % fmt_str_12h(v), lambda _=False, x=v: self._remove(x), N['Green'], size=9, pad_y=4), i // 3, i % 3)

ICON_CACHE = {}
NAV_ICON = {'dash': 'home', 'settings': 'gear', 'stats': 'chart', 'islamic': 'crescent', 'clock': 'alarm'}
TAB_ICONS = {'  الجلسة  ': '⏱', '  الجدول  ': '📅', '  المواد  ': '📚', '  برامج  ': '🧩', '  المظهر واللغة  ': '🎨', '  الامتحانات والمنهج  ': '🎓', '  مزايا إضافية  ': '✨'}
def tab_text(title): return ('%s  %s' % (TAB_ICONS[title], T(title).strip())) if title in TAB_ICONS else T(title)
def _glyph(name, u, v):
    if name == 'home': return (0.12 <= v <= 0.46 and abs(u - 0.5) <= (v - 0.12) / 0.34 * 0.43) or (0.20 <= u <= 0.80 and 0.44 <= v <= 0.86 and not (0.42 <= u <= 0.58 and 0.62 <= v))
    if name == 'gear':
        dx, dy = u - 0.5, v - 0.5; r = math.hypot(dx, dy); t = (math.atan2(dy, dx) / (2 * math.pi) * 8) % 1.0
        return r >= 0.15 and (r <= 0.34 or (r <= 0.47 and 0.22 <= t <= 0.78))
    if name == 'chart': return any(a <= u <= b and c <= v <= 0.86 for a, b, c in ((0.14, 0.34, 0.55), (0.40, 0.60, 0.30), (0.66, 0.86, 0.14)))
    if name == 'crescent': return math.hypot(u - 0.48, v - 0.5) <= 0.38 and math.hypot(u - 0.64, v - 0.42) > 0.31
    if name == 'alarm':
        r = math.hypot(u - 0.5, v - 0.56)
        return (0.25 <= r <= 0.35) or (abs(u - 0.5) <= 0.03 and 0.36 <= v <= 0.56) or (0.5 <= u <= 0.65 and abs(v - 0.56) <= 0.03) or math.hypot(u - 0.2, v - 0.2) <= 0.11 or math.hypot(u - 0.8, v - 0.2) <= 0.11
    return False
def nav_qicon(name, color, size=22):
    k = (name, color, size)
    if k not in ICON_CACHE:
        img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32); img.fill(QtCore.Qt.transparent); c = QtGui.QColor(color)
        for py in range(size):
            for px in range(size):
                n = sum(1 for sy in range(3) for sx in range(3) if _glyph(name, (px + (sx + 0.5) / 3) / size, (py + (sy + 0.5) / 3) / size))
                if n: img.setPixelColor(px, py, QtGui.QColor(c.red(), c.green(), c.blue(), int(255 * n / 9)))
        ICON_CACHE[k] = QtGui.QIcon(QtGui.QPixmap.fromImage(img))
    return ICON_CACHE[k]

class RingWidget(QtWidgets.QWidget):
    def __init__(self, size=120): super().__init__(); self.pct = 0.0; self.caption = ''; self.setMinimumSize(size, size); self.setMaximumHeight(size + 24)
    def set_data(self, pct, caption=''): self.pct = max(0.0, min(100.0, float(pct))); self.caption = caption; self.update()
    def paintEvent(self, event):
        p = QtGui.QPainter(self); p.setRenderHint(QtGui.QPainter.Antialiasing); w, h = self.width(), self.height()
        s = max(40, min(w, h) - 18); x0, y0 = (w - s) / 2.0, (h - s) / 2.0; lw = max(8, s // 9); rect = QtCore.QRectF(x0, y0, s, s)
        p.setPen(QtGui.QPen(QtGui.QColor(N['BgInput']), lw, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap)); p.drawEllipse(rect)
        if self.pct > 0: p.setPen(QtGui.QPen(QtGui.QColor(N['Green']), lw, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap)); p.drawArc(rect, 90 * 16, int(-self.pct * 3.6 * 16))
        p.setPen(QtGui.QColor(N['Green'])); p.setFont(QtGui.QFont(FONT, max(10, int(s // 5.5)), QtGui.QFont.Bold))
        p.drawText(QtCore.QRectF(x0, y0 - (8 if self.caption else 0), s, s), QtCore.Qt.AlignCenter, '%d%%' % round(self.pct))
        if self.caption:
            p.setPen(QtGui.QColor(N['TextDim'])); p.setFont(QtGui.QFont(FONT, 8))
            p.drawText(QtCore.QRectF(x0, y0 + max(14, s // 6), s, s), QtCore.Qt.AlignCenter, self.caption)

class BarChartWidget(QtWidgets.QWidget):
    def __init__(self, color_key='Cyan', fmt='%.1f'): super().__init__(); self.labels = []; self.values = []; self.color_key = color_key; self.fmt = fmt; self.show_vals = True; self.setMinimumHeight(130)
    def _f(self, v): return self.fmt(v) if callable(self.fmt) else self.fmt % v
    def set_data(self, labels, values): self.labels = list(labels); self.values = list(values); self.update()
    def paintEvent(self, event):
        p = QtGui.QPainter(self); p.setRenderHint(QtGui.QPainter.Antialiasing); w, h = self.width(), self.height()
        if not self.values or max(self.values) <= 0:
            p.setPen(QtGui.QColor(N['TextDim'])); p.setFont(QtGui.QFont(FONT, 10)); p.drawText(self.rect(), QtCore.Qt.AlignCenter, T('لا توجد بيانات بعد')); return
        labels, values = (self.labels[::-1], self.values[::-1]) if LANG == 'ar' else (self.labels, self.values)
        n = len(values); left, bottom, top = (52 if callable(self.fmt) else 38), h - 24, 18; mx = max(values) * 1.15; bw = (w - left - 10) / float(n); p.setFont(QtGui.QFont(FONT, 7))
        for i in range(5):
            y = bottom - (bottom - top) * i / 4.0; p.setPen(QtGui.QColor(N['BgInput'])); p.drawLine(int(left), int(y), w - 8, int(y))
            p.setPen(QtGui.QColor(N['TextDim'])); p.drawText(QtCore.QRectF(0, y - 8, left - 5, 16), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, self._f(mx * i / 4.0))
        bar_col = QtGui.QColor(N[self.color_key])
        for i, (lb, v) in enumerate(zip(labels, values)):
            x0, x1 = left + i * bw + bw * 0.18, left + (i + 1) * bw - bw * 0.18; y = bottom - (bottom - top) * v / mx
            if v > 0:
                p.setBrush(bar_col); p.setPen(QtCore.Qt.NoPen); p.drawRoundedRect(QtCore.QRectF(x0, y, max(2.0, x1 - x0), bottom - y), 4, 4)
                if self.show_vals: p.setPen(QtGui.QColor(N['TextMain'])); p.drawText(QtCore.QRectF(x0 - 8, y - 15, (x1 - x0) + 16, 14), QtCore.Qt.AlignCenter, self._f(v))
            if lb: p.setPen(QtGui.QColor(N['TextDim'])); p.drawText(QtCore.QRectF(x0 - 12, bottom + 3, (x1 - x0) + 24, 18), QtCore.Qt.AlignCenter, lb)

class HBarChartWidget(QtWidgets.QWidget):
    def __init__(self, color_key='Purple', fmt='%.1f'): super().__init__(); self.items = []; self.color_key = color_key; self.fmt = fmt; self.setMinimumHeight(130)
    def _f(self, v): return self.fmt(v) if callable(self.fmt) else self.fmt % v
    def set_data(self, items): self.items = list(items); self.update()
    def paintEvent(self, event):
        p = QtGui.QPainter(self); p.setRenderHint(QtGui.QPainter.Antialiasing); w, h = self.width(), self.height()
        if not self.items:
            p.setPen(QtGui.QColor(N['TextDim'])); p.setFont(QtGui.QFont(FONT, 10)); p.drawText(self.rect(), QtCore.Qt.AlignCenter, T('لا توجد بيانات بعد')); return
        n = len(self.items); rh = min(30.0, (h - 10) / float(n)); lab = int(w * 0.34); mx = max(v for _, v in self.items) or 1.0
        bar_max = max(20.0, w - lab - 86); rtl = LANG == 'ar'; bar_col = QtGui.QColor(N[self.color_key]); p.setFont(QtGui.QFont(FONT, 8))
        for i, (nm, v) in enumerate(self.items):
            y = 5 + i * rh; bw = bar_max * v / mx; nm_txt = T(nm) if len(nm) <= 30 else nm[:28] + '…'
            if rtl:
                p.setPen(QtGui.QColor(N['TextMain'])); p.drawText(QtCore.QRectF(w - lab + 6, y, lab - 10, rh), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, nm_txt)
                x1 = w - lab; p.setBrush(bar_col); p.setPen(QtCore.Qt.NoPen); p.drawRoundedRect(QtCore.QRectF(x1 - bw, y + 4, max(2.0, bw), rh - 8), 4, 4)
                p.setPen(QtGui.QColor(N['TextDim'])); p.drawText(QtCore.QRectF(4, y, max(20.0, x1 - bw - 10), rh), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, self._f(v))
            else:
                p.setPen(QtGui.QColor(N['TextMain'])); p.drawText(QtCore.QRectF(4, y, lab - 10, rh), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, nm_txt)
                x0 = lab; p.setBrush(bar_col); p.setPen(QtCore.Qt.NoPen); p.drawRoundedRect(QtCore.QRectF(x0, y + 4, max(2.0, bw), rh - 8), 4, 4)
                p.setPen(QtGui.QColor(N['TextDim'])); p.drawText(QtCore.QRectF(x0 + bw + 6, y, 80, rh), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, self._f(v))

class SideTabs(QtWidgets.QWidget):
    def __init__(self, parent=None, sidebar_w=172):
        super().__init__(parent); lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        nav_card = QtWidgets.QFrame(); nav_card.setObjectName('Card'); nav_card.setFixedHeight(50)
        self.nav_lay = QtWidgets.QHBoxLayout(nav_card); self.nav_lay.setContentsMargins(8, 5, 8, 5); self.nav_lay.setSpacing(5); self.nav_lay.addStretch(1)
        self.stack = QtWidgets.QStackedWidget(); lay.addWidget(nav_card); lay.addWidget(self.stack, 1); self.btns = []
    def addTab(self, widget, title):
        idx = self.stack.addWidget(widget); b = QtWidgets.QPushButton(title.replace('&', '&&')); b.setObjectName('SideTabBtn'); b.setCursor(QtCore.Qt.PointingHandCursor)
        b.setProperty('active', 'true' if idx == 0 else 'false'); b.setMinimumHeight(36); b.clicked.connect(lambda _=False, i=idx: self.setCurrentIndex(i))
        self.nav_lay.insertWidget(self.nav_lay.count() - 1, b, 1); self.btns.append(b); return idx
    def setCurrentIndex(self, idx):
        if 0 <= idx < self.stack.count():
            self.stack.setCurrentIndex(idx)
            for i, b in enumerate(self.btns): b.setProperty('active', 'true' if i == idx else 'false'); b.style().unpolish(b); b.style().polish(b)
    def select(self, widget):
        idx = self.stack.indexOf(widget)
        if idx >= 0: self.setCurrentIndex(idx)

def _scroll_wrap(widget):
    sa = QtWidgets.QScrollArea(); sa.setFrameShape(QtWidgets.QFrame.NoFrame); sa.setWidgetResizable(True)
    sa.viewport().setAutoFillBackground(False); widget.setAutoFillBackground(False); sa.setWidget(widget); return sa

class TipsPanel(QtWidgets.QFrame):
    def __init__(self, big=False):
        super().__init__(); self.setObjectName('Card'); self.pool = get_study_tips_list(); self.i = li_int('TipIdx', 0, 10 ** 6, 0) % len(self.pool)
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(10, 6, 10, 6); lay.setSpacing(4)
        self.text = mk_lbl('', N['TextMain'], 12 if big else 9, True, QtCore.Qt.AlignCenter, wrap=True)
        self.text.setMinimumHeight(90 if big else 38); lay.addWidget(self.text, 1)
        self.count = mk_lbl('', N['TextDim'], 8, align=QtCore.Qt.AlignCenter)
        if big:
            row = QtWidgets.QHBoxLayout(); row.setSpacing(6)
            row.addWidget(mk_btn('السابقة', lambda: self.step(-1), N['TextDim'], size=8, pad_y=4))
            row.addWidget(self.count, 1)
            row.addWidget(mk_btn('التالية', lambda: self.step(1), N['Purple'], size=8, pad_y=4)); lay.addLayout(row)
        else:
            lay.addWidget(self.count)
        # Lock-screen tips rotate automatically every five minutes; no manual-switch controls while locked.
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(lambda: self.step(1)); self.timer.start(300000); self.show_tip()
    def show_tip(self):
        self.text.setText('💡 ' + self.pool[self.i]); self.count.setText('%d / %d' % (self.i + 1, len(self.pool)))
    def step(self, d):
        self.i = (self.i + d) % len(self.pool); self.timer.start(300000); li_set(TipIdx=self.i); self.show_tip()

class SoundPanel(QtWidgets.QFrame):
    def __init__(self):
        super().__init__(); self.setObjectName('Card')
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(10, 6, 10, 6); lay.setSpacing(4)
        r1 = QtWidgets.QHBoxLayout(); r1.setSpacing(6); r1.addWidget(mk_lbl('🎧', N['Cyan'], 10))
        self.cb = mk_combo([T(n) for n, _ in FOCUS_SOUNDS], min_w=110); self.cb.setCurrentText(focus_label(AUDIO.kind))
        self.cb.activated.connect(lambda _=0: self.apply()); r1.addWidget(self.cb, 1)
        self.btn_dir = mk_btn('📁', self.choose_dir, N['Cyan'], size=9, pad_y=3); self.btn_dir.setToolTip(T('اختار مجلد الموسيقى')); r1.addWidget(self.btn_dir)
        self.btn_next = mk_btn('⏭', lambda: (AUDIO.next(), self.refresh()), N['Cyan'], size=9, pad_y=3); self.btn_next.setToolTip(T('المقطع التالي')); r1.addWidget(self.btn_next); lay.addLayout(r1)
        r2 = QtWidgets.QHBoxLayout(); r2.setSpacing(6); r2.addWidget(mk_lbl('🔊', N['TextDim'], 9))
        self.vol = QtWidgets.QSlider(QtCore.Qt.Horizontal); self.vol.setRange(0, 100); self.vol.setValue(AUDIO.volume()); self.vol.valueChanged.connect(AUDIO.set_volume); r2.addWidget(self.vol, 1); lay.addLayout(r2)
        r3 = QtWidgets.QHBoxLayout(); r3.setSpacing(6); r3.addWidget(mk_lbl('🌙 ' + T('مؤقت النوم:'), N['TextDim'], 8))
        self._sleep_opts = [(0, 'إيقاف'), (15, '15 د'), (30, '30 د'), (45, '45 د'), (60, '60 د'), (90, '90 د')]
        self.cb_sleep = mk_combo([T(lbl) for _, lbl in self._sleep_opts], min_w=85)
        self.cb_sleep.activated.connect(lambda idx: AUDIO.set_sleep_timer(self._sleep_opts[idx][0]))
        r3.addWidget(self.cb_sleep); self.l_sleep = mk_lbl('', N['Purple'], 8, True); r3.addWidget(self.l_sleep, 1); lay.addLayout(r3)
        self.now = mk_lbl('', N['TextDim'], 8, align=QtCore.Qt.AlignCenter); lay.addWidget(self.now)
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(700); self.refresh()
    def refresh(self):
        name = AUDIO.track_name(); self.btn_next.setEnabled(bool(name)); self.now.setVisible(bool(name))
        if name: self.now.setText('♪ ' + (name if len(name) <= 38 else name[:37] + '…'))
        if AUDIO.kind is None and self.cb.currentIndex() != 0 and not self.cb.view().isVisible(): self.cb.setCurrentIndex(0)
        rem = AUDIO.sleep_remaining_sec()
        self.l_sleep.setText(fmt_time(rem) if rem > 0 else '')
        if rem == 0 and self.cb_sleep.currentIndex() != 0 and not self.cb_sleep.view().isVisible(): self.cb_sleep.setCurrentIndex(0)
    def apply(self):
        k = focus_kind(self.cb.currentText())
        if k == 'files' and not music_files(): self.choose_dir(); return
        play_focus(k); self.refresh()
    def choose_dir(self):
        d = QtWidgets.QFileDialog.getExistingDirectory(self.window(), T('اختار مجلد الموسيقى'), li_get().get('MusicDir') or os.path.expanduser('~'),
                                                       QtWidgets.QFileDialog.ShowDirsOnly | QtWidgets.QFileDialog.DontUseNativeDialog)
        if d:
            li_set(MusicDir=d)
            if music_files(): self.cb.setCurrentText(focus_label('files')); AUDIO.idx = 0; play_focus('files')
            else: show_msg('المجلد ده مفيهوش ملفات صوت (mp3 / wav / m4a).', 'warning'); self.cb.setCurrentIndex(0); stop_focus(False)
        elif not music_files(): self.cb.setCurrentIndex(0); stop_focus(False)
        self.refresh()
SALAWAT = ['اللَّهُمَّ صَلِّ وَسَلِّمْ وَبَارِكْ عَلَى نَبِيِّنَا مُحَمَّدٍ',
           'اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ وَعَلَى آلِ مُحَمَّدٍ كَمَا صَلَّيْتَ عَلَى آلِ إِبْرَاهِيمَ إِنَّكَ حَمِيدٌ مَجِيدٌ، اللَّهُمَّ بَارِكْ عَلَى مُحَمَّدٍ وَعَلَى آلِ مُحَمَّدٍ كَمَا بَارَكْتَ عَلَى آلِ إِبْرَاهِيمَ إِنَّكَ حَمِيدٌ مَجِيدٌ',
           'اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى عَبْدِكَ وَرَسُولِكَ مُحَمَّدٍ',
           'صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ']
SALAWAT_SUB = ['قال ﷺ: «مَنْ صَلَّى عَلَيَّ صَلَاةً صَلَّى اللَّهُ عَلَيْهِ بِهَا عَشْرًا» (رواه مسلم)',
               '«إِنَّ اللَّهَ وَمَلَائِكَتَهُ يُصَلُّونَ عَلَى النَّبِيِّ ۚ يَا أَيُّهَا الَّذِينَ آمَنُوا صَلُّوا عَلَيْهِ وَسَلِّمُوا تَسْلِيمًا» (الأحزاب: 56)']
DUAS = [('رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ', 'البقرة: 201'),
        ('رَبِّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً مِنْ لِسَانِي يَفْقَهُوا قَوْلِي', 'طه: 25 - 28'),
        ('رَبِّ زِدْنِي عِلْمًا', 'طه: 114'),
        ('رَبَّنَا لَا تُؤَاخِذْنَا إِنْ نَسِينَا أَوْ أَخْطَأْنَا', 'البقرة: 286'),
        ('حَسْبِيَ اللَّهُ لَا إِلَهَ إِلَّا هُوَ عَلَيْهِ تَوَكَّلْتُ وَهُوَ رَبُّ الْعَرْشِ الْعَظِيمِ', 'التوبة: 129'),
        ('لَا إِلَهَ إِلَّا أَنْتَ سُبْحَانَكَ إِنِّي كُنْتُ مِنَ الظَّالِمِينَ', 'الأنبياء: 87'),
        ('رَبَّنَا هَبْ لَنَا مِنْ لَدُنْكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا', 'الكهف: 10'),
        ('رَبَّنَا تَقَبَّلْ مِنَّا إِنَّكَ أَنْتَ السَّمِيعُ الْعَلِيمُ', 'البقرة: 127'),
        ('اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا، وَرِزْقًا طَيِّبًا، وَعَمَلًا مُتَقَبَّلًا', 'ابن ماجه'),
        ('اللَّهُمَّ انْفَعْنِي بِمَا عَلَّمْتَنِي، وَعَلِّمْنِي مَا يَنْفَعُنِي، وَزِدْنِي عِلْمًا', 'الترمذي وابن ماجه'),
        ('اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ وَشُكْرِكَ وَحُسْنِ عِبَادَتِكَ', 'أبو داود والنسائي'),
        ('اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ، وَالْعَجْزِ وَالْكَسَلِ', 'البخاري'),
        ('اللَّهُمَّ إِنِّي أَسْأَلُكَ الْهُدَى وَالتُّقَى وَالْعَفَافَ وَالْغِنَى', 'مسلم'),
        ('يَا حَيُّ يَا قَيُّومُ بِرَحْمَتِكَ أَسْتَغِيثُ', 'الترمذي'),
        ('اللَّهُمَّ لَا سَهْلَ إِلَّا مَا جَعَلْتَهُ سَهْلًا، وَأَنْتَ تَجْعَلُ الْحَزْنَ إِذَا شِئْتَ سَهْلًا', 'ابن حبان')]
PRAYER_GRACE_SEC = 10 * 60
_PRAYER_FETCH_TS = [0.0]

def pending_prayers():
    cache = load_json(PRAYER_CACHE_FILE, {}, backup=False) or {}; today = dtm.date.today().isoformat()
    if not str(cache.get('key', '')).startswith(today):
        if time.time() - _PRAYER_FETCH_TS[0] > 180:
            _PRAYER_FETCH_TS[0] = time.time(); threading.Thread(target=lambda: fetch_prayer_times(get_city(), force=False), daemon=True).start()
        return []
    timings = (cache.get('data') or {}).get('timings') or {}; done = get_today_prayers(); now = dtm.datetime.now(); out = []
    for k in FARD_KEYS:
        try: hh, mm = map(int, str(timings.get(k) or '')[:5].split(':'))
        except ValueError: continue
        if (now - now.replace(hour=hh, minute=mm, second=0, microsecond=0)).total_seconds() >= PRAYER_GRACE_SEC and not done.get(k): out.append((k, PRAYER_NAMES[k]))
    return out

def current_pending_prayer():
    '''يرجع الفرض الحالي بس (مش كل صلوات اليوم اللي فاتت)'''
    cache = load_json(PRAYER_CACHE_FILE, {}, backup=False) or {}; today = dtm.date.today().isoformat()
    if not str(cache.get('key', '')).startswith(today):
        if time.time() - _PRAYER_FETCH_TS[0] > 180:
            _PRAYER_FETCH_TS[0] = time.time(); threading.Thread(target=lambda: fetch_prayer_times(get_city(), force=False), daemon=True).start()
        return None
    timings = (cache.get('data') or {}).get('timings') or {}; done = get_today_prayers(); now = dtm.datetime.now()
    latest = None
    for k in FARD_KEYS:
        try: hh, mm = map(int, str(timings.get(k) or '')[:5].split(':'))
        except ValueError: continue
        when = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if now >= when: latest = (k, PRAYER_NAMES[k], (now - when).total_seconds())
    if latest and latest[2] >= PRAYER_GRACE_SEC and not done.get(latest[0]):
        return (latest[0], latest[1])
    return None

class ReminderPopup(QtWidgets.QWidget):
    '''نافذة عايمة فوق أي شاشة (حتى القفل) من غير ما تخطف التركيز'''
    def __init__(self, center):
        super().__init__(None, QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        self.center = center; self.kind = ''; self.card = None
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True); self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight); self.setFixedWidth(430)
        self.outer = QtWidgets.QVBoxLayout(self); self.outer.setContentsMargins(10, 10, 10, 14)
        self.timer = QtCore.QTimer(self); self.timer.setSingleShot(True); self.timer.timeout.connect(self.dismiss)
    def present(self, kind, accent, title, text, sub='', rows=(), big=False, timeout=45):
        self.kind = kind
        if self.card is not None: self.outer.removeWidget(self.card); self.card.hide(); self.card.setParent(None); self.card.deleteLater()
        card, body = mk_card(accent); self.card = card; self.outer.addWidget(card)
        sh = QtWidgets.QGraphicsDropShadowEffect(card); sh.setBlurRadius(26); sh.setOffset(0, 4); sh.setColor(QtGui.QColor(0, 0, 0, 110)); card.setGraphicsEffect(sh)
        body.setSpacing(8); body.addWidget(mk_lbl(title, accent, 12, True))
        body.addWidget(mk_lbl(text, N['TextMain'], 16 if big else 11, True, QtCore.Qt.AlignCenter, wrap=True))
        if sub: body.addWidget(mk_lbl(sub, N['TextDim'], 9, align=QtCore.Qt.AlignCenter, wrap=True))
        for r in rows:
            hl = QtWidgets.QHBoxLayout(); hl.setSpacing(6)
            for label, col, fn in r: hl.addWidget(mk_btn(label, fn, col, size=9, pad_y=6), 1)
            body.addLayout(hl)
        self._refit(); self.show(); self.raise_(); self._refit(); QtCore.QTimer.singleShot(0, self._refit); QtCore.QTimer.singleShot(80, self._refit)
        self.timer.start(int(timeout * 1000))
    def _refit(self):
        if self.card is None: return
        self.card.ensurePolished(); lay = self.layout(); lay.invalidate(); lay.activate()
        h = max(lay.totalHeightForWidth(self.width()), lay.totalSizeHint().height(), 120); scr = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.setFixedHeight(h); self.move(scr.x() + 14, scr.y() + scr.height() - h - 14)
    def dismiss(self):
        self.timer.stop(); self.hide(); self.center.closed(self.kind)

class ReminderCenter(QtCore.QObject):
    def __init__(self):
        super().__init__(); now = time.monotonic(); self.t0 = now; self.pop = None
        self.last = dict(prayer=now, salawat=now, dua=now, any=now - 300)
        self.prayer_cnt = {}; self.dismissed = set(); self._day = dtm.date.today().isoformat()
        self.sal_i = random.randrange(len(SALAWAT)); self.dua_i = random.randrange(len(DUAS)); self.demo_i = 0
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(20000)
    def popup(self):
        if self.pop is None: self.pop = ReminderPopup(self)
        return self.pop
    def closed(self, kind):
        now = time.monotonic()
        if kind in self.last: self.last[kind] = now
        self.last['any'] = now
    def dismiss(self): self.popup().dismiss()
    def _praying(self):
        p = UIREF.get('lock_win') or UIREF.get('parent')
        S, D = getattr(p, 'S', None), getattr(p, 'D', None)
        return bool((isinstance(S, dict) and S.get('Prayer')) or (isinstance(D, dict) and D.get('Prayer')))
    def _chime(self):
        if li_get().get('RemindSound', True): play_alert()
    def tick(self):
        try: self._tick()
        except Exception as e: dbg('reminders %r' % e)
    def _tick(self):
        today = dtm.date.today().isoformat()
        if today != self._day:
            self._day = today; self.prayer_cnt.clear(); self.dismissed.clear()
        now = time.monotonic(); li = li_get()
        if not li.get('RemindOn', True) or now - self.t0 < 45 or ALARM_STATE['ringing']: return
        if is_fullscreen_or_game():
            if self.pop is not None and self.pop.isVisible(): self.pop.dismiss()
            self._skip_due_in_game(li, now)
            return
        if (self.pop is not None and self.pop.isVisible()) or QtWidgets.QApplication.activeModalWidget() is not None: return
        if now - self.last['any'] < 300: return
        def mins(key, d):
            try: return max(0, min(600, int(to_ascii_digits(str(li.get(key, d))))))
            except ValueError: return d
        pm = mins('RemindPrayerMin', 20)
        cur_p = current_pending_prayer()
        if pm and cur_p and not self._praying():
            pk, pn = cur_p
            if pk not in self.dismissed and self.prayer_cnt.get(pk, 0) < 2:
                gap = max(600, pm * 60)
                if self.prayer_cnt.get(pk, 0) == 0 or (now - self.last['prayer'] >= gap):
                    self.prayer_cnt[pk] = self.prayer_cnt.get(pk, 0) + 1
                    self.show_prayer([(pk, pn)]); return
        sm, dm = mins('RemindSalawatMin', 30), mins('RemindDuaMin', 45)
        if sm and now - self.last['salawat'] >= max(600, sm * 60): self.show_salawat(); return
        if dm and now - self.last['dua'] >= max(600, dm * 60): self.show_dua()
    def _skip_due_in_game(self, li, now):
        '''أي إشعار ميعاده جه وانت في لعبة بيتلغي — مش هيظهر لما تخرج، هيظهر في ميعاده الجاي بس'''
        def mins(key, d):
            try: return max(0, min(600, int(to_ascii_digits(str(li.get(key, d))))))
            except ValueError: return d
        for kind, key, d in (('prayer', 'RemindPrayerMin', 20), ('salawat', 'RemindSalawatMin', 30), ('dua', 'RemindDuaMin', 45)):
            m = mins(key, d)
            if m and now - self.last[kind] >= max(600, m * 60): self.last[kind] = now
        pm = mins('RemindPrayerMin', 20); cur_p = current_pending_prayer()
        if pm and cur_p and cur_p[0] not in self.dismissed and self.prayer_cnt.get(cur_p[0], 0) == 0 and not self._praying():
            self.prayer_cnt[cur_p[0]] = 1; self.last['prayer'] = now
    def show_start(self, msg, on_yes):
        '''إشعار "تحب نبدأ؟" — عايم من غير ما يخطف التركيز، وبيختفي لوحده لو اتجاهل'''
        def yes(): self.dismiss(); on_yes()
        self.popup().present('start', N['Cyan'], T('📚 وقت المذاكرة'), msg, T('لو تجاهلته مش هيظهر تاني غير في الميعاد الجاي'),
                             [[(T('📚 يلا نبدأ'), N['Green'], yes)], [(T('⏭ مش دلوقتي'), N['TextDim'], self.dismiss)]], big=True, timeout=60)
        self._chime()
    def show_prayer(self, pend, chime=True, sample=False):
        self.last['prayer'] = time.monotonic(); pk, pn = pend[0]
        rows = [
            [(T('✅ صليت %s') % T(pn), N['Green'], lambda k=pk: self._prayed([k], sample))],
            [(T('تجاهل هذا الفرض'), N['TextDim'], lambda k=pk: self._dismiss_prayer(k, sample)),
             (T('⏳ انتظر حتى الإشعار التالي'), N['Orange'], self.dismiss)],
        ]
        self.popup().present('prayer', N['Green'], T('🕌 تذكير بالصلاة'), T('لسه ما علّمتش إنك صلّيت:') + ' ' + T(pn),
                             '«إِنَّ الصَّلَاةَ كَانَتْ عَلَى الْمُؤْمِنِينَ كِتَابًا مَوْقُوتًا» (النساء: 103)', rows)
        if chime: self._chime()
    def _dismiss_prayer(self, k, sample=False):
        if not sample: self.dismissed.add(k)
        self.dismiss()
    def _prayed(self, keys, sample=False):
        if not sample:
            for k in keys: mark_prayer_done(k, True); self.dismissed.add(k)
            try:
                p = UIREF.get('full_app') or UIREF.get('parent')
                if p and hasattr(p, 'islamic'): p.islamic.refresh_fard_ui()
            except Exception: pass
        self.popup().present('prayer', N['Green'], T('🕌 تذكير بالصلاة'), T('تقبّل الله طاعتك 🤍'), '', (), timeout=4)
    def show_salawat(self, chime=True):
        self.last['salawat'] = time.monotonic(); self.sal_i += 1
        self.popup().present('salawat', N['Cyan'], T('🤍 صلّ على النبي ﷺ'), SALAWAT[self.sal_i % len(SALAWAT)], SALAWAT_SUB[self.sal_i % len(SALAWAT_SUB)],
                             [[(T('✔ صلّيت عليه ﷺ'), N['Green'], self.dismiss)], [(T('⏳ انتظر حتى الإشعار التالي'), N['Orange'], self.dismiss)]], big=True)
        if chime: self._chime()
    def show_dua(self, chime=True):
        self.last['dua'] = time.monotonic(); self.dua_i += 1; text, src = DUAS[self.dua_i % len(DUAS)]
        self.popup().present('dua', N['Purple'], T('🤲 دعاء'), text, src, [[(T('🤲 آمين'), N['Green'], self.dismiss)], [(T('⏳ انتظر حتى الإشعار التالي'), N['Orange'], self.dismiss)]], big=True)
        if chime: self._chime()
    def demo(self):
        i = self.demo_i % 3; self.demo_i += 1
        if i == 0:
            p = current_pending_prayer()
            self.show_prayer([p] if p else [('Dhuhr', PRAYER_NAMES['Dhuhr'])], sample=(p is None))
        elif i == 1: self.show_salawat()
        else: self.show_dua()

def _simple_dialog(parent, title, widget, w=460, h=260):
    dlg = QtWidgets.QDialog(parent); dlg.setWindowTitle(T(title)); dlg.resize(w, h)
    dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
    lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(14, 12, 14, 12); lay.setSpacing(8)
    lay.addWidget(widget, 1); lay.addWidget(mk_btn('إغلاق', dlg.accept, N['Green'], size=10, pad_y=6)); set_win_dark_bar(dlg, THEME == 'dark'); return dlg

def show_tips_dialog(parent): _simple_dialog(parent, '💡 نصايح المذاكرة', TipsPanel(big=True)).exec()
def show_music_dialog(parent): _simple_dialog(parent, '🎧 الموسيقى والأصوات', SoundPanel(), 420, 210).exec()

ABOUT_FEATURES = [
    ('🔒', 'قفل المذاكرة', 'بيقفل البرامج والمواقع المشتتة ويسيب المنصة والمساعد بس', 'Study lock', 'Blocks distracting apps and sites, leaving only your platform and AI'),
    ('📅', 'جدول وفترات', 'جدول أسبوعي لـ3 مواد، وفترات ببريك قصير وطويل', 'Schedule & periods', 'Weekly plan for 3 subjects with short and long breaks'),
    ('🚨', 'وضع الامتحانات الطارئ', 'قفل 24 ساعة ورصيد فتح يومي أقصاه 6 ساعات', 'Emergency exam mode', '24-hour lock with a daily open-time budget of up to 6 hours'),
    ('▶', 'بلاي ليست اليوتيوب', 'فيديوهات المادة بس من غير اقتراحات، وتكمّل من حيث وقفت', 'YouTube playlists', 'Only the subject videos, no suggestions, resume where you stopped'),
    ('🕌', 'القسم الديني', 'مواقيت وأذان وأذكار وورد ومصحف وسنن وتقويم هجري', 'Islamic section', 'Prayer times, adhan, adhkar, wird, Quran, sunnah and Hijri calendar'),
    ('🔔', 'تذكيرات عايمة', 'الصلاة اللي فاتتك والصلاة على النبي ﷺ والأدعية، فوق أي قفل', 'Floating reminders', 'Missed prayers, salawat and duas, shown over any lock'),
    ('🎧', 'أصوات وموسيقى', 'عصافير الصباح وبيانو وألحان هادية ومؤقت نوم وموسيقى من جهازك', 'Sounds & music', 'Morning birds, soft piano, sleep timer and music from your PC'),
    ('💡', 'نصايح المذاكرة', '%d نصيحة مكتوبة جوه البرنامج', 'Study tips', '%d tips built into the app'),
    ('📊', 'إحصائيات وتقارير', 'رسوم بيانية وتقرير أسبوعي وتقرير PDF', 'Statistics & reports', 'Charts, a weekly report and a PDF report'),
    ('⏰', 'منبه ومؤقت', 'بيظهر فوق كل النوافذ ويتوقف بزرار', 'Alarm & timer', 'Appears over every window and stops with one button'),
    ('🛡', 'حماية من الخروج', 'الخروج الطارئ بانتظار وأكواد (+5د لكل غلطة)، ومراقب بيرجّع القفل', 'Tamper protection', 'Emergency exit needs wait and codes; a watchdog restores the lock'),
    ('🌗', 'مظهر ولغتين', 'أسود صافي أو أبيض صافي، عربي وإنجليزي، ونسخ احتياطي', 'Look & languages', 'Pure black or pure white, Arabic/English, and backup'),
]

class AboutDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, first=False):
        super().__init__(parent); ar = LANG == 'ar'; self.first = first
        self.setWindowTitle(('مرحباً بك في %s' if ar else 'Welcome to %s') % APP_NAME if first else ('عن البرنامج' if ar else 'About'))
        self.setModal(True); self.resize(720, min(830, QtWidgets.QApplication.primaryScreen().availableGeometry().height() - 50)); self.setLayoutDirection(QtCore.Qt.RightToLeft if ar else QtCore.Qt.LeftToRight)
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(20, 14, 20, 16); lay.setSpacing(8)
        bar = QtWidgets.QFrame(); bar.setFixedHeight(4); bar.setStyleSheet(f'background-color: {N["Green"]}; border-radius: 2px;'); lay.addWidget(bar)
        ico = ensure_app_ico(); logo = QtWidgets.QLabel(); logo.setAlignment(QtCore.Qt.AlignCenter)
        pm = QtGui.QIcon(ico).pixmap(64, 64) if ico else QtGui.QPixmap()
        if pm.isNull(): logo.setText('🔒'); logo.setFont(QtGui.QFont(FONT, 32))
        else: logo.setPixmap(pm)
        lay.addWidget(logo)
        lay.addWidget(mk_lbl(APP_NAME, N['Green'], 28, True, QtCore.Qt.AlignCenter))
        lay.addWidget(mk_lbl(('الإصدار %s' if ar else 'Version %s') % APP_VERSION, N['TextDim'], 9, align=QtCore.Qt.AlignCenter))
        lay.addWidget(mk_lbl('رفيقك المتكامل للمذاكرة والانضباط والقسم الديني' if ar else 'Your all-in-one companion for study, discipline and faith', N['Cyan'], 11, True, QtCore.Qt.AlignCenter, wrap=True))
        grid_w = QtWidgets.QWidget(); grid = QtWidgets.QGridLayout(grid_w); grid.setContentsMargins(2, 6, 2, 6); grid.setSpacing(8)
        for c in range(2): grid.setColumnStretch(c, 1)
        for i, (icon, ta, sa, te, se) in enumerate(ABOUT_FEATURES):
            sub = (sa if ar else se); sub = sub % len(STUDY_TIPS) if '%d' in sub else sub
            cell = QtWidgets.QFrame(); cell.setObjectName('RowCard'); hl = QtWidgets.QHBoxLayout(cell); hl.setContentsMargins(10, 8, 10, 8); hl.setSpacing(10)
            ic = mk_lbl(icon, N['Green'], 18, True, QtCore.Qt.AlignCenter); ic.setFixedWidth(34); hl.addWidget(ic)
            col = QtWidgets.QVBoxLayout(); col.setSpacing(2); col.addWidget(mk_lbl(ta if ar else te, N['TextMain'], 10, True, wrap=True)); col.addWidget(mk_lbl(sub, N['TextDim'], 9, wrap=True)); hl.addLayout(col, 1)
            grid.addWidget(cell, i // 2, i % 2)
        lay.addWidget(_scroll_wrap(grid_w), 1)
        foot = QtWidgets.QFrame(); foot.setObjectName('Card'); fl = QtWidgets.QVBoxLayout(foot); fl.setContentsMargins(14, 10, 14, 10); fl.setSpacing(2)
        for text, col, size, bold in (('KM Product', N['TextMain'], 20, True), ('Kareem Moussa', N['Cyan'], 13, True), ('© %d KM Product. All rights reserved.' % dtm.date.today().year, N['TextDim'], 8, False)):
            l = mk_lbl(text, col, size, bold, QtCore.Qt.AlignCenter); l.setLayoutDirection(QtCore.Qt.LeftToRight); fl.addWidget(l)
        lay.addWidget(foot)
        lay.addWidget(mk_btn(('🚀 ابدأ الآن' if first else 'إغلاق') if ar else ('🚀 Get started' if first else 'Close'), self.accept, N['Green'], size=12 if first else 10, pad_y=9 if first else 6))
    def showEvent(self, e): super().showEvent(e); set_win_dark_bar(self, THEME == 'dark')

def show_about_dialog(parent): AboutDialog(parent).exec()
def export_pdf_report(path, days):
    ar = LANG == 'ar'; today = dtm.date.today(); dl = [today - dtm.timedelta(days=i) for i in range(days - 1, -1, -1)]
    mins, opened, dist = minutes_by_day(), open_minutes_by_day(), distracts_by_day(); subs = minutes_by_subject(days)
    hours = [mins.get(d.isoformat(), 0.0) / 60.0 for d in dl]; total = sum(hours); top = max(hours + [0.01])
    names = dict(WEEKDAYS)
    L = (lambda a, e: a) if ar else (lambda a, e: e)
    def row(cells, head=False):
        tag = 'th' if head else 'td'; cells = list(reversed(cells)) if ar else cells
        return '<tr>%s</tr>' % ''.join('<%s align="center"%s>%s</%s>' % (tag, ' bgcolor="#eeeeee"' if head else '', c, tag) for c in cells)
    def table(head, rows): return '<table width="100%%" border="1" cellspacing="0" cellpadding="5">%s%s</table>' % (row(head, True), ''.join(row(r) for r in rows))
    day_rows = []
    for d, h in zip(dl, hours):
        k = d.isoformat()
        day_rows.append([html.escape(names[(d.weekday() + 1) % 7]), d.strftime('%d/%m/%Y'), fmt_dur(h * 60.0), '█' * int(round(h / top * 15)) or '—',
                         fmt_dur(opened.get(k, 0.0)), '%d' % dist.get(k, 0)])
    sub_rows = [[html.escape(T(k) or L('بدون اسم', 'Unnamed')), fmt_dur(v)] for k, v in sorted(subs.items(), key=lambda kv: -kv[1])] or [['—', '—']]
    summary = [[L('إجمالي وقت المذاكرة', 'Total study time'), fmt_dur(total * 60.0)], [L('متوسط اليوم', 'Daily average'), fmt_dur(total * 60.0 / days)],
               [L('أيام ذاكرت فيها', 'Days studied'), '%d / %d' % (sum(1 for h in hours if h > 0), days)],
               [L('سلسلة الأيام', 'Streak'), '%d' % get_streak()], [L('هدف اليوم (ساعات)', 'Daily goal (hours)'), '%d' % goal_hours()]]
    doc_html = ('<div dir="%s"><h1 align="center">Riwaq — %s</h1><p align="center">%s %s — %s</p><h3>%s</h3>%s<h3>%s</h3>%s<h3>%s</h3>%s</div>') % (
        'rtl' if ar else 'ltr', L('تقرير المذاكرة', 'Study report'), L('الفترة:', 'Period:'), dl[0].strftime('%d/%m/%Y'), today.strftime('%d/%m/%Y'),
        L('الملخص', 'Summary'), table([L('البند', 'Item'), L('القيمة', 'Value')], summary),
        L('حسب المادة', 'By subject'), table([L('المادة', 'Subject'), L('الوقت', 'Time')], sub_rows),
        L('يوم بيوم', 'Day by day'), table([L('اليوم', 'Day'), L('التاريخ', 'Date'), L('وقت المذاكرة', 'Study time'), L('الرسم', 'Chart'), L('فتح طارئ', 'Open'), L('تشتت (مرة)', 'Distractions (count)')], day_rows))
    doc_html = doc_html.replace('</div>', '<p align="center" dir="ltr" style="color:#777777">KM Product — Kareem Moussa</p></div>')
    w = QtGui.QPdfWriter(path); w.setPageSize(QtGui.QPageSize(QtGui.QPageSize.A4)); w.setPageMargins(QtCore.QMarginsF(14, 14, 14, 14), QtGui.QPageLayout.Millimeter)
    doc = QtGui.QTextDocument(); doc.setDefaultFont(QtGui.QFont(FONT, 10))
    opt = doc.defaultTextOption(); opt.setTextDirection(QtCore.Qt.RightToLeft if ar else QtCore.Qt.LeftToRight); doc.setDefaultTextOption(opt)
    doc.setHtml(doc_html); doc.print_(w)

def show_code_challenge(parent, code, title):
    dlg = QtWidgets.QDialog(parent if (parent and parent.isVisible()) else None)
    dlg.setWindowTitle(T(title)); dlg.setModal(True); dlg.setFixedSize(430, 265)
    dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight); _bring_to_front(dlg)
    lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(16, 12, 16, 14); lay.setSpacing(8)
    bar = QtWidgets.QFrame(); bar.setFixedHeight(4); bar.setStyleSheet(f'background-color: {N["Red"]}; border-radius: 2px;'); lay.addWidget(bar)
    lbl_code = QtWidgets.QLabel(code); lbl_code.setAlignment(QtCore.Qt.AlignCenter); lbl_code.setFont(QtGui.QFont('Consolas', 30, QtGui.QFont.Bold))
    lbl_code.setStyleSheet(f'background-color: {N["BgInput"]}; color: {N["Red"]}; border: 1px solid {N["Red"]}; border-radius: 12px; padding: 10px;'); lay.addWidget(lbl_code)
    rem = [CODE_SHOW_SEC]
    lt = mk_lbl(('باقي %d ثانية' if LANG == 'ar' else '%d s left') % CODE_SHOW_SEC, N['Orange'], 11, True, QtCore.Qt.AlignCenter); lay.addWidget(lt)
    edit = QtWidgets.QLineEdit(); edit.setAlignment(QtCore.Qt.AlignCenter); edit.setFont(QtGui.QFont('Consolas', 17, QtGui.QFont.Bold)); lay.addWidget(edit)
    res = [False]
    def verify(): res[0] = normalize_ar(edit.text().strip().upper()) == normalize_ar(code.upper()); dlg.accept()
    lay.addWidget(mk_btn('تحقق', verify, N['Green'], size=11), alignment=QtCore.Qt.AlignCenter); edit.returnPressed.connect(verify)
    tmr = QtCore.QTimer(dlg)
    def countdown():
        rem[0] -= 1; lt.setText(('باقي %d ثانية' if LANG == 'ar' else '%d s left') % rem[0])
        if rem[0] <= 0: tmr.stop(); dlg.reject()
    tmr.timeout.connect(countdown); tmr.start(1000); edit.setFocus(); dlg.exec(); tmr.stop(); return res[0]

ALARM_STATE = {'ringing': False}; _ADHAN_FIRED = {'key': ''}

def show_alarm_popup(parent, alarm, is_snooze):
    ALARM_STATE['ringing'] = True; start_alarm_sound()
    own_p = parent if (parent is not None and parent.isVisible()) else None
    dlg = QtWidgets.QDialog(own_p); dlg.setWindowTitle('⏰ تنبيه المنبه!' if LANG == 'ar' else '⏰ Alarm!')
    dlg.setModal(True); dlg.setFixedSize(450, 265); dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight); _bring_to_front(dlg)
    lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(16, 12, 16, 16); lay.setSpacing(8)
    bar = QtWidgets.QFrame(); bar.setFixedHeight(6); bar.setStyleSheet(f'background-color: {N["Red"]}; border-radius: 3px;'); lay.addWidget(bar)
    hdr_txt = ('⏰ انتهت الغفوة — المنبه بيرن!' if is_snooze else '⏰ حان الوقت — المنبه بيرن!') if LANG == 'ar' else ('⏰ Snooze ended — Alarm!' if is_snooze else '⏰ Time is up — Alarm!')
    hdr = mk_lbl(hdr_txt, N['Red'], 13, True, QtCore.Qt.AlignCenter); lay.addWidget(hdr)
    lay.addWidget(mk_lbl(fmt_12h(alarm['Hour'], alarm['Minute']), N['Orange'], 24, True, QtCore.Qt.AlignCenter, mono=True))
    lay.addWidget(mk_lbl(alarm['Label'], N['TextMain'], 11, True, QtCore.Qt.AlignCenter))
    action = ['Stop']; row = QtWidgets.QHBoxLayout()
    def done(a): action[0] = a; dlg.accept()
    row.addWidget(mk_btn('🔕 إيقاف المنبه', lambda: done('Stop'), N['Red'], size=11, pad_y=9))
    row.addWidget(mk_btn('😴 غفوة (5 دقائق)', lambda: done('Snooze'), N['Orange'], size=11, pad_y=9)); lay.addLayout(row)
    flash = [False]; tmr = QtCore.QTimer(dlg)
    def blink(): flash[0] = not flash[0]; c = N['Orange'] if flash[0] else N['Red']; bar.setStyleSheet(f'background-color: {c}; border-radius: 3px;'); hdr.setStyleSheet(f'color: {c};')
    tmr.timeout.connect(blink); tmr.start(450)
    try: dlg.exec()
    finally: tmr.stop(); stop_alarm_sound(); ALARM_STATE['ringing'] = False
    al = load_alarms(); msg = None
    for a in al:
        if a['Id'] == alarm['Id']:
            if action[0] == 'Snooze':
                nxt = dtm.datetime.now() + dtm.timedelta(minutes=5); a['SnoozeUntil'] = nxt.strftime('%Y-%m-%d %H:%M:%S')
                msg = ('تم تفعيل الغفوة لمدة 5 دقائق!\nهيرن تاني الساعة %s' if LANG == 'ar' else 'Snoozed 5 min! Next at %s') % fmt_12h(nxt.hour, nxt.minute)
            else:
                a['SnoozeUntil'] = ''
                if a['Mode'] == 'Once': a['Enabled'] = False
            break
    save_alarms(al)
    if msg: show_msg(msg)

def show_timer_done(parent):
    ALARM_STATE['ringing'] = True; start_alarm_sound()
    own_p = parent if (parent is not None and parent.isVisible()) else None
    dlg = QtWidgets.QDialog(own_p); dlg.setWindowTitle(T('⏱ انتهى وقت المؤقت!')); dlg.setModal(True); dlg.setFixedSize(380, 205); _bring_to_front(dlg)
    lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(16, 20, 16, 16)
    lay.addWidget(mk_lbl('⏱ انتهى وقت المؤقت!', N['Cyan'], 15, True, QtCore.Qt.AlignCenter))
    lay.addWidget(mk_lbl('00:00:00', N['Green'], 22, True, QtCore.Qt.AlignCenter, mono=True))
    lay.addWidget(mk_btn('🔕 إيقاف الصوت', dlg.accept, N['Green'], size=11, pad_y=8), alignment=QtCore.Qt.AlignCenter)
    try: dlg.exec()
    finally: stop_alarm_sound(); ALARM_STATE['ringing'] = False

def check_alarms_tick(parent, on_updated=None):
    if ALARM_STATE['ringing']: return
    al = load_alarms()
    if not al: return
    now = dtm.datetime.now(); ti = today_idx()
    for a in al:
        if not a.get('Enabled', True): continue
        fire = snooze = False; fire_key = now.strftime('%Y-%m-%d %H:%M')
        if a.get('SnoozeUntil'):
            try:
                if now >= dtm.datetime.strptime(a['SnoozeUntil'], '%Y-%m-%d %H:%M:%S'): fire = snooze = True
            except ValueError: pass
        if not fire:
            try:
                tgt = now.replace(hour=int(a['Hour']), minute=int(a['Minute']), second=0, microsecond=0)
                diff = (now - tgt).total_seconds()
                tgt_key = tgt.strftime('%Y-%m-%d %H:%M')
                if 0 <= diff < 120 and a.get('LastFiredDate') != tgt_key:
                    if a.get('Mode', 'Daily') in ('Once', 'Daily') or (a.get('Mode') == 'Days' and ti in (a.get('Days') or [])):
                        fire = True; fire_key = tgt_key
            except Exception as e:
                dbg('alarm check err %r' % e)
        if fire:
            a['LastFiredDate'] = fire_key
            if snooze: a['SnoozeUntil'] = ''
            save_alarms(al)
            notify_user(parent, '⏰ منبه Riwaq', '%s - %s' % (fmt_12h(a['Hour'], a['Minute']), a['Label']))
            show_alarm_popup(parent, a, snooze)
            if on_updated:
                try: on_updated()
                except Exception: pass
            break

def mark_prayer_done(key, done=True):
    today = dtm.date.today().isoformat(); d = load_json(PRAYER_LOG_FILE, {}, backup=False) or {}
    row = d.get(today) or {}; row[key] = bool(done); save_json({today: row}, PRAYER_LOG_FILE, backup=False)

def get_today_prayers():
    return (load_json(PRAYER_LOG_FILE, {}, backup=False) or {}).get(dtm.date.today().isoformat()) or {}

_ADHAN_FETCH_TS = [0.0]
def check_adhan_tick(parent, on_prayed=None):
    if ALARM_STATE['ringing']: return
    s = load_json(SETTINGS_FILE, {}) or {}
    if not s.get('AdhanEnabled', True): return
    timings = ((load_json(PRAYER_CACHE_FILE, {}, backup=False) or {}).get('data') or {}).get('timings') or {}
    if not timings:
        if time.time() - _ADHAN_FETCH_TS[0] > 180:
            _ADHAN_FETCH_TS[0] = time.time()
            threading.Thread(target=lambda: fetch_prayer_times(get_city(), force=False), daemon=True).start()
        return
    now = dtm.datetime.now(); today = dtm.date.today().isoformat()
    for k in FARD_KEYS:
        t_str = (timings.get(k) or '')[:5]
        try:
            hh, mm = map(int, t_str.split(':'))
            tgt = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            diff = (now - tgt).total_seconds()
        except Exception: continue
        if 0 <= diff < 120:
            fkey = '%s_%s' % (today, k)
            if _ADHAN_FIRED['key'] == fkey: return
            _ADHAN_FIRED['key'] = fkey
            play_adhan_audio(s.get('AdhanVoice') or ADHAN_NAMES[0], s.get('AdhanCustom') or '')
            msg_h = ('🕌 حان الآن وقت صلاة %s' % PRAYER_NAMES[k]) if LANG == 'ar' else ('🕌 Time for %s' % T(PRAYER_NAMES[k]))
            notify_user(parent, '🕌 أذان الصلاة', '%s (%s)' % (msg_h, fmt_str_12h(t_str)))
            if is_fullscreen_or_game(): break
            own_p = parent if (parent is not None and parent.isVisible()) else None
            dlg = QtWidgets.QDialog(own_p); dlg.setWindowTitle('🕌 أذان الصلاة' if LANG == 'ar' else '🕌 Adhan')
            dlg.setFixedSize(430, 230); dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
            lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(16, 12, 16, 16)
            bar = QtWidgets.QFrame(); bar.setFixedHeight(4); bar.setStyleSheet(f'background-color: {N["Green"]}; border-radius: 2px;'); lay.addWidget(bar)
            lay.addWidget(mk_lbl(msg_h, N['Green'], 15, True, QtCore.Qt.AlignCenter))
            lay.addWidget(mk_lbl((fmt_str_12h(t_str) + '  -  حيّ على الصلاة') if LANG == 'ar' else fmt_str_12h(t_str), N['Cyan'], 12, True, QtCore.Qt.AlignCenter))
            rw = QtWidgets.QHBoxLayout()
            def stop_only(): stop_adhan_sound(); dlg.close()
            def stop_and_mark(): stop_adhan_sound(); mark_prayer_done(k, True); dlg.close(); on_prayed and on_prayed()
            rw.addWidget(mk_btn('✅ صليت (إيقاف)', stop_and_mark, N['Green'], size=10, pad_y=8))
            rw.addWidget(mk_btn('🔕 إيقاف الأذان', stop_only, N['Orange'], size=10, pad_y=8)); lay.addLayout(rw)
            def _on_done(_=0, d=dlg):
                stop_adhan_sound()
                try: _OPEN_NOTIFS.remove(d)
                except ValueError: pass
            dlg.finished.connect(_on_done)
            _OPEN_NOTIFS.append(dlg)
            if parent is not None: parent._adhan_dlg = dlg
            if is_fullscreen_or_game():
                dlg.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True); dlg.show()
            else:
                _bring_to_front(dlg); dlg.show()
            break

def show_welcome_if_needed(parent=None):
    if load_json(FIRST_RUN_FILE, None, backup=False): return
    try:
        dlg = AboutDialog(parent, first=True)
        dlg.finished.connect(lambda _=0: save_json(dict(first_run=dtm.datetime.now().isoformat(), version=APP_VERSION), FIRST_RUN_FILE, backup=False))
        dlg.exec()
    except Exception as e: dbg('welcome %r' % e)

class HijriCalendarTab(QtWidgets.QWidget):
    def __init__(self):
        super().__init__(); t = dtm.date.today(); self.y, self.m = t.year, t.month
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(10, 10, 10, 8); lay.setSpacing(8)
        bar = QtWidgets.QHBoxLayout()
        bar.addWidget(mk_btn('▶ الشهر السابق', lambda: self.shift(-1), N['Cyan'], size=9))
        self.lbl_title = mk_lbl('', N['Green'], 13, True, QtCore.Qt.AlignCenter); bar.addWidget(self.lbl_title, 1)
        bar.addWidget(mk_btn('النهارده', self.today, N['Green'], size=9)); bar.addWidget(mk_btn('الشهر التالي ◀', lambda: self.shift(1), N['Cyan'], size=9)); lay.addLayout(bar)
        self.grid_widget = QtWidgets.QWidget(); self.grid = QtWidgets.QGridLayout(self.grid_widget); self.grid.setSpacing(4); self.grid.setContentsMargins(0, 0, 0, 0); lay.addWidget(self.grid_widget, 1)
        lay.addWidget(mk_lbl('التاريخ الهجري من مصدر المواقيت؛ ممكن يفرق يوم عن رؤية الهلال في بلدك.', N['TextDim'], 8, align=QtCore.Qt.AlignCenter, wrap=True))
        self.render(); self.load_online()
        def shift(self, k): m = self.m + k; self.y += (m - 1) // 12; self.m = (m - 1) % 12 + 1; self.render(); self.load_online()
    def today(self): t = dtm.date.today(); self.y, self.m = t.year, t.month; self.render()
    def load_online(self):
        y, m = self.y, self.m
        def work():
            d = fetch_hijri_month(y, m)
            if d: hijri_cache_put(d); ui_post(lambda: self.render() if (_qt_valid(self) and (self.y, self.m) == (y, m)) else None)
        threading.Thread(target=work, daemon=True).start()
    def render(self):
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        first = dtm.date(self.y, self.m, 1); nxt = dtm.date(self.y + (self.m == 12), self.m % 12 + 1, 1); nd = (nxt - first).days; last = nxt - dtm.timedelta(days=1)
        h1, h2 = hijri_of(first), hijri_of(last)
        ht = '%s %d' % (month_name_h(h1[1]), h1[2]) if h1[1:] == h2[1:] else '%s – %s %d' % (month_name_h(h1[1]), month_name_h(h2[1]), h2[2])
        self.lbl_title.setText('%s %d   |   %s' % (month_name_g(self.m), self.y, ht))
        for c in range(7): self.grid.setColumnStretch(c, 1)
        for c, (di, nm) in enumerate(WEEKDAYS):
            hdr = mk_lbl(nm, N['Orange'] if di == 5 else N['Cyan'], 9, True, QtCore.Qt.AlignCenter)
            hdr.setStyleSheet(f'background-color: {N["BgInput"]}; color: {N["Orange"] if di == 5 else N["Cyan"]}; border-radius: 8px; padding: 5px;'); self.grid.addWidget(hdr, 0, c)
        today = dtm.date.today()
        for k in range(nd):
            dt = first.replace(day=k + 1); col = (dt.weekday() + 2) % 7; row = 1 + ((first.weekday() + 2) % 7 + k) // 7
            hd, hn, _hy = hijri_of(dt); is_t = dt == today; bg = N['BgToday'] if is_t else N['BgPanel']; border = f'2px solid {N["Green"]}' if is_t else f'1px solid {N["Line"]}'
            cell = QtWidgets.QFrame(); cell.setStyleSheet(f'background-color: {bg}; border: {border}; border-radius: 9px;'); cl = QtWidgets.QVBoxLayout(cell); cl.setContentsMargins(4, 4, 4, 4); cl.setSpacing(1)
            cl.addWidget(mk_lbl(str(dt.day), N['Orange'] if dt.weekday() == 4 else N['TextMain'], 11, True, QtCore.Qt.AlignCenter))
            cl.addWidget(mk_lbl(('%d %s' % (hd, month_name_h(hn))) if hd == 1 else str(hd), N['Green'] if hd == 1 else N['TextDim'], 8, align=QtCore.Qt.AlignCenter))
            self.grid.addWidget(cell, row, col)

class _QuranScroll(QtWidgets.QScrollArea):
    def __init__(self, on_prev, on_next): super().__init__(); self.on_prev = on_prev; self.on_next = on_next
    def keyPressEvent(self, e):
        if e.key() == QtCore.Qt.Key_Right: self.on_prev()
        elif e.key() == QtCore.Qt.Key_Left: self.on_next()
        else: super().keyPressEvent(e)

class IslamicSection(QtWidgets.QWidget):
    def __init__(self, main_form=None):
        super().__init__(); self.main_form = main_form; self.tasbeeh = TasbeehModel(); self._data = None; self._day_shown = None
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0)
        self.tabs = SideTabs(self, sidebar_w=166); lay.addWidget(self.tabs)
        self.tabs.addTab(self._build_prayer_tab(), T(' 🕌 الصلاة والأذان ').strip())
        self.tabs.addTab(HijriCalendarTab(), T(' 🗓 التقويم ').strip())
        self.tabs.addTab(self._build_sunnah_tab(), T(' 🌙 السنن ').strip())
        self.tabs.addTab(self._build_azkar_tab(), T(' 📿 الأذكار ').strip())
        self.tabs.addTab(self._build_after_prayer_tab(), T(' 🤲 بعد الصلاة ').strip())
        self.tabs.addTab(self._build_tasbeeh_tab(), T(' 🔢 السبحة ').strip())
        self.tabs.addTab(self._build_quran_tab(), T(' 📖 المصحف ').strip())
        self.tabs.addTab(self._build_hadith_tab(), T(' 📜 حديث اليوم ').strip())

    def _build_prayer_tab(self):
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(8, 6, 8, 8); lay.setSpacing(8)
        head_card, head_lay = mk_card(N['Cyan'])
        self.lbl_greg = mk_lbl('', N['Cyan'], 11, True, QtCore.Qt.AlignCenter); self.lbl_hijri = mk_lbl('', N['Green'], 11, True, QtCore.Qt.AlignCenter)
        self.lbl_city = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter)
        for x in (self.lbl_greg, self.lbl_hijri, self.lbl_city): head_lay.addWidget(x)
        lay.addWidget(head_card)
        box = QtWidgets.QFrame(); box.setObjectName('HighlightCard'); bl = QtWidgets.QVBoxLayout(box); bl.setContentsMargins(14, 10, 14, 10); bl.setSpacing(5)
        top_b = QtWidgets.QHBoxLayout(); top_b.addWidget(mk_lbl('🕌 مواقيت الفروض (12 ساعة)', N['Green'], 10, True))
        self.lbl_fard_cnt = mk_lbl('صليت اليوم: 0 / 5', N['Cyan'], 10, True, QtCore.Qt.AlignTrailing | QtCore.Qt.AlignVCenter); top_b.addWidget(self.lbl_fard_cnt); bl.addLayout(top_b)
        self.prayer_rows, self.prayer_btns = {}, {}
        for k in PRAYER_KEYS:
            rw = QtWidgets.QHBoxLayout(); nm = mk_lbl(PRAYER_NAMES[k], N['Cyan'], 10, True); nm.setFixedWidth(90); rw.addWidget(nm)
            val = mk_lbl('--:--', N['TextMain'], 11, True, QtCore.Qt.AlignCenter, mono=True); rw.addWidget(val, 1); self.prayer_rows[k] = val
            if k in FARD_KEYS:
                b = mk_btn('⬜ لم أصلِّ', lambda _=False, k=k: self._toggle_fard(k), N['TextDim'], size=9, pad_y=4); b.setFixedWidth(120); rw.addWidget(b); self.prayer_btns[k] = b
            else:
                sp = QtWidgets.QWidget(); sp.setFixedWidth(120); rw.addWidget(sp)
            bl.addLayout(rw)
        lay.addWidget(box)
        self.lbl_next = mk_lbl('', N['Orange'], 11, True, QtCore.Qt.AlignCenter); lay.addWidget(self.lbl_next)
        self.lbl_status = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter); lay.addWidget(self.lbl_status)
        af, al = mk_card(N['Green']); s = load_json(SETTINGS_FILE, {}) or {}
        self.chk_adhan_on = QtWidgets.QCheckBox(T('تشغيل الأذان تلقائي')); self.chk_adhan_on.setChecked(bool(s.get('AdhanEnabled', True)))
        self.chk_adhan_on.setStyleSheet(f'color: {N["Green"]};'); self.chk_adhan_on.stateChanged.connect(lambda _=0: self._save_adhan_cfg())
        self.cb_adhan_voice = mk_combo(ADHAN_NAMES); self.cb_adhan_voice.setCurrentText(s.get('AdhanVoice') if s.get('AdhanVoice') in ADHAN_NAMES else ADHAN_NAMES[0])
        self.cb_adhan_voice.activated.connect(lambda _=0: self._on_voice_change()); self._adhan_custom_path = s.get('AdhanCustom', '')
        ar1 = QtWidgets.QHBoxLayout(); ar1.addWidget(self.chk_adhan_on); ar1.addWidget(self.cb_adhan_voice, 1); al.addLayout(ar1)
        ar2 = QtWidgets.QHBoxLayout()
        ar2.addWidget(mk_btn('🔊 تجربة المؤذن', self._test_adhan, N['Green'], size=9, pad_y=5)); ar2.addWidget(mk_btn('⏹ إيقاف الصوت', stop_adhan_sound, N['Red'], size=9, pad_y=5))
        ar2.addWidget(mk_btn('📂 اختيار ملف صوتي', self._pick_adhan_file, N['Cyan'], size=9, pad_y=5)); ar2.addStretch(1); al.addLayout(ar2)
        ar3 = QtWidgets.QHBoxLayout()
        ar3.addWidget(mk_btn('🔄 تحديث المواقيت', lambda: self._refresh_prayer(True), N['Cyan'], size=9, pad_y=5)); ar3.addWidget(mk_btn('📍 المدينة', self._change_city, N['Orange'], size=9, pad_y=5)); ar3.addStretch(1); al.addLayout(ar3)
        lay.addWidget(af); lay.addStretch(1); self.refresh_fard_ui()
        QtCore.QTimer.singleShot(150, lambda: self._refresh_prayer(False))
        self._next_timer = QtCore.QTimer(self); self._next_timer.timeout.connect(self._tick_next); self._next_timer.start(1000)
        threading.Thread(target=lambda: download_adhan_voice(self.cb_adhan_voice.currentText()), daemon=True).start()
        return _scroll_wrap(w)

    def _save_adhan_cfg(self):
        s = load_json(SETTINGS_FILE, {}) or {}; s['AdhanEnabled'] = bool(self.chk_adhan_on.isChecked()); s['AdhanVoice'] = self.cb_adhan_voice.currentText(); s['AdhanCustom'] = self._adhan_custom_path
        save_json(s, SETTINGS_FILE)
        if self.main_form: self.main_form.s.update(s)
    def _on_voice_change(self):
        self._save_adhan_cfg(); v = self.cb_adhan_voice.currentText(); self.lbl_status.setText('جاري تجهيز صوت المؤذن...'); self.lbl_status.setStyleSheet(f'color: {N["Cyan"]};')
        def dl():
            p = download_adhan_voice(v); txt = '✔ صوت المؤذن جاهز' if (p or 'بدون' in v or 'محلية' in v) else '⚠ تعذر التحميل (نغمة محلية)'
            ui_post(lambda: (self.lbl_status.setText(txt), self.lbl_status.setStyleSheet(f'color: {N["Green"]};')) if _qt_valid(self.lbl_status) else None)
        threading.Thread(target=dl, daemon=True).start()
    def _test_adhan(self):
        v = self.cb_adhan_voice.currentText(); self.lbl_status.setText('جاري تشغيل الأذان...'); self.lbl_status.setStyleSheet(f'color: {N["Green"]};')
        threading.Thread(target=lambda: (download_adhan_voice(v), ui_post(lambda: play_adhan_audio(v, self._adhan_custom_path))), daemon=True).start()
    def _pick_adhan_file(self):
        opts = QtWidgets.QFileDialog.DontUseNativeDialog if any_lock_running() else QtWidgets.QFileDialog.Options()
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'اختار صوت المؤذن', '', 'Audio (*.mp3 *.wav *.wma *.m4a);;All (*.*)', options=opts)
        if p: self._adhan_custom_path = p; self.cb_adhan_voice.setCurrentText('ملف صوتي من جهازك (.mp3 / .wav)'); self._save_adhan_cfg(); self.lbl_status.setText('✔ تم اختيار الملف')
    def _toggle_fard(self, k): cur = get_today_prayers(); mark_prayer_done(k, not cur.get(k, False)); self.refresh_fard_ui()
    def refresh_fard_ui(self):
        cur = get_today_prayers(); cnt = 0
        for k, b in self.prayer_btns.items():
            ok = bool(cur.get(k))
            if ok: cnt += 1; b.setText(T('✅ صليت')); b.setStyleSheet(f'background-color: {N["BgToday"]}; color: {N["Green"]}; border: 1px solid {N["Green"]}; border-radius: 9px; padding: 4px 8px; font-weight: bold;')
            else: b.setText(T('⬜ لم أصلِّ')); b.setStyleSheet(f'background-color: {N["BgInput"]}; color: {N["TextDim"]}; border: 1px solid {N["Line"]}; border-radius: 9px; padding: 4px 8px; font-weight: bold;')
        self.lbl_fard_cnt.setText(T('صليت اليوم: %d / 5') % cnt); self.lbl_fard_cnt.setStyleSheet(f'color: {N["Green"] if cnt == 5 else N["Cyan"]};')
    def _refresh_prayer(self, force=True):
        self.lbl_status.setText('جاري تحميل المواقيت...'); self.lbl_status.setStyleSheet(f'color: {N["Orange"]};')
        threading.Thread(target=lambda: (lambda c: (lambda d: ui_post(lambda: self._apply_prayer(d, c) if _qt_valid(self) else None))(fetch_prayer_times(c, force=force)))(get_city()), daemon=True).start()
    def _apply_prayer(self, data, city):
        today = dtm.date.today(); self._day_shown = today
        self.lbl_greg.setText('%s %d %s %d' % (dict(WEEKDAYS)[today_idx()], today.day, month_name_g(today.month), today.year))
        if not data: self.lbl_status.setText('⚠ تعذّر تحميل المواقيت.'); self.lbl_status.setStyleSheet(f'color: {N["Red"]};'); return
        h = data.get('hijri') or {}
        if h.get('day'):
            try:
                if h.get('mnum'): hijri_cache_put({today.isoformat(): dict(d=int(h['day']), n=int(h['mnum']), y=int(h['year']))})
            except Exception: pass
            hd, hn, hy = hijri_of(today) if h.get('mnum') else (h.get('day'), h.get('month', ''), h.get('year', ''))
            self.lbl_hijri.setText('%s %s %s %s' % (hd, month_name_h(hn) if h.get('mnum') else hn, hy, 'AH' if LANG == 'en' else 'هـ'))
        self.lbl_city.setText('%s — %s' % (data.get('city', '?'), data.get('country', '?')))
        for k, v in (data.get('timings') or {}).items():
            if k in self.prayer_rows: self.prayer_rows[k].setText(fmt_str_12h(v))
        self._data = data; self.lbl_status.setText('✔ المواقيت محدّثة'); self.lbl_status.setStyleSheet(f'color: {N["Green"]};')
    def _change_city(self):
        dlg = QtWidgets.QDialog(self); dlg.setWindowTitle('تغيير المدينة' if LANG == 'ar' else 'City'); dlg.setFixedSize(400, 160)
        lay = QtWidgets.QVBoxLayout(dlg); lay.addWidget(mk_lbl('اكتب اسم المدينة (إنجليزي أو عربي):', None, 10)); ed = mk_ent(get_city().get('city', '')); lay.addWidget(ed)
        def search():
            name = ed.text().strip()
            if not name: return
            self.lbl_status.setText('جاري البحث...'); dlg.accept()
            def work():
                d = _http_get_json('https://geocoding-api.open-meteo.com/v1/search?name=%s&count=1&language=ar&format=json' % urllib.parse.quote(name))
                if d and d.get('results'):
                    r = d['results'][0]; _save_city(dict(city=r.get('name', name), country=r.get('country', '?'), lat=r['latitude'], lon=r['longitude'], tz=r.get('timezone', 'UTC')))
                    ui_post(lambda: self._refresh_prayer(force=True) if _qt_valid(self) else None)
                else: ui_post(lambda: self.lbl_status.setText('مقدرتش ألاقي المدينة') if _qt_valid(self) else None)
            threading.Thread(target=work, daemon=True).start()
        ed.returnPressed.connect(search); lay.addWidget(mk_btn('بحث', search, N['Green']), alignment=QtCore.Qt.AlignCenter); dlg.exec()
    def _tick_next(self):
        if getattr(self, '_day_shown', None) not in (None, dtm.date.today()): self._day_shown = None; self._refresh_prayer(False)
        data = getattr(self, '_data', None)
        if data and data.get('timings'):
            now = dtm.datetime.now(); upcoming = []
            for k, t in data['timings'].items():
                if k == 'Sunrise': continue
                try: hh, mm = map(int, t.split(':')[:2]); when = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
                except Exception: continue
                if when > now: upcoming.append((when, k))
            if upcoming:
                when, k = min(upcoming); diff = int((when - now).total_seconds()); hh, rem = divmod(diff, 3600); mm, ss = divmod(rem, 60)
                self.lbl_next.setText(('⏳ الصلاة القادمة: %s (%s) بعد %02d:%02d:%02d' if LANG == 'ar' else '⏳ Next: %s (%s) in %02d:%02d:%02d') % (T(PRAYER_NAMES[k]), fmt_12h(when.hour, when.minute), hh, mm, ss))
            else: self.lbl_next.setText('✅ انتهت صلوات اليوم — تقبّل الله')

    def _build_sunnah_tab(self):
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(8, 8, 8, 8); lay.setSpacing(8)
        top_card, top_lay = mk_card(N['Purple']); hr = QtWidgets.QHBoxLayout(); hr.addWidget(mk_lbl('🌙 الصلوات الجانبية (السنن الرواتب والنوافل)', N['Purple'], 11, True))
        self.lbl_sunnah_cnt = mk_lbl('', N['Green'], 10, True, QtCore.Qt.AlignTrailing | QtCore.Qt.AlignVCenter); hr.addWidget(self.lbl_sunnah_cnt); top_lay.addLayout(hr); lay.addWidget(top_card)
        inner = QtWidgets.QWidget(); in_lay = QtWidgets.QVBoxLayout(inner); in_lay.setContentsMargins(2, 2, 2, 2); in_lay.setSpacing(6)
        today = dtm.date.today().isoformat(); st = (load_json(SUNNAH_LOG_FILE, {}, backup=False) or {}).get(today) or {}
        def upd_cnt(): self.lbl_sunnah_cnt.setText(('اليوم: %d / %d' if LANG == 'ar' else 'Today: %d / %d') % (sum(1 for k, _, _ in SUNNAH_PRAYERS if st.get(k)), len(SUNNAH_PRAYERS)))
        for key, title, desc in SUNNAH_PRAYERS:
            card = QtWidgets.QFrame(); card.setObjectName('Card'); cl = QtWidgets.QHBoxLayout(card); cl.setContentsMargins(12, 8, 12, 8)
            col = QtWidgets.QVBoxLayout(); col.setSpacing(2); col.addWidget(mk_lbl(title, N['Cyan'], 10, True, wrap=True)); col.addWidget(mk_lbl(desc, N['TextDim'], 9, wrap=True)); cl.addLayout(col, 1)
            done = bool(st.get(key)); b = mk_btn('✅ صليت' if done else '⬜ لم أصلِّ', None, N['Green'] if done else N['TextDim'], size=9, pad_y=5); b.setFixedWidth(120)
            def mk_tog(k=key, bt=b):
                def cmd():
                    st[k] = not bool(st.get(k)); save_json({today: st}, SUNNAH_LOG_FILE, backup=False); bt.setText(T('✅ صليت') if st[k] else T('⬜ لم أصلِّ'))
                    c = N['Green'] if st[k] else N['TextDim']; bt.setStyleSheet(f'background-color: {N["BgInput"]}; color: {c}; border: 1px solid {c}; border-radius: 10px; padding: 5px 10px; font-weight: bold;'); upd_cnt()
                return cmd
            b.clicked.connect(mk_tog()); cl.addWidget(b); in_lay.addWidget(card)
        in_lay.addStretch(1); upd_cnt(); lay.addWidget(_scroll_wrap(inner), 1); return w

    def _build_azkar_tab(self):
        nb = QtWidgets.QTabWidget(); nb.addTab(self._build_azkar_list(' 🌅 أذكار الصباح ', AZKAR_SABAH, 'sabah'), ' 🌅 أذكار الصباح ')
        nb.addTab(self._build_azkar_list(' 🌙 أذكار المساء ', AZKAR_MASA, 'masa'), ' 🌙 أذكار المساء '); return nb

    def _build_azkar_list(self, title, items, prefix):
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(8, 8, 8, 8); lay.setSpacing(8)
        state = load_json(P('azkar-%s.json' % prefix), {}) or {}; top_bar = QtWidgets.QFrame(); top_bar.setObjectName('Card')
        tbl = QtWidgets.QHBoxLayout(top_bar); tbl.setContentsMargins(12, 8, 12, 8); tbl.addWidget(mk_lbl(title.strip(), N['Green'], 11, True)); cards_ctrl = []
        def reset_all():
            state.clear(); save_json(state, P('azkar-%s.json' % prefix), backup=False)
            for l, b, c in cards_ctrl: b[0] = 0; l.setText(('التكرار: 0 / %d' if LANG == 'ar' else 'Count: 0 / %d') % c); l.setStyleSheet(f'color: {N["Cyan"]};')
        tbl.addStretch(1); tbl.addWidget(mk_btn('↺ تصفير الكل', reset_all, N['Orange'], size=9, pad_y=5)); lay.addWidget(top_bar)
        inner = QtWidgets.QWidget(); in_lay = QtWidgets.QVBoxLayout(inner); in_lay.setContentsMargins(2, 2, 2, 2); in_lay.setSpacing(8)
        for idx, (text, count) in enumerate(items):
            card = QtWidgets.QFrame(); card.setStyleSheet(f'QFrame {{ background-color: {N["BgPanel"]}; border: 1px solid {N["Green"]}; border-radius: 12px; }}')
            cl = QtWidgets.QVBoxLayout(card); cl.setContentsMargins(12, 10, 12, 10); cl.setSpacing(6)
            tl = QtWidgets.QLabel(text); tl.setWordWrap(True); tl.setFont(QtGui.QFont(FONT, 10)); tl.setStyleSheet(f'color: {N["TextMain"]}; border: none;'); cl.addWidget(tl)
            row = QtWidgets.QHBoxLayout(); key = str(idx); done = state.get(key, 0)
            lbl_cnt = mk_lbl(('التكرار: %d / %d' if LANG == 'ar' else 'Count: %d / %d') % (done, count), N['Green'] if done >= count else N['Cyan'], 10, True)
            lbl_cnt.setStyleSheet(f'color: {N["Green"] if done >= count else N["Cyan"]}; border: none;'); btn_count = [done]; cards_ctrl.append((lbl_cnt, btn_count, count))
            def make_cmd(k=key, c=count, l=lbl_cnt, b=btn_count, pre=prefix, st=state):
                def cmd(): b[0] += 1; st[k] = b[0]; save_json(st, P('azkar-%s.json' % pre), backup=False); l.setText(('التكرار: %d / %d' if LANG == 'ar' else 'Count: %d / %d') % (b[0], c)); l.setStyleSheet(f'color: {N["Green"] if b[0] >= c else N["Cyan"]}; border: none;')
                return cmd 
            def reset_one(pre=prefix, k=key, l=lbl_cnt, b=btn_count, st=state, c=count):
                    b[0] = 0; st[k] = 0; save_json(st, P('azkar-%s.json' % pre), backup=False); l.setText(('التكرار: 0 / %d' if LANG == 'ar' else 'Count: 0 / %d') % c); l.setStyleSheet(f'color: {N["Cyan"]}; border: none;')
            row.addWidget(mk_btn('✔ تم', make_cmd(), N['Green'], size=10, pad_y=5)); row.addWidget(mk_btn('↺', lambda _=False, fn=reset_one: fn(), N['Orange'], size=10, pad_y=5))
            row.addStretch(1); row.addWidget(lbl_cnt); cl.addLayout(row); in_lay.addWidget(card)
        in_lay.addStretch(1); lay.addWidget(_scroll_wrap(inner), 1); return w

    def _build_after_prayer_tab(self): return self._build_azkar_list('🤲 أذكار بعد الصلاة المفروضة', AZKAR_AFTER_PRAYER, 'after_prayer')

    def _build_tasbeeh_tab(self):
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(12, 10, 12, 10); lay.setSpacing(10)
        top_card, top_lay = mk_card(); tr = QtWidgets.QHBoxLayout(); tr.addWidget(mk_lbl('اختر نوع التسبيح:', None, 10, True))
        self.tasbeeh_combo = mk_combo(['%s  (× %d)' % (t, c) for t, c in TASBEEH_TYPES]); self.tasbeeh_combo.setCurrentIndex(self.tasbeeh.idx)
        self.tasbeeh_combo.activated.connect(self._on_tasbeeh_type_change); tr.addWidget(self.tasbeeh_combo, 1); top_lay.addLayout(tr); lay.addWidget(top_card)
        mid = QtWidgets.QFrame(); mid.setStyleSheet(f'QFrame {{ background-color: {N["BgPanel"]}; border: 2px solid {N["Green"]}; border-radius: 14px; }}')
        ml = QtWidgets.QVBoxLayout(mid); ml.setContentsMargins(18, 14, 18, 14); ml.setSpacing(8)
        self.lbl_tasbeeh_text = QtWidgets.QLabel(self.tasbeeh.current()[0]); self.lbl_tasbeeh_text.setWordWrap(True); self.lbl_tasbeeh_text.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_tasbeeh_text.setFont(QtGui.QFont('Traditional Arabic', 22, QtGui.QFont.Bold)); self.lbl_tasbeeh_text.setStyleSheet(f'color: {N["Green"]}; border: none;'); ml.addWidget(self.lbl_tasbeeh_text)
        self.lbl_tasbeeh_prog = mk_lbl('', N['Cyan'], 12, True, QtCore.Qt.AlignCenter); self.lbl_tasbeeh_prog.setStyleSheet(f'color: {N["Cyan"]}; border: none;'); ml.addWidget(self.lbl_tasbeeh_prog)
        self.tas_bar = QtWidgets.QProgressBar(); self.tas_bar.setRange(0, 1000); self.tas_bar.setTextVisible(False); ml.addWidget(self.tas_bar); lay.addWidget(mid)
        self.big_btn = QtWidgets.QPushButton(T('اضغط للتسبيح')); self.big_btn.setCursor(QtCore.Qt.PointingHandCursor); self.big_btn.setMinimumHeight(140)
        self.big_btn.setFont(QtGui.QFont(FONT, 18, QtGui.QFont.Bold))
        self.big_btn.setStyleSheet(f"QPushButton {{ background-color: {N['BgInput']}; color: {N['Green']}; border: 2px solid {N['Green']}; border-radius: 18px; padding: 18px; }} QPushButton:hover {{ background-color: {N['BgPanel']}; }} QPushButton:pressed {{ background-color: {N['Green']}; color: {N['BgDark']}; }}")
        self.big_btn.clicked.connect(self._on_tasbeeh_tap); lay.addWidget(self.big_btn, 1)
        stat_card, stat_lay = mk_card(); sr = QtWidgets.QHBoxLayout()
        self.lbl_tas_total = mk_lbl('', N['Cyan'], 11, True, QtCore.Qt.AlignCenter); self.lbl_tas_rounds = mk_lbl('', N['Orange'], 11, True, QtCore.Qt.AlignCenter)
        sr.addWidget(self.lbl_tas_total, 1); sr.addWidget(self.lbl_tas_rounds, 1)
        sr.addWidget(mk_btn('↺ تصفير الحلقة', self._on_tasbeeh_reset_current, N['Orange'], size=9, pad_y=5)); sr.addWidget(mk_btn('🗑 تصفير الكل', self._on_tasbeeh_reset_all, N['Red'], size=9, pad_y=5))
        stat_lay.addLayout(sr); lay.addWidget(stat_card); self._refresh_tasbeeh_ui(); return w
    def _on_tasbeeh_type_change(self, idx=None): self.tasbeeh.select_type(self.tasbeeh_combo.currentIndex()); self._refresh_tasbeeh_ui()
    def _on_tasbeeh_tap(self):
        if self.tasbeeh.tap(): show_msg('✔ أكملت التسبيح!\n%s' % self.tasbeeh.current()[0])
        self._refresh_tasbeeh_ui()
    def _on_tasbeeh_reset_current(self): self.tasbeeh.reset_current(); self._refresh_tasbeeh_ui()
    def _on_tasbeeh_reset_all(self):
        if ask_yes_no('تصفير كل عدادات السبحة؟'): self.tasbeeh.reset_all(); self._refresh_tasbeeh_ui()
    def _refresh_tasbeeh_ui(self):
        text, target = self.tasbeeh.current(); self.tasbeeh_combo.setCurrentIndex(self.tasbeeh.idx)
        self.lbl_tasbeeh_text.setText(text); self.lbl_tasbeeh_prog.setText('%d / %d' % (self.tasbeeh.count, target))
        self.big_btn.setText('%s\n%d / %d' % (T('اضغط للتسبيح'), self.tasbeeh.count, target))
        self.lbl_tas_total.setText(('الإجمالي: %d تسبيحة' if LANG == 'ar' else 'Total: %d') % self.tasbeeh.total)
        self.lbl_tas_rounds.setText(('الحلقات المكتملة: %d' if LANG == 'ar' else 'Rounds: %d') % self.tasbeeh.rounds); self.tas_bar.setValue(int(self.tasbeeh.progress() * 1000))

    def _build_quran_tab(self):
        qs = load_json(QURAN_STATE_FILE, {}, backup=False) or {}
        self.q_page = max(1, min(604, int(qs.get('page', 1)))); self.q_bookmark = max(1, min(604, int(qs.get('bookmark', 1)))); self.q_zoom_w = max(360, min(980, int(qs.get('zoom_w', 520))))
        self._q_req_id = 0; self._q_cur_path = None; self._q_dl_stop = threading.Event(); self._q_dl_running = False
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(8, 6, 8, 8); lay.setSpacing(6)
        bar1 = QtWidgets.QHBoxLayout(); bar1.addWidget(mk_btn('▶ السابقة', lambda: self._q_load(self.q_page - 1), N['Cyan'], size=9, pad_y=5))
        self.sp_q_page = mk_spin(self.q_page, 1, 604, 1, 68); bar1.addWidget(self.sp_q_page)
        bar1.addWidget(mk_btn('انتقال', lambda: self._q_load(self.sp_q_page.value()), N['Green'], size=9, pad_y=5)); bar1.addWidget(mk_btn('التالية ◀', lambda: self._q_load(self.q_page + 1), N['Cyan'], size=9, pad_y=5)); bar1.addStretch(1); lay.addLayout(bar1)
        bar1b = QtWidgets.QHBoxLayout(); bar1b.addWidget(mk_lbl('السورة:', N['TextDim'], 9))
        self.cb_q_surah = mk_combo(['%d. %s' % (i, nm) for i, nm in enumerate(QURAN_SURAHS, 1)], min_w=135); self.cb_q_surah.activated.connect(lambda idx: self._q_jump_surah(idx + 1)); bar1b.addWidget(self.cb_q_surah, 1)
        self.cb_q_juz = mk_combo([('الجزء %d' if LANG == 'ar' else 'Juz %d') % i for i in range(1, 31)], min_w=95); self.cb_q_juz.setCurrentIndex(juz_of_page(self.q_page) - 1)
        self.cb_q_juz.activated.connect(lambda idx: self._q_load(JUZ_START_PAGES[idx])); bar1b.addWidget(self.cb_q_juz); lay.addLayout(bar1b)
        bar2 = QtWidgets.QHBoxLayout(); bar2.addWidget(mk_btn('🔍+', lambda: self._q_zoom(120), N['Green'], size=9, pad_y=4)); bar2.addWidget(mk_btn('🔍-', lambda: self._q_zoom(-120), N['Green'], size=9, pad_y=4))
        bar2.addWidget(mk_btn('↺', lambda: self._q_load(self.q_page), N['Cyan'], size=9, pad_y=4))
        self.lbl_q_info = mk_lbl('', N['Cyan'], 9, True, QtCore.Qt.AlignCenter); bar2.addWidget(self.lbl_q_info, 1)
        bar2.addWidget(mk_btn('🔖 حفظ العلامة', self._q_save_bm, N['Orange'], size=9, pad_y=4))
        self.btn_q_bm = mk_btn(('📖 العلامة (%d)' if LANG == 'ar' else '📖 Bookmark (%d)') % self.q_bookmark, lambda: self._q_load(self.q_bookmark), N['Cyan'], size=9, pad_y=4); bar2.addWidget(self.btn_q_bm); lay.addLayout(bar2)
        bar3 = QtWidgets.QHBoxLayout(); _all_ok = all(os.path.exists(os.path.join(QURAN_IMG_DIR, 'page_%03d.png' % pg)) for pg in range(1, 605))
        self.btn_q_dl_all = mk_btn('✅ المصحف محمّل (604 صفحة)' if _all_ok else '📥 تحميل المصحف كامل (604 صفحة)', self._q_download_all, N['Green'], size=9, pad_y=4)
        self.q_dl_bar = QtWidgets.QProgressBar(); self.q_dl_bar.setRange(0, 604); self.q_dl_bar.setValue(0); self.q_dl_bar.setTextVisible(False); self.q_dl_bar.hide()
        bar3.addWidget(self.btn_q_dl_all); bar3.addWidget(self.q_dl_bar, 1); lay.addLayout(bar3)
        self.q_scroll = _QuranScroll(lambda: self._q_load(self.q_page - 1), lambda: self._q_load(self.q_page + 1))
        self.q_scroll.setWidgetResizable(True); self.q_scroll.setAlignment(QtCore.Qt.AlignCenter); self.q_scroll.setStyleSheet(f'background-color: #f7f1e3; border: 2px solid {N["Green"]}; border-radius: 12px;')
        self.q_img_lbl = QtWidgets.QLabel(); self.q_img_lbl.setAlignment(QtCore.Qt.AlignCenter); self.q_img_lbl.setStyleSheet('background-color: #f7f1e3; color: #2b3a2e; padding: 10px;')
        self.q_scroll.setWidget(self.q_img_lbl); lay.addWidget(self.q_scroll, 1); QtCore.QTimer.singleShot(250, lambda: self._q_load(self.q_page)); return w
    def _q_save_state(self): save_json(dict(page=self.q_page, bookmark=self.q_bookmark, zoom_w=self.q_zoom_w), QURAN_STATE_FILE, backup=False)
    def _q_download_all(self):
        if self._q_dl_running: self._q_dl_stop.set(); self.btn_q_dl_all.setEnabled(False); self.lbl_q_info.setText('جاري إيقاف التحميل...'); return
        self._q_dl_stop.clear(); self._q_dl_running = True; self.btn_q_dl_all.setText(T('⏹ إيقاف التحميل')); self.q_dl_bar.setValue(0); self.q_dl_bar.show()
        def work():
            done_cnt, ok_cnt, lk = [0], [0], threading.Lock()
            def dl_one(pg):
                if self._q_dl_stop.is_set(): return False
                res = fetch_mushaf_page_png(pg)
                with lk:
                    done_cnt[0] += 1; ok_cnt[0] += int(bool(res)); d, o = done_cnt[0], ok_cnt[0]
                if d % 3 == 0 or d == 604: ui_post(lambda d=d, o=o: self._q_dl_progress(d, o) if _qt_valid(self) else None)
                return bool(res)
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
                for f in [ex.submit(dl_one, pg) for pg in range(1, 605)]:
                    if self._q_dl_stop.is_set(): break
                    try: f.result()
                    except Exception: pass
            ui_post(lambda: self._q_dl_finished(done_cnt[0], ok_cnt[0], self._q_dl_stop.is_set()) if _qt_valid(self) else None)
        threading.Thread(target=work, daemon=True).start()
    def _q_dl_progress(self, d, o):
        self.q_dl_bar.setValue(d); self.lbl_q_info.setText(('⏳ جاري تحميل المصحف: %d / 604 (%d%%)' if LANG == 'ar' else '⏳ Downloading: %d / 604 (%d%%)') % (d, int(d * 100 / 604))); self.lbl_q_info.setStyleSheet(f'color: {N["Orange"]};')
    def _q_dl_finished(self, d, o, stopped):
        self._q_dl_running = False; self.btn_q_dl_all.setEnabled(True)
        if stopped: self.q_dl_bar.hide(); self.btn_q_dl_all.setText(T('📥 تحميل المصحف كامل (604 صفحة)')); self.lbl_q_info.setText('تم إيقاف التحميل عند %d / 604' % d)
        elif o >= 604: self.q_dl_bar.setValue(604); self.btn_q_dl_all.setText(T('✅ المصحف محمّل (604 صفحة)')); self.lbl_q_info.setText('✅ تم تحميل المصحف بالكامل — يعمل الآن بدون نت!'); self.lbl_q_info.setStyleSheet(f'color: {N["Green"]};')
        else: self.btn_q_dl_all.setText(T('📥 تحميل المصحف كامل (604 صفحة)')); self.lbl_q_info.setText('⚠ تم تحميل %d من 604 صفحة — أعد المحاولة للباقي' % o)
    def _q_zoom(self, delta):
        self.q_zoom_w = max(360, min(980, self.q_zoom_w + delta)); self._q_save_state()
        if self._q_cur_path: self._q_draw_image(self._q_cur_path)
    def _q_save_bm(self): self.q_bookmark = self.q_page; self._q_save_state(); self.btn_q_bm.setText('📖 العلامة (%d)' % self.q_bookmark); self.lbl_q_info.setText('✔ تم حفظ العلامة عند صفحة %d' % self.q_bookmark)
    def _q_jump_surah(self, surah_num):
        self.lbl_q_info.setText('جاري الانتقال إلى %s...' % QURAN_SURAHS[surah_num - 1])
        threading.Thread(target=lambda: (lambda pg: ui_post(lambda: (self._q_load(pg) if pg else self.lbl_q_info.setText('⚠ تعذّر فتح السورة')) if _qt_valid(self) else None))(fetch_surah_start_page(surah_num)), daemon=True).start()
    def _q_load(self, page):
        page = max(1, min(604, int(page))); self.q_page = page; self.sp_q_page.setValue(page); self.cb_q_juz.setCurrentIndex(juz_of_page(page) - 1); self._q_save_state()
        self._q_req_id += 1; req_id = self._q_req_id; self._q_cur_path = None
        self.lbl_q_info.setText('جاري تحميل صفحة %d / 604...' % page); self.lbl_q_info.setStyleSheet(f'color: {N["Orange"]};')
        self.q_img_lbl.setPixmap(QtGui.QPixmap()); self.q_img_lbl.setText('جاري تحميل صفحة المصحف رقم %d...' % page)
        def work():
            path = fetch_mushaf_page_png(page)
            if page < 604: threading.Thread(target=lambda: fetch_mushaf_page_png(page + 1), daemon=True).start()
            ui_post(lambda: self._q_render(page, path, req_id) if _qt_valid(self) else None)
        threading.Thread(target=work, daemon=True).start()
    def _q_draw_image(self, path):
        pm = QtGui.QPixmap(path)
        if pm.isNull(): self.q_img_lbl.setText('تعذّر عرض صورة الصفحة'); return
        self.q_img_lbl.setText(''); self.q_img_lbl.setPixmap(pm.scaledToWidth(self.q_zoom_w, QtCore.Qt.SmoothTransformation)); self.q_scroll.verticalScrollBar().setValue(0)
    def _q_render(self, page, path, req_id):
        if req_id != self._q_req_id: return
        if not path or not os.path.exists(path): self.lbl_q_info.setText('⚠ تعذّر تحميل صفحة %d' % page); self.q_img_lbl.setText('⚠ تعذّر تحميل الصفحة. تأكد من النت واضغط ↺.'); return
        self._q_cur_path = path; self._q_draw_image(path); self.lbl_q_info.setText('صفحة %d / 604  •  الجزء %d' % (page, juz_of_page(page))); self.lbl_q_info.setStyleSheet(f'color: {N["Cyan"]};')
    def _build_hadith_tab(self):
        w = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(w); lay.setContentsMargins(14, 14, 14, 14)
        box = QtWidgets.QFrame(); box.setStyleSheet(f'QFrame {{ background-color: {N["BgPanel"]}; border: 2px solid {N["Green"]}; border-radius: 14px; }}')
        bl = QtWidgets.QVBoxLayout(box); bl.setContentsMargins(18, 16, 18, 16); bl.setSpacing(12); bl.addWidget(mk_lbl('📖 حديث جديد', N['Green'], 13, True, QtCore.Qt.AlignCenter))
        self.hadith_text = QtWidgets.QLabel(''); self.hadith_text.setWordWrap(True); self.hadith_text.setAlignment(QtCore.Qt.AlignCenter)
        self.hadith_text.setFont(QtGui.QFont('Traditional Arabic', 16)); self.hadith_text.setStyleSheet(f'color: {N["TextMain"]}; border: none; padding: 10px;'); bl.addWidget(self.hadith_text, 1)
        row = QtWidgets.QHBoxLayout(); row.addWidget(mk_btn('📖 حديث جديد', self._new_hadith, N['Green'], size=11, pad_y=8)); row.addWidget(mk_btn('📋 نسخ', self._copy_hadith, N['Cyan'], size=11, pad_y=8)); bl.addLayout(row)
        lay.addWidget(box, 1); self._current_hadith = ''; self._new_hadith(); return w
    def _new_hadith(self):
        self.hadith_text.setText('جاري التحميل...')
        threading.Thread(target=lambda: (lambda h: ui_post(lambda: (self.hadith_text.setText(h), setattr(self, '_current_hadith', h)) if _qt_valid(self) else None))(get_next_hadith()), daemon=True).start()
    def _copy_hadith(self):
        if self._current_hadith: QtWidgets.QApplication.clipboard().setText(self._current_hadith); show_msg('تم النسخ ✔')

class IslamicDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent); self.setWindowTitle('🕌 ' + T('القسم الديني')); self.resize(820, 620)
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(10, 10, 10, 10); lay.addWidget(IslamicSection(), 1)
        lay.addWidget(mk_btn('إغلاق', self.accept, N['Green'], size=10, pad_y=6), alignment=QtCore.Qt.AlignCenter)
    def showEvent(self, e): super().showEvent(e); set_win_dark_bar(self, THEME == 'dark')

class EmergencySetupDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent); self.setWindowTitle(T('🚨 وضع الامتحانات الطارئ (24 ساعة)')); self.setModal(True); self.resize(600, 760)
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight); self.activated_cfg = None; self.saved_emg = emg_get()
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(16, 14, 16, 14); lay.setSpacing(10)
        lay.addWidget(mk_lbl('🚨 تفعيل وضع الامتحانات الطارئ (قفل 24 ساعة)', N['Red'], 13, True, QtCore.Qt.AlignCenter))
        lay.addWidget(mk_lbl('المتصفح مقفول تماماً خارج جلسة المذاكرة، والأقصى للفتح اليومي 6 ساعات فقط.\nلإلغاء الوضع قبل انتهاء الأيام: انتظار ساعة كاملة + 5 أكواد متتالية.', N['TextDim'], 9, align=QtCore.Qt.AlignCenter, wrap=True))

        self.mode_tabs = QtWidgets.QTabWidget()
        t_cal = QtWidgets.QWidget(); cl = QtWidgets.QVBoxLayout(t_cal); cl.setContentsMargins(12, 12, 12, 12); cl.setSpacing(8)
        today_q = QtCore.QDate.currentDate()
        self.de_start = QtWidgets.QDateEdit(today_q); self.de_start.setCalendarPopup(True); self.de_start.setMinimumDate(today_q)
        self.de_end = QtWidgets.QDateEdit(today_q.addDays(15)); self.de_end.setCalendarPopup(True); self.de_end.setMinimumDate(today_q); self.de_end.setMaximumDate(today_q.addDays(90))
        cl.addWidget(mk_lbl('من يوم (البداية):', N['Cyan'], 10, True)); cl.addWidget(self.de_start)
        cl.addWidget(mk_lbl('إلى يوم (النهاية):', N['Cyan'], 10, True)); cl.addWidget(self.de_end)
        self.mode_tabs.addTab(t_cal, '📅 تقويم (من يوم ← إلى يوم)' if LANG == 'ar' else '📅 Calendar Range')

        t_days = QtWidgets.QWidget(); dl = QtWidgets.QVBoxLayout(t_days); dl.setContentsMargins(12, 12, 12, 12); dl.setSpacing(10)
        rw = QtWidgets.QHBoxLayout(); rw.addWidget(mk_lbl('عدد الأيام (مثال 16):', N['Cyan'], 10, True))
        self.sp_days = mk_spin(16, 1, 90, 1, 80); rw.addWidget(self.sp_days); dl.addLayout(rw)
        br = QtWidgets.QHBoxLayout()
        self.rb_today = QtWidgets.QRadioButton('يبدأ من اليوم' if LANG == 'ar' else 'Start Today'); self.rb_today.setChecked(True)
        self.rb_tom = QtWidgets.QRadioButton('يبدأ من غد' if LANG == 'ar' else 'Start Tomorrow')
        br.addWidget(self.rb_today); br.addWidget(self.rb_tom); dl.addLayout(br)
        self.mode_tabs.addTab(t_days, '⏱ عدد أيام (اليوم / غد)' if LANG == 'ar' else '⏱ N Days (Today / Tomorrow)')
        lay.addWidget(self.mode_tabs)

        hr = QtWidgets.QHBoxLayout(); hr.addWidget(mk_lbl('الساعات المفتوحة المسموحة يومياً (أقصى 6 ساعات):', N['Orange'], 10, True, wrap=True))
        saved_hours=max(1,min(6,int(round(float(self.saved_emg.get('DailyOpenLimitSec',21600))/3600))))
        self.sp_open_h = mk_spin(saved_hours, 1, 6, 1, 70); hr.addWidget(self.sp_open_h); lay.addLayout(hr)
        self.paths={k:list(self.saved_emg.get(k) or []) for k in ('GameFolders','GameExePaths','BrowserExePaths','MediaExePaths','MediaFolders')}
        self.path_labels={}; self.cap_spins={}
        pg=QtWidgets.QGroupBox('الأوقات والمسارات (تتثبت بعد التفعيل)'); grid=QtWidgets.QGridLayout(pg)
        caps=self.saved_emg.get('CategoryCaps') or {}
        legacy={'Media':'MediaLimitSec','Browser':'BrowserLimitSec','Game':'GameLimitSec'}
        defaults={'Media':150,'Browser':90,'Game':120}
        titles={'Media':'فيديو وصوت (دقيقة)','Browser':'المتصفح (دقيقة)','Game':'الألعاب (دقيقة)'}
        for row,cat in enumerate(('Media','Browser','Game')):
            raw=caps.get(cat) if cat in caps else self.saved_emg.get(legacy[cat])
            mins=max(0,min(360,int(round(float(raw)/60)))) if raw is not None else defaults[cat]
            grid.addWidget(mk_lbl(titles[cat],N['Cyan'],9,True),row,0)
            sp=mk_spin(mins,0,360,5,75); self.cap_spins[cat]=sp; grid.addWidget(sp,row,1)
            sp.valueChanged.connect(self._caps_changed)
        self.cap_total=mk_lbl('',N['Orange'],9,True); grid.addWidget(self.cap_total,3,0,1,2)
        choices=(('GameFolders','مجلدات الألعاب',True),('GameExePaths','ملفات الألعاب EXE',False),('BrowserExePaths','ملفات المتصفح EXE',False),('MediaExePaths','مشغلات الفيديو والصوت EXE',False),('MediaFolders','مجلدات الفيديو والصوت',True))
        for idx,(key,title,isdir) in enumerate(choices):
            row=4+idx; grid.addWidget(mk_btn('+ '+title,lambda checked=False,k=key,d=isdir:self._pick_paths(k,d),N['BgDark'],N['Cyan'],8,pad_y=4),row,0)
            lab=mk_lbl(' | '.join(self.paths[key]) if self.paths[key] else 'لم يتم تحديد مسار',N['TextDim'],8,wrap=True)
            self.path_labels[key]=lab; grid.addWidget(lab,row,1)
        lay.addWidget(pg)


        self.lbl_preview = mk_lbl('', N['Green'], 10, True, QtCore.Qt.AlignCenter, wrap=True); lay.addWidget(self.lbl_preview)
        for sig in (self.de_start.dateChanged, self.de_end.dateChanged, self.sp_days.valueChanged, self.sp_open_h.valueChanged, self.mode_tabs.currentChanged):
            sig.connect(lambda *a: self._upd_preview())
        self.rb_today.toggled.connect(lambda *a: self._upd_preview()); self._upd_preview()

        self.cb_split = QtWidgets.QComboBox()
        for text, val in (('3 ساعات صباحاً / 3 مساءً', (3, 3)), ('4 صباحاً / 2 مساءً', (4, 2)), ('2 صباحاً / 4 مساءً', (2, 4))):
            self.cb_split.addItem(text, list(val))
        self.layout().addWidget(mk_lbl('تقسيم الـ 6 ساعات:', N['Cyan'], 10, True)); self.layout().addWidget(self.cb_split)
        self.layout().addWidget(mk_btn('👁 معاينة نافذة قفل الوضع الطارئ', lambda: preview_emergency_window(self), N['Purple'], size=9, pad_y=6))
        self.sp_open_h.setValue(6); self.sp_open_h.setEnabled(False)

        btns = QtWidgets.QHBoxLayout()
        btns.addWidget(mk_btn('🚨 تفعيل الوضع الطارئ', self._confirm, N['BgDark'], N['Red'], 11, pad_y=8))
        btns.addWidget(mk_btn('إلغاء', self.reject, N['TextDim'], size=10, pad_y=8))
        lay.addLayout(btns)
        make_dialog_scroll(self, 520, 600)

    def _caps_changed(self,*_):
        limit=self.sp_open_h.value()*60; overflow=max(0,sum(x.value() for x in self.cap_spins.values())-limit)
        for cat in ('Game','Browser','Media'):
            if overflow<=0: break
            sp=self.cap_spins[cat]; take=min(overflow,sp.value()); sp.blockSignals(True); sp.setValue(sp.value()-take); sp.blockSignals(False); overflow-=take
        self.cap_total.setText('المجموع: %d من %d دقيقة — حد اليوم %d ساعات' % (sum(x.value() for x in self.cap_spins.values()),limit,self.sp_open_h.value()))
    def _pick_paths(self,key,isdir):
        value=QtWidgets.QFileDialog.getExistingDirectory(self,'اختار المجلد') if isdir else QtWidgets.QFileDialog.getOpenFileName(self,'اختار ملف EXE','', 'برامج (*.exe)')[0]
        if value and value not in self.paths[key]:
            self.paths[key].append(value); self.path_labels[key].setText(' | '.join(self.paths[key]))
    def showEvent(self, e): super().showEvent(e); set_win_dark_bar(self, THEME == 'dark')

    def _range(self):
        today = dtm.date.today()
        if self.mode_tabs.currentIndex() == 0:
            sd = self.de_start.date().toPython(); ed = self.de_end.date().toPython()
            if ed < sd: ed = sd
            return sd, ed
        n = self.sp_days.value(); sd = today if self.rb_today.isChecked() else (today + dtm.timedelta(days=1))
        return sd, sd + dtm.timedelta(days=n - 1)
    def _upd_preview(self):
        sd, ed = self._range(); days = (ed - sd).days + 1; hrs = min(6, max(1, self.sp_open_h.value()))
        self.lbl_preview.setText('📅 من %s إلى %s (%d يوم)\n🔓 الرصيد المفتوح يومياً: %d ساعة (حد أقصى 06:00:00)' % (sd.isoformat(), ed.isoformat(), days, hrs)); self._caps_changed()
    def _confirm(self):
        sd, ed = self._range(); hrs = min(6, max(1, self.sp_open_h.value())); days = (ed - sd).days + 1
        if not ask_yes_no('سيتم تفعيل وضع الامتحانات الطارئ لمدة %d يوم (%s إلى %s).\nالفتح اليومي بحد أقصى %d ساعة، ولن يُلغى إلا بعد انتظار ساعة و5 أكواد.\nمتأكد؟' % (days, sd.isoformat(), ed.isoformat(), hrs)):
            return
        self.activated_cfg = emg_set(Active=True, StartDate=sd.isoformat(), EndDate=ed.isoformat(), DailyOpenLimitSec=hrs * 3600, PeriodSec=[h * 3600 for h in self.cb_split.currentData()], PeriodUsed=[0.0, 0.0], SkipDay='',
                                     CategoryCaps={k:v.value()*60 for k,v in self.cap_spins.items()}, CategoryUsedSec={'Media':0.0,'Browser':0.0,'Game':0.0},
                                     GameFolders=self.paths['GameFolders'], GameExePaths=self.paths['GameExePaths'], BrowserExePaths=self.paths['BrowserExePaths'],
                                     MediaExePaths=self.paths['MediaExePaths'], MediaFolders=self.paths['MediaFolders'],
                                     CurrentDate=dtm.date.today().isoformat(), OpenUsedSec=0.0, Paused=False, Prayer=False, PrayerElapsed=0.0,
                                     CancelStage=0, CancelElapsed=0.0, CancelTarget=float(WAIT_EMG_CANCEL), CancelMistakes=0, LastSummaryDate='')
        self.accept()

def preview_emergency_window(parent):
    """شكل نافذة القفل بس: مفيش قفل ولا أي تغيير في الجهاز."""
    d = QtWidgets.QDialog(parent); d.setWindowTitle('معاينة - مفيش قفل'); d.setLayoutDirection(QtCore.Qt.RightToLeft); d.setFixedWidth(345)
    for name in ('pause_lock_click', 'resume_lock_click', 'skip_hour_click', 'start_study_click', 'prayer_click', 'cancel_click'):
        setattr(d, name, lambda: None)
    EmergencyLockWindow._build(d)
    today = dtm.date.today().isoformat()
    d.D = dict(StartDate=today, EndDate=today, CurrentDate=today, DailyOpenLimitSec=21600, PeriodSec=[10800, 10800], CategoryCaps={'Media': 7200, 'Browser': 7200, 'Game': 7200})
    EmergencyLockWindow.update_ui(d)
    for b in d.findChildren(QtWidgets.QAbstractButton): b.setEnabled(False)
    d.layout().addWidget(mk_btn('إغلاق المعاينة', d.accept, N['Cyan']))
    make_dialog_scroll(d, 345, 520)
    d.exec()

class EmergencyStudyDialog(QtWidgets.QDialog):
    def __init__(self, parent, main_s):
        super().__init__(parent); self.setWindowTitle('📚 ابدأ مذاكرة في الوضع الطارئ'); self.setModal(True); self.resize(470, 380)
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        self.main_s = main_s; self.study_state = None
        self.subjects = [dict(Name=str(x['Name']), Url=str(x.get('Url','')), ReviewUrl=str(x.get('ReviewUrl','')), ReviewTitle=str(x.get('ReviewTitle','')), Min=_min_of(x.get('Min') or DEFAULTS['StudyMin'])) for x in (main_s.get('Subjects') or []) if isinstance(x, dict) and x.get('Name') and (x.get('Url') or x.get('ReviewUrl'))]
        names = [x['Name'] for x in self.subjects]
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(14, 14, 14, 14); lay.setSpacing(10)
        self.tabs = QtWidgets.QTabWidget()

        t0 = QtWidgets.QWidget(); l0 = QtWidgets.QVBoxLayout(t0); l0.setContentsMargins(12, 12, 12, 12); l0.setSpacing(8)
        row = next((x for x in load_schedule() if x['DayIndex'] == today_idx()), {})
        planned = [row.get(k) for k in ('Sub1', 'Sub2', 'Sub3')]
        self.today_rows = [(x['Name'], x['Min']) for nm in planned for x in self.subjects if x['Name'] == nm]
        if self.today_rows:
            l0.addWidget(mk_lbl('مواد النهارده، وكل مادة بوقتها المسجل:', N['Cyan'], 10, True, wrap=True))
            for k, (nm, mins) in enumerate(self.today_rows):
                l0.addWidget(mk_lbl('%d) %s — %d %s' % (k + 1, nm, mins, T('د')), N['TextMain'], 12, True))
            if len(self.today_rows) > 1:
                l0.addWidget(mk_lbl('بريك قصير بعد المادة الأولى، وبريك طويل بعد التانية.', N['TextDim'], 9, wrap=True))
        else:
            l0.addWidget(mk_lbl('جدول النهارده فاضي. سجّل المواد من الإعدادات ← الجدول، أو اختار من التبويبات التانية.', N['Orange'], 10, True, wrap=True))
        l0.addStretch(1); self.tabs.addTab(t0, '📅 جدول النهارده')

        t1 = QtWidgets.QWidget(); l1 = QtWidgets.QVBoxLayout(t1); l1.setContentsMargins(12, 12, 12, 12); l1.setSpacing(10)
        l1.addWidget(mk_lbl('اختار المادة ومدة مذاكرتها بالساعات (وقت الحل يُحسب من وقت المادة):', N['Cyan'], 10, True, wrap=True))
        self.cb_one = mk_combo(names, min_w=160); l1.addWidget(self.cb_one)
        r_hm = QtWidgets.QHBoxLayout(); self.sp_h = mk_spin(2, 0, 8, 1, 70); self.sp_m = mk_spin(0, 0, 59, 5, 70)
        r_hm.addWidget(mk_lbl('ساعات:', None, 10)); r_hm.addWidget(self.sp_h); r_hm.addWidget(mk_lbl('دقائق:', None, 10)); r_hm.addWidget(self.sp_m); r_hm.addStretch(1); l1.addLayout(r_hm)
        self.tabs.addTab(t1, '📚 مادة بالساعات')

        t2 = QtWidgets.QWidget(); l2 = QtWidgets.QVBoxLayout(t2); l2.setContentsMargins(12, 12, 12, 12); l2.setSpacing(8)
        self.cb1, self.sp1 = mk_combo(names), mk_spin(main_s.get('Min1') or 50, 1, 300, 5, 65)
        self.cb2, self.sp2 = mk_combo(names), mk_spin(main_s.get('Min2') or 50, 1, 300, 5, 65)
        self.cb3, self.sp3 = mk_combo([NONE_LABEL] + names), mk_spin(main_s.get('Min3') or 50, 1, 300, 5, 65)
        for lbl_t, cb, sp in (('الفترة 1:', self.cb1, self.sp1), ('الفترة 2:', self.cb2, self.sp2), ('الفترة 3:', self.cb3, self.sp3)):
            r = QtWidgets.QHBoxLayout(); r.addWidget(mk_lbl(lbl_t, N['Green'], 10, True)); r.addWidget(cb, 1); r.addWidget(sp); l2.addLayout(r)
        self.tabs.addTab(t2, '🔄 فترات + بريك')

        if not self.today_rows: self.tabs.setCurrentIndex(1)
        lay.addWidget(self.tabs, 1)
        br = QtWidgets.QHBoxLayout(); br.addWidget(mk_btn('▶ ابدأ المذاكرة الآن', self._start, N['BgDark'], N['Green'], 11, pad_y=8)); br.addWidget(mk_btn('إلغاء', self.reject, N['TextDim'], size=10, pad_y=8)); lay.addLayout(br)
    def showEvent(self, e): super().showEvent(e); set_win_dark_bar(self, THEME == 'dark')
    def _build_res(self, name, mins, pid, vids):
        s = self.main_s; subject = next((x for x in self.subjects if x['Name'] == name), {})
        review_url = subject.get('ReviewUrl', ''); review_title = subject.get('ReviewTitle', '')
        plist = [dict(Name=name, Url=subject.get('Url',''), Id=pid, Videos=[dict(Id=v['Id'], Title=str(v['Title'])[:70]) for v in vids])] if pid else []
        domains = []; sdom = get_domain(s.get('StudyUrl', ''))
        if sdom: domains.append(sdom); domains += DEFAULT_PLATFORM_HOSTS + LOGIN_HOSTS
        ai = s.get('AiChoice', 'ChatGPT')
        if ai == CUSTOM_AI_LABEL:
            ai_final = normalize_url(s.get('AiCustomUrl', '')); ad = get_domain(ai_final)
            if ad: domains.append(ad)
        else: pr = AI_PRESETS.get(ai, AI_PRESETS['ChatGPT']); ai_final = pr['Url']; domains += pr['Domains']
        for x in split_list(s.get('ExtraSites', '')):
            e = get_allow_entry(x)
            if e: domains.append(e)
        domains += COMMON_DOMAINS
        if plist or review_url:
            domains += ['127.0.0.1', 'youtube.com/watch', 'youtube.com/playlist', 'youtube.com/embed', 'googlevideo.com', 'ytimg.com'] + LOGIN_HOSTS
            if pid: domains += ['youtube.com/watch?list=%s' % pid, 'youtube.com/playlist?list=%s' % pid, 'youtube.com/watch@list=%s' % pid, 'youtube.com/playlist@list=%s' % pid]
        return dict(Browser=s.get('Browser') or 'Google Chrome', StudyUrl=normalize_url(s.get('StudyUrl', '')), AiUrl=ai_final,
                    Domains=list(dict.fromkeys(d for d in domains if d)), Apps=[a for a in (s.get('Apps') or []) if a and os.path.exists(a)],
                    StudyMin=mins, BreakMin=int(s.get('BreakMin') or 5), LongBreakMin=int(s.get('LongBreakMin') or 15), LongBreakEvery=int(s.get('LongBreakEvery') or 2),
                    Cycles=1, DailyGoal=int(s.get('DailyGoal') or 6), BreakDataMB=0, SubjectName=name or 'مذاكرة حرة', Playlists=plist, ReviewUrl=review_url, ReviewTitle=review_title,
                    Phase='study', Cycle=1, PhaseElapsed=0.0, CancelStage=0, CancelElapsed=0.0, BreakBytes=0, IsLongBreak=False,
                    PrevToast=(1 if reg_get(TOAST_KEY, 'ToastEnabled') in (None, 0) else reg_get(TOAST_KEY, 'ToastEnabled')), Code1='', Code2='', Safe=SAFE, InEmergency=True)
    def _start(self):
        names = [x['Name'] for x in self.subjects]
        if self.tabs.currentIndex() == 0:
            rows = list(self.today_rows)
            if not rows: show_msg('جدول النهارده فاضي.', 'warning'); return
        elif self.tabs.currentIndex() == 1:
            nm = self.cb_one.currentText().strip(); mins = self.sp_h.value() * 60 + self.sp_m.value()
            if mins <= 0: show_msg('حدد مدة المذاكرة.', 'warning'); return
            if nm not in names and not get_domain(self.main_s.get('StudyUrl', '')): show_msg('اختار مادة أو اكتب رابط المنصة في الإعدادات.', 'warning'); return
            rows = [(nm, mins)]
        else:
            rows = [(self.cb1.currentText().strip(), self.sp1.value()), (self.cb2.currentText().strip(), self.sp2.value())]
            n3 = self.cb3.currentText().strip()
            if n3 and n3 != NONE_LABEL and n3 in names: rows.append((n3, self.sp3.value()))
            if rows[0][0] not in names or rows[1][0] not in names: show_msg('اختار مادة 1 ومادة 2.', 'warning'); return
        items, vc = [], {}
        for nm, mins in rows:
            sub = next((x for x in self.subjects if x['Name'] == nm), None); pid = get_playlist_id(sub['Url']) if sub else None
            if get_domain(self.main_s.get('StudyUrl', '')) is None and not pid and not (sub and sub.get('ReviewUrl')): show_msg('اكتب رابط المنصة أو اختار مادة لها بلاي ليست أو فيديو مراجعة.', 'warning'); return
            vids = []
            if pid:
                vids = vc.get(pid) or (get_playlist_videos(pid, cache_only=True) if playlist_cache_fresh(pid) else fetch_with_dialog(self, pid)); vc[pid] = vids
                if not vids: show_msg('مقدرتش أجيب فيديوهات البلاي ليست.', 'warning'); return
            items.append((nm, mins, pid, vids))
        built = [self._build_res(*it) for it in items]; S = built[0]
        if len(built) > 1: S['Plan'] = [{k: b[k] for k in ('SubjectName', 'StudyMin', 'Playlists', 'Domains', 'ReviewUrl', 'ReviewTitle')} for b in built]; S['Step'] = 0
        self.study_state = S; self.accept()
class RiwaqExtras:
    _notified = ''; _dash_day = None
    def build_exam_option(self, parent_lay):
        self.exam_break_list = []
        self.chk_exam = QtWidgets.QCheckBox(T('🎓 وضع الامتحان (بدون خروج طوارئ، أقصى مذاكرة 3 ساعات)')); self.chk_exam.setStyleSheet(f'color: {N["Red"]};'); parent_lay.addWidget(self.chk_exam)
        r2 = QtWidgets.QHBoxLayout(); self.sp_exam_min = mk_spin(li_int('ExamMin', 10, 180, 120), 10, 180, 5, 65); self.sp_exam_parts = mk_spin(li_int('ExamParts', 1, 3, 1), 1, 3, 1, 55)
        self.sp_exam_breaks = mk_spin(li_int('ExamBreaks', 0, 3, 0), 0, 3, 1, 55); self.sp_exam_bmin = mk_spin(li_int('ExamBreakMin', 1, 30, 10), 1, 30, 1, 55)
        r2.addWidget(mk_lbl('إجمالي وقت الامتحان (د):', N['TextDim'], 9)); r2.addWidget(self.sp_exam_min); r2.addWidget(mk_lbl('عدد الفترات (1-3):', N['TextDim'], 9)); r2.addWidget(self.sp_exam_parts); r2.addStretch(1); parent_lay.addLayout(r2)
        r3 = QtWidgets.QHBoxLayout(); r3.addWidget(mk_lbl('عدد البريكات (0-3):', N['TextDim'], 9)); r3.addWidget(self.sp_exam_breaks)
        r3.addWidget(mk_lbl('مدة كل بريك (د، أقصاه 30):', N['TextDim'], 9)); r3.addWidget(self.sp_exam_bmin); r3.addStretch(1); parent_lay.addLayout(r3)

    def exam_rows(self):
        nm = self.clean(self.cb_sub.currentText()); names = [x['Name'] for x in self.subjects]
        if nm not in names: show_msg('اختار مادة الفترة 1 الأول (وضع الامتحان لمادة واحدة).', 'warning'); return None
        total = max(10, min(180, self.sp_exam_min.value())); parts = max(1, min(3, self.sp_exam_parts.value()))
        nb = min(max(0, min(3, self.sp_exam_breaks.value())), parts - 1); self.sp_exam_breaks.setValue(nb); bm = max(1, min(30, self.sp_exam_bmin.value()))
        base = total // parts; mins = [base] * parts; mins[-1] += total - base * parts; self.exam_break_list = [bm if i < nb else 0 for i in range(parts - 1)]
        li_set(ExamMin=total, ExamParts=parts, ExamBreaks=nb, ExamBreakMin=bm); return [(nm, m) for m in mins]

    def build_emg_card(self, parent_lay):
        self.card_emg, self.emg_body = mk_card(N['Red']); parent_lay.addWidget(self.card_emg)

    def refresh_emg_card(self):
        if not hasattr(self, 'emg_body'): return
        self._clear_lay(self.emg_body)
        locked = getattr(self, 'locked_mode', False)
        if emg_active():
            d = emg_get(); info = emg_day_info(d); rem, lim = emg_remaining_open_sec(d)
            if info['started']:
                self.emg_body.addWidget(mk_lbl('🚨 وضع الامتحانات الطارئ — اليوم %d من %d' % (info['day_num'], info['total_days']), N['Red'], 12, True))
                self.emg_body.addWidget(mk_lbl('🔓 رصيد الفتح المتبقي اليوم: %s  (من %s)' % (fmt_time(rem), fmt_time(lim)), N['Orange'], 10, True))
                b = mk_btn('🔒 دخول لشاشة الوضع الطارئ', self.enter_emg_lock, N['BgDark'], N['Red'], 10, pad_y=7); b.setEnabled(not locked)
                self.emg_body.addWidget(b)
            else:
                self.emg_body.addWidget(mk_lbl('🚨 وضع الامتحانات الطارئ مجدول — يبدأ %s (بعد %d يوم)' % (info['sd'].isoformat(), info['days_until']), N['Orange'], 11, True))
        else:
            self.emg_body.addWidget(mk_lbl('🚨 وضع الامتحانات الطارئ (24 ساعة)', N['Red'], 12, True))
            self.emg_body.addWidget(mk_lbl('تشديد المذاكرة لأيام الامتحانات: قفل 24 ساعة + رصيد فتح بحد أقصى 6 ساعات + 15 دقيقة صلاة عند الأذان.', N['TextDim'], 9, wrap=True))
            b = mk_btn('🚨 وضع الامتحانات الطارئ (24 ساعة)', self.open_emg_setup, N['Red'], size=10, pad_y=7); b.setEnabled(not locked)
            self.emg_body.addWidget(b)

    def open_emg_setup(self):
        if getattr(self, 'locked_mode', False): return
        dlg = EmergencySetupDialog(self)
        if dlg.exec() == QtWidgets.QDialog.Accepted and dlg.activated_cfg:
            self.refresh_emg_card()
            if emg_day_info(dlg.activated_cfg)['started']: self.enter_emg_lock()

    def enter_emg_lock(self):
        if getattr(self, 'locked_mode', False): return
        self.commit_pending_subject(); self.save_all(True)
        self.launch_emergency = True; self.closing_for_session = True; self._tick_timer.stop(); self.tray.stop(); self.close()
        QtWidgets.QApplication.instance().exit(0)

    def build_extra_cards(self, parent_lay):
        self.card_exam, self.exam_body = mk_card(N['Red']); self.card_syl, self.syl_body = mk_card(N['Green'])
        parent_lay.addWidget(self.card_exam); parent_lay.addWidget(self.card_syl)

    def _clear_lay(self, lay):
        while lay.count():
            it = lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
            elif it.layout(): self._clear_lay(it.layout())

    def refresh_extra_cards(self):
        self.refresh_emg_card()
        if not hasattr(self, 'exam_body'): return
        self._clear_lay(self.exam_body); self.exam_body.addWidget(mk_lbl('⏳ عداد الامتحانات', N['TextMain'], 12, True))
        ex = upcoming_exams()[:4]
        if not ex: self.exam_body.addWidget(mk_lbl('مفيش امتحانات متسجلة — ضيفها من الإعدادات ← الامتحانات والمنهج.', N['TextDim'], 9, wrap=True))
        for n, nm, d in ex:
            rw = QtWidgets.QHBoxLayout(); col = N['Red'] if n <= 3 else (N['Orange'] if n <= 7 else N['Green'])
            rw.addWidget(mk_lbl(nm, N['TextMain'], 10, True)); rw.addStretch(1); rw.addWidget(mk_lbl(d.strftime('%d/%m/%Y'), N['TextDim'], 9)); rw.addSpacing(8)
            rw.addWidget(mk_lbl(T('النهارده! 🔥') if n == 0 else (T('بكرة') if n == 1 else T('باقي %d يوم') % n), col, 10, True)); self.exam_body.addLayout(rw)
        self._clear_lay(self.syl_body); self.syl_body.addWidget(mk_lbl('📚 متابعة المنهج', N['TextMain'], 12, True))
        data = syllabus_progress(self.subjects)
        if not data: self.syl_body.addWidget(mk_lbl('ضيف مواد من الإعدادات عشان نتابع تقدمك.', N['TextDim'], 9, wrap=True))
        for it in data:
            pct = (it['Done'] / float(it['Total'])) if it['Total'] else 0.0
            self.syl_body.addWidget(mk_lbl('%s — %s' % (it['Name'], (T('%d من %d (%d%%)') % (it['Done'], it['Total'], int(pct * 100))) if it['Total'] else T('لسه مفيش بيانات')), N['Cyan'], 10, True))
            pb = QtWidgets.QProgressBar(); pb.setRange(0, 100); pb.setValue(int(max(0, min(100, round(pct * 100))))); pb.setTextVisible(False); self.syl_body.addWidget(pb)
            if it['Last']: self.syl_body.addWidget(mk_lbl(T('▶ تكمل من: %s') % it['Last'], N['TextDim'], 9, wrap=True))

    def save_li_extras(self):
        if not hasattr(self, '_li_fields'): return
        upd = {}
        for k, w, kind in self._li_fields:
            try: upd[k] = bool(w.isChecked()) if kind == 'bool' else (int(w.value()) if kind == 'int' else str(w.text()))
            except Exception: pass
        if upd: li_set(**upd)

    def build_extra_settings(self, mk):
        self._li_fields = []
        def bind_chk(key, text):
            c = QtWidgets.QCheckBox(T(text)); c.setChecked(bool(li_get().get(key))); c.setStyleSheet(f'color: {N["Green"]};')
            c.stateChanged.connect(lambda _=0, k=key, w=c: li_set(**{k: bool(w.isChecked())})); self._li_fields.append((key, c, 'bool')); return c
        def bind_spin(key, lo, hi, step=1):
            sp = mk_spin(li_get().get(key, lo), lo, hi, step, 75); sp.valueChanged.connect(lambda v, k=key: li_set(**{k: int(v)})); self._li_fields.append((key, sp, 'int')); return sp
        def bind_times(key):
            tp = TimesPicker(str(li_get().get(key, ''))); tp.changed.connect(lambda k=key, w=tp: li_set(**{k: w.text()})); self._li_fields.append((key, tp, 'str')); return tp
        def bind_ent(key):
            ed = mk_ent(str(li_get().get(key, '')), min_w=200); ed.textChanged.connect(lambda txt, k=key: li_set(**{k: txt})); self._li_fields.append((key, ed, 'str')); return ed

        pe = QtWidgets.QWidget(); pe_lay = QtWidgets.QVBoxLayout(pe); pe_lay.setContentsMargins(14, 12, 14, 12); pe_lay.setSpacing(8)
        pe_lay.addWidget(mk_lbl('⏳ الامتحانات', N['Red'], 11, True)); self.exam_lb = QtWidgets.QListWidget(); self.exam_lb.setMaximumHeight(115); pe_lay.addWidget(self.exam_lb)
        t = dtm.date.today(); r = QtWidgets.QHBoxLayout(); self.ex_name = mk_ent(''); self.ex_d, self.ex_m, self.ex_y = mk_spin(t.day, 1, 31, 1, 60), mk_spin(t.month, 1, 12, 1, 60), mk_spin(t.year, 2025, 2040, 1, 78)
        r.addWidget(mk_lbl('اسم الامتحان', None, 9)); r.addWidget(self.ex_name, 1); r.addWidget(mk_lbl('يوم', None, 9)); r.addWidget(self.ex_d); r.addWidget(mk_lbl('شهر', None, 9)); r.addWidget(self.ex_m); r.addWidget(mk_lbl('سنة', None, 9)); r.addWidget(self.ex_y); pe_lay.addLayout(r)
        r2 = QtWidgets.QHBoxLayout(); r2.addWidget(mk_btn('+ إضافة', self.exam_add, N['Green'], size=9, pad_y=5)); r2.addWidget(mk_btn('حذف', self.exam_del, N['Red'], size=9, pad_y=5)); r2.addStretch(1); pe_lay.addLayout(r2)
        sep = QtWidgets.QFrame(); sep.setFixedHeight(1); sep.setStyleSheet(f'background-color: {N["Line"]};'); pe_lay.addWidget(sep)
        pe_lay.addWidget(mk_lbl('📚 تقدم المنهج (يدوي — لو سبته فاضي بيتحسب من البلاي ليست)', N['Green'], 11, True, wrap=True))
        self.syl_rows_lay = QtWidgets.QVBoxLayout(); self.syl_rows_lay.setSpacing(5); pe_lay.addLayout(self.syl_rows_lay); pe_lay.addStretch(1)
        mk('  الامتحانات والمنهج  ', _scroll_wrap(pe)); self.refresh_exam_list(); self.rebuild_syllabus_rows()

        px = QtWidgets.QWidget(); px_lay = QtWidgets.QVBoxLayout(px); px_lay.setContentsMargins(14, 12, 14, 12); px_lay.setSpacing(8)
        def add_row(label_t, widget):
            rw = QtWidgets.QHBoxLayout()
            if label_t: rw.addWidget(mk_lbl(label_t, None, 10))
            rw.addWidget(widget); rw.addStretch(1); px_lay.addLayout(rw)
        px_lay.addWidget(mk_lbl('🔔 إشعار "تحب نبدأ؟"', N['Cyan'], 11, True)); px_lay.addWidget(bind_chk('NotifyOn', 'فعّل الإشعار في المواعيد دي (بس لو فيه مادة في جدول النهارده)')); px_lay.addWidget(mk_lbl('مواعيد الإشعار (بيظهر في الميعاد بالظبط ولو اتجاهلته مش بيتكرر):', None, 10)); px_lay.addWidget(bind_times('NotifyTimes'))
        px_lay.addWidget(mk_lbl('🕌 وضع الصلاة', N['Green'], 11, True)); px_lay.addWidget(bind_chk('PrayerAuto', 'أوقّف عداد الجلسة تلقائي وقت الأذان')); add_row('مدة وقف الصلاة (د)', bind_spin('PrayerMin', 3, 60))
        px_lay.addWidget(mk_lbl('📖 ورد القرآن في البريك', N['Purple'], 11, True)); add_row('عدد صفحات الورد في اليوم', bind_spin('WirdPages', 1, 20)); add_row('الصفحة الحالية', bind_spin('WirdPage', 1, 604))
        px_lay.addWidget(mk_lbl('🔁 فتح البرامج المقفولة تاني', N['Cyan'], 11, True)); px_lay.addWidget(bind_chk('ReopenApps', 'ارجّع فتح البرامج اللي القفل قفلها لما القفل يتفك')); px_lay.addWidget(mk_lbl('برامج متتفتحش تاني (أسماء مفصولة بفاصلة، مثال: steam, chrome)', None, 10, wrap=True)); px_lay.addWidget(bind_ent('ReopenSkip'))
        px_lay.addWidget(mk_lbl('💧 تذكير صحي', N['Orange'], 11, True)); px_lay.addWidget(bind_chk('HealthOn', 'فعّل التذكير أثناء المذاكرة')); add_row('كل كام دقيقة', bind_spin('HealthMin', 10, 120, 5))
        px_lay.addWidget(mk_lbl('🔔 تذكيرات عايمة (صلاة، صلاة على النبي ﷺ، أدعية)', N['Green'], 11, True))
        px_lay.addWidget(bind_chk('RemindOn', 'فعّل التذكيرات العايمة (بتظهر فوق أي قفل)')); px_lay.addWidget(bind_chk('RemindSound', 'صوت خفيف مع كل تذكير'))
        add_row('الصلاة اللي فاتتك — كل كام دقيقة (0 = إيقاف)', bind_spin('RemindPrayerMin', 0, 240, 5))
        add_row('الصلاة على النبي ﷺ — كل كام دقيقة (0 = إيقاف)', bind_spin('RemindSalawatMin', 0, 240, 5))
        add_row('الأدعية — كل كام دقيقة (0 = إيقاف)', bind_spin('RemindDuaMin', 0, 240, 5))
        add_row('', mk_btn('🔔 جرّب التذكيرات الآن', lambda: REMINDERS.demo(), N['Cyan'], size=9, pad_y=5))
        px_lay.addWidget(mk_lbl('🎧 صوت التركيز', N['Cyan'], 11, True))
        self.cb_def_snd = mk_combo([T(n) for n, _ in FOCUS_SOUNDS], min_w=170); self.cb_def_snd.setCurrentText(focus_label(focus_kind(li_get().get('Sound'))))
        self.cb_def_snd.activated.connect(lambda _=0: li_set(Sound=next((n for n, k in FOCUS_SOUNDS if T(n) == self.cb_def_snd.currentText()), 'بدون')))
        add_row('الصوت الافتراضي', self.cb_def_snd); px_lay.addStretch(1); mk('  مزايا إضافية  ', _scroll_wrap(px))

    def refresh_exam_list(self):
        self.exam_lb.clear()
        for e in sorted(li_get().get('Exams') or [], key=lambda x: x.get('Date', '')): self.exam_lb.addItem('%s — %s' % (e.get('Name', ''), e.get('Date', '')))
    def exam_add(self):
        nm = self.ex_name.text().strip()
        try: d = dtm.date(self.ex_y.value(), self.ex_m.value(), self.ex_d.value())
        except ValueError: show_msg('التاريخ مش صحيح.', 'warning'); return
        if not nm: show_msg('اكتب اسم الامتحان.', 'warning'); return
        li = li_get(); ex = list(li.get('Exams') or []); ex.append(dict(Name=nm, Date=d.isoformat())); li_set(Exams=ex); self.ex_name.setText(''); self.refresh_exam_list(); self.refresh_extra_cards()
    def exam_del(self):
        idx = self.exam_lb.currentRow()
        if idx < 0: return
        ordered = sorted(li_get().get('Exams') or [], key=lambda x: x.get('Date', '')); del ordered[idx]; li_set(Exams=ordered); self.refresh_exam_list(); self.refresh_extra_cards()
    def rebuild_syllabus_rows(self):
        if not hasattr(self, 'syl_rows_lay'): return
        self._clear_lay(self.syl_rows_lay); syl = li_get().get('Syllabus') or {}
        if not self.subjects: self.syl_rows_lay.addWidget(mk_lbl('ضيف مواد الأول من تبويب المواد.', N['TextDim'], 9)); return
        for s in self.subjects:
            nm = s['Name']; cur = syl.get(nm) or {}; rw = QtWidgets.QHBoxLayout(); nl = mk_lbl(nm, N['Cyan'], 10, True); nl.setFixedWidth(135)
            sp_d, sp_t = mk_spin(cur.get('done', 0), 0, 9999, 1, 70), mk_spin(cur.get('total', 0), 0, 9999, 1, 70)
            def save_s(_=0, nm=nm, a=sp_d, b=sp_t):
                m = dict(li_get().get('Syllabus') or {}); m[nm] = dict(done=max(0, a.value()), total=max(0, b.value())); li_set(Syllabus=m)
                try: self.refresh_extra_cards()
                except Exception: pass
            sp_d.valueChanged.connect(save_s); sp_t.valueChanged.connect(save_s)
            rw.addWidget(nl); rw.addWidget(sp_d); rw.addWidget(mk_lbl('من', None, 9)); rw.addWidget(sp_t); rw.addWidget(mk_lbl('(خلصت / الإجمالي)', N['TextDim'], 8)); rw.addStretch(1); self.syl_rows_lay.addLayout(rw)

    def tick_extras_main(self):
        today = dtm.date.today()
        if self._dash_day != today: self._dash_day = today; self.refresh_dash()
        if getattr(self, 'locked_mode', False): return
        if emg_active() and emg_day_info()['started']:
            self.enter_emg_lock(); return
        li = li_get()
        if not li.get('NotifyOn'): return
        now = dtm.datetime.now()
        fired = getattr(self, '_notified_keys', None)
        if fired is None: fired = self._notified_keys = set()
        for t_s in parse_times(li.get('NotifyTimes')):
            hh, mm = map(int, t_s.split(':')); tgt = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            k = tgt.strftime('%Y-%m-%d %H:%M')
            if not (0 <= (now - tgt).total_seconds() < 90) or k in fired: continue
            fired.add(k)
            for old in [x for x in fired if not x.startswith(now.strftime('%Y-%m-%d'))]: fired.discard(old)
            r = next((x for x in self.sched if x['DayIndex'] == today_idx()), None)
            subs = [x for x in ([r['Sub1'], r['Sub2'], r.get('Sub3')] if r else []) if x and x != NONE_LABEL]
            if not subs or is_fullscreen_or_game(): continue
            msg = T('تحب نبدأ مذاكرة %s؟') % ' + '.join(subs)
            go = lambda: (self.restore_from_tray('dash'), self.on_start())
            if REMINDERS is not None: REMINDERS.show_start(msg, go)
            elif ask_yes_no(msg): go()
            break

    def maybe_weekly_report(self):
        wk = week_key()
        if li_get().get('LastReport') == wk or weekly_report_data()['total'] <= 0: return
        li_set(LastReport=wk)
        if self.isVisible(): self.show_weekly_report()

    def show_weekly_report(self):
        dlg = QtWidgets.QDialog(self); dlg.setWindowTitle(T('📄 التقرير الأسبوعي')); dlg.resize(440, 420)
        dlg.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        lay = QtWidgets.QVBoxLayout(dlg); lay.setContentsMargins(16, 12, 16, 14); lay.setSpacing(10)
        bar = QtWidgets.QFrame(); bar.setFixedHeight(4); bar.setStyleSheet(f'background-color: {N["Purple"]}; border-radius: 2px;'); lay.addWidget(bar)
        lay.addWidget(mk_lbl('📄 التقرير الأسبوعي', N['Purple'], 14, True, QtCore.Qt.AlignCenter))
        box = QtWidgets.QFrame(); box.setObjectName('Card'); bl = QtWidgets.QVBoxLayout(box); bl.setContentsMargins(14, 12, 14, 12)
        tl = QtWidgets.QLabel(weekly_report_text()); tl.setWordWrap(True); tl.setFont(QtGui.QFont(FONT, 10)); tl.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeading)
        bl.addWidget(tl, 1); lay.addWidget(box, 1); lay.addWidget(mk_btn('إغلاق', dlg.accept, N['Green'], size=10, pad_y=6)); dlg.exec()
class LockExtras:
    def init_extras(self):
        S = self.S; self.li = li_get(); S['Solve'] = False; S.setdefault('Prayer', False); S.setdefault('PrayerElapsed', 0.0)
        self.solve_start = 0.0; self.solve_prev = None; self.health_acc = 0.0; self.health_msg = ''; self.health_until = 0.0; self.health_i = 0
        self.dhikr_i = 0; self.dhikr_t = 0.0
        self._adhan_seen = _ADHAN_FIRED.get('key'); self.prayer_len = max(1, int(self.li.get('PrayerMin', 15))) * 60

    def _cmd(self, c):
        if getattr(self, 'server', None): self.server.cmd = c

    def build_extras(self, parent_lay):
        self.w_sound = SoundPanel(); self.cb_sound = self.w_sound.cb; parent_lay.addWidget(self.w_sound)

        self.w_actions = QtWidgets.QWidget(); ar = QtWidgets.QHBoxLayout(self.w_actions); ar.setContentsMargins(0, 0, 0, 0); ar.setSpacing(6)
        self.btn_solve = mk_btn('📝 وقت الحل', self.solve_click, N['Cyan'], size=9, pad_y=4); self.btn_prayer = mk_btn('🕌 وضع صلاة', self.prayer_click, N['Green'], size=9, pad_y=4)
        ar.addWidget(self.btn_solve, 1); ar.addWidget(self.btn_prayer, 1); parent_lay.addWidget(self.w_actions)

        self.break_box = QtWidgets.QFrame(); self.break_box.setObjectName('Card'); bbl = QtWidgets.QVBoxLayout(self.break_box); bbl.setContentsMargins(10, 8, 10, 8); bbl.setSpacing(5)
        self.l_wird = mk_lbl('', N['Green'], 10, True, QtCore.Qt.AlignCenter, wrap=True); bbl.addWidget(self.l_wird)
        wr = QtWidgets.QHBoxLayout(); wr.addWidget(mk_btn('📖 افتح الورد', self.wird_open, N['Cyan'], size=9, pad_y=4), 1)
        self.btn_wird = mk_btn('✔ خلّصت الورد', self.wird_done, N['Green'], size=9, pad_y=4); wr.addWidget(self.btn_wird, 1); bbl.addLayout(wr)
        self.l_dhikr = mk_lbl('', N['Purple'], 9, True, QtCore.Qt.AlignCenter, wrap=True); bbl.addWidget(self.l_dhikr)
        parent_lay.addWidget(self.break_box)
        self.btn_skip_break = mk_btn('⏭ تخطي البريك', self.skip_break_click, N['Orange'], size=10, pad_y=6); parent_lay.addWidget(self.btn_skip_break)

    def fit(self):
        w = 340; self.setMinimumSize(0, 0); self.setMaximumSize(16777215, 16777215); self.setFixedWidth(w)
        lay = self.root_box.layout(); lay.activate(); need = lay.totalHeightForWidth(w) if lay.hasHeightForWidth() else lay.totalSizeHint().height()
        scr = QtWidgets.QApplication.primaryScreen().availableGeometry(); h = min(max(need, 250), 520, int(scr.height() * 0.7))
        self.setFixedSize(w, h); self.move(scr.x() + scr.width() - w - 12, scr.y() + scr.height() - h - 12)

    def skip_break_click(self):
        if self.S.get('Phase') == 'break': self.end_break(False)

    def update_extras_look(self, bg):
        S = self.S; is_brk = (S['Phase'] == 'break')
        for w in getattr(self, 'study_widgets', ()): w.setVisible(not is_brk)
        self.btn_more.setVisible(not is_brk); self.more_tabs.setVisible(not is_brk and self.btn_more.isChecked())
        if is_brk:
            if S.get('Solve'): self.end_solve(True)
            stop_focus(False); self.cb_sound.setCurrentText(T('بدون')); self.w_sound.hide(); self.w_actions.hide(); self.break_box.show(); self.btn_skip_break.show(); self.refresh_wird_ui(); self.dhikr_t = 0.0
        else:
            self.break_box.hide(); self.btn_skip_break.hide(); self.w_sound.show(); self.w_actions.show()
        self.fit()

    def refresh_wird_ui(self):
        page, n, done = wird_state(); pages = ('%d' % page) if n == 1 else ('%d – %d' % (page, min(604, page + n - 1)))
        self.l_wird.setText(T('✅ خلّصت ورد النهارده') if done else T('📖 ورد النهارده: صفحة %s') % pages); self.btn_wird.setEnabled(not done)
    def wird_open(self): open_url(self.S['Browser'], 'https://quran.com/page/%d' % wird_state()[0])
    def wird_done(self): wird_advance(); self.refresh_wird_ui()
    def cur_kind(self): return focus_kind(self.cb_sound.currentText())
    def sound_changed(self):
        k = self.cur_kind()
        if k: play_focus(k)
        else: stop_focus()
    def solve_click(self):
        S = self.S
        if S['Phase'] != 'study' or S.get('Prayer'): return
        if S.get('Solve'): self.end_solve()
        else:
            S['Solve'] = True; self.solve_start = time.monotonic(); self.solve_prev = self.cur_kind()
            k = self.solve_prev or focus_kind(self.li.get('Sound')) or 'piano'; self.cb_sound.setCurrentText(focus_label(k)); play_focus(k); self._cmd('pause')
    def end_solve(self, silent=False):
        S = self.S
        if not S.get('Solve'): return
        S['Solve'] = False; mins = (time.monotonic() - self.solve_start) / 60.0
        if mins >= 0.2: add_log('solve', round(mins, 1), S.get('SubjectName', ''))
        if self.solve_prev is None: stop_focus(); self.cb_sound.setCurrentText(T('بدون'))
        if not silent: self._cmd('play')
    def prayer_click(self):
        if self.S.get('Prayer'): self.end_prayer(False)
        else: self.start_prayer(False)
    def start_prayer(self, auto=False):
        S = self.S
        if S['Phase'] != 'study' or S.get('Prayer'): return
        if S.get('Solve'): self.end_solve(True)
        self.prayer_len = max(1, int(li_get().get('PrayerMin', 15))) * 60
        S.update(Prayer=True, PrayerElapsed=0.0, Paused=False, PauseElapsed=0.0); save_state(S); self._cmd('pause')
        if auto: self._lift()
    def end_prayer(self, auto):
        S = self.S; S.update(Prayer=False, PrayerElapsed=0.0); save_state(S); self._cmd('play')
        if auto: self._lift()
    def _lift(self):
        try:
            self.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True); self.showNormal(); self.raise_(); play_alert(2)
            QtCore.QTimer.singleShot(2000, lambda: (self.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, False), self.show()) if _qt_valid(self) else None)
        except Exception: pass
    def study_line2(self, paused):
        S = self.S
        if paused: return T('⏸ استراحة — هترجع تلقائي بعد %s') % fmt_time(max(0, PAUSE_SEC - float(S.get('PauseElapsed', 0))))
        if S.get('Prayer'): return T('🕌 وضع صلاة — هترجع بعد %s') % fmt_time(max(0, self.prayer_len - float(S.get('PrayerElapsed', 0))))
        if S.get('Solve'): return T('📝 وقت الحل: %s') % fmt_time(time.monotonic() - self.solve_start)
        if time.monotonic() < self.health_until: return T(self.health_msg)
        if S.get('Exam'): return T('🎓 وضع الامتحان — مفيش خروج لحد ما الوقت يخلص')
        return self.info_note
    def tick_extras(self, dt, paused):
        S = self.S; now = time.monotonic()
        if S['Phase'] == 'study' and not paused and not S.get('Prayer') and self.li.get('HealthOn'):
            self.health_acc += dt
            if self.health_acc >= max(10, int(self.li.get('HealthMin', 45))) * 60:
                self.health_acc = 0.0; self.health_msg = HEALTH_MSGS[self.health_i % len(HEALTH_MSGS)]; self.health_i += 1; self.health_until = now + 40
                if not is_fullscreen_or_game(): play_alert(2); notify_user(self, 'Riwaq', T(self.health_msg))
        key = _ADHAN_FIRED.get('key')
        if key and key != self._adhan_seen:
            self._adhan_seen = key
            if S['Phase'] == 'study' and self.li.get('PrayerAuto', True) and not S.get('Prayer'): self.start_prayer(True)
        if S['Phase'] == 'break' and (self.dhikr_t == 0.0 or now - self.dhikr_t > 20):
            self.dhikr_t = now; pool = [x for pair in zip(LOCAL_HADITHS, SHORT_ADHKAR) for x in pair] + LOCAL_HADITHS[len(SHORT_ADHKAR):]
            self.l_dhikr.setText(pool[self.dhikr_i % len(pool)]); self.dhikr_i += 1
        if S['Phase'] == 'study':
            self.btn_solve.setText(T('↩ رجوع للشرح') if S.get('Solve') else T('📝 وقت الحل')); self.btn_solve.setEnabled(not bool(S.get('Prayer')))
            self.btn_prayer.setText(T('▶ رجعت من الصلاة') if S.get('Prayer') else T('🕌 وضع صلاة (%d د)') % (self.prayer_len // 60))
            self.btn_prayer.setEnabled(not (S.get('Solve') or paused))
    def pump_progress(self):
        pr = getattr(self.server, 'prog', None) if self.server else None
        if not pr: return
        self.server.prog = None; q = urllib.parse.parse_qs(pr.lstrip('?')); l = (q.get('l') or [''])[0]; v = (q.get('v') or [''])[0]
        if l in [p['Id'] for p in self.S.get('Playlists', [])] and re.match(r'^[A-Za-z0-9_-]{6,20}$', v):
            self.S.setdefault('LastVid', {})[l] = v; save_progress(l, v)
    def exam_advance(self):
        S = self.S; plan = S.get('Plan') or []; step = int(S.get('Step', 0))
        if step >= len(plan) - 1: self.finish(False); return True
        gaps = S.get('ExamBreaks') or []; bl = int(gaps[step]) if step < len(gaps) else 0
        if bl <= 0: S.update(plan[step + 1]); S['Step'] = step + 1; save_state(S); self.start_player_server(); self.enter_study(); play_alert(3); return True
        S.update(Phase='break', PhaseElapsed=0.0, Paused=False, PauseElapsed=0.0, Prayer=False, PrayerElapsed=0.0, BreakBytes=0, IsLongBreak=False, BreakMin=min(30, bl))
        self.last_net = net_bytes(); self.warned = False; save_state(S); remove_browser_policies(); restore_toast(S); self.update_look(); play_alert(2); return True
    def finish_extras(self):
        try:
            if self.S.get('Solve'): self.end_solve(True)
        except Exception: pass
        stop_focus(False)

class MainForm(QtWidgets.QMainWindow, RiwaqExtras):
    def __init__(self, start_in_tray=False, locked_mode=False):
        super().__init__(); self._ready = False; self.locked_mode = bool(locked_mode); self._closing_by_lock = False
        if not self.locked_mode and not SAFE and not os.path.exists(STATE_FILE) and not emg_active(): reg_set(TOAST_KEY, 'ToastEnabled', 1)
        self.s = load_json(SETTINGS_FILE, {}) or {}
        self.setWindowTitle(APP_NAME)
        ico = ensure_app_ico()
        if ico: self.setWindowIcon(QtGui.QIcon(ico))
        scr = QtWidgets.QApplication.primaryScreen().availableGeometry(); ww, wh = min(880, max(720, scr.width() - 40)), min(780, max(580, scr.height() - 60))
        cw = self.centralWidget()
        if cw is not None and not isinstance(cw, QtWidgets.QScrollArea):
            cw = self.takeCentralWidget(); self.setCentralWidget(scroll_wrap(cw))
        ww, wh = min(ww, int(scr.width() * 0.75)), min(wh, int(scr.height() * 0.75))
        self.resize(ww, wh); self.setMinimumSize(480, 360); self.move(scr.x() + max(0, (scr.width() - ww) // 2), scr.y() + max(0, (scr.height() - wh) // 2))
        UIREF['parent'] = self; self.valid = True; self.result = None; self.force_exited = False; self.closing_for_session = False
        if PHONE_BRIDGE is not None: PHONE_BRIDGE.signals.request.connect(self._handle_phone_request)
        self.launch_emergency = False; self.restart = False; self.suppress = True; self.in_exit_code = False; self._balloon_shown = False; self._adhan_dlg = None

        self.browsers = [n for n in BROWSERS if find_browser_exe(n)]
        if not self.browsers: show_msg('مش لاقي متصفح (Chrome / Edge / Thorium / Brave / Opera / Vivaldi).', 'error'); self.valid = False; return
        self.subjects = [dict(Name=str(x['Name']), Url=str(x.get('Url','')), ReviewUrl=str(x.get('ReviewUrl','')), ReviewTitle=str(x.get('ReviewTitle','')), Min=_min_of(x.get('Min') or DEFAULTS['StudyMin'])) for x in (self.s.get('Subjects') or []) if isinstance(x, dict) and x.get('Name') and (x.get('Url') or x.get('ReviewUrl'))]
        self.apps = [a for a in (self.s.get('Apps') or []) if a and os.path.exists(a)]
        self.sched = load_schedule(); self.sched_cbs = []; self.ind = dict(Running=False, Total=0, Remaining=0)
        self._save_timer = QtCore.QTimer(self); self._save_timer.setSingleShot(True); self._save_timer.timeout.connect(lambda: self.save_all(False))

        self.build_shell(); self.build_dash(); self.build_settings(); self.build_stats(); self.build_islamic(); self.build_clock()
        self.init_values(); sync_autostart(self.chk_autostart.isChecked()); self.populate_combos(); self.load_schedule_ui(); self.sync_dash(); self.refresh_dash(); self.update_sum(); self.update_start_text()
        self.suppress = False; self._ready = True; self._changes_since_manual_save = set(); self._manual_baseline = {'settings': dict(self.s), 'schedule': load_schedule(), 'extras': li_get()}; self.on_sub_pick(); self.show_view('dash')
        if self.locked_mode:
            self.tray = None; self.apply_lock_restrictions()
        else:
            QtCore.QTimer.singleShot(2500, self.maybe_weekly_report)
            self.tray = TrayIcon(lambda act: ui_post(lambda: self.on_tray_action(act) if _qt_valid(self) else None), lambda: T('🚪  إغلاق البرنامج (كودين)'))
        self._tick_timer = QtCore.QTimer(self); self._tick_timer.timeout.connect(self.dash_tick); self._tick_timer.start(1000)
        if start_in_tray and not self.locked_mode: QtCore.QTimer.singleShot(120, lambda: self.minimize_to_tray(silent=True))
        else: self.show()

    def showEvent(self, event): super().showEvent(event); set_win_dark_bar(self, THEME == 'dark')
    def init_values(self):
        def g(k):
            v = self.s.get(k)
            if v in (None, ''): return DEFAULTS[k]
            try: return int(float(to_ascii_digits(v)))
            except Exception: return DEFAULTS[k]
        for k in DEFAULTS:
            if k in self.w: self.w[k].setValue(max(NUM_RANGES[k][0], min(NUM_RANGES[k][1], g(k))))
        br = self.s.get('Browser'); self.w['Browser'].setCurrentText(br if br in self.browsers else self.browsers[0])
        self.w['StudyUrl'].setText(self.s.get('StudyUrl', '')); ai = self.s.get('AiChoice')
        self.w['AiChoice'].setCurrentText(ai if ai in list(AI_PRESETS) + [CUSTOM_AI_LABEL] else 'ChatGPT')
        self.w['AiCustomUrl'].setText(self.s.get('AiCustomUrl', '')); self.ai_ent.setEnabled(self.w['AiChoice'].currentText() == CUSTOM_AI_LABEL)
        self.w['ExtraSites'].setText(self.s.get('ExtraSites', ''))
        self.w['SessMin'].setValue(_min_of(self.s.get('Min1') or DEFAULTS['StudyMin']))
        self.w['Min2'].setValue(_min_of(self.s.get('Min2') or DEFAULTS['StudyMin']))
        self.w['Min3'].setValue(_min_of(self.s.get('Min3') or DEFAULTS['StudyMin']))
        self.chk_autostart.blockSignals(True); self.chk_autostart.setChecked(bool(self.s.get('AutoStart', True))); self.chk_autostart.blockSignals(False)
        tot = self.num('TimerMin') * 60 + self.num('TimerSec')
        if tot <= 0: tot = 1500; self.w['TimerMin'].setValue(25); self.w['TimerSec'].setValue(0)
        self.ind.update(Total=tot, Remaining=tot); self.lbl_timer.setText(fmt_time(tot))

    def apply_lock_restrictions(self):
        if not self.locked_mode: return
        self.setWindowTitle(APP_NAME + ' — 🔒')
        for k in ('Sub1', 'Sub2', 'Sub3', 'SessMin', 'Min2', 'Min3', 'StudyMin', 'BreakMin', 'LongBreakMin', 'LongBreakEvery', 'BreakDataMB', 'Browser', 'StudyUrl', 'AiChoice', 'AiCustomUrl', 'ExtraSites'):
            if k in self.w: self.w[k].setEnabled(False)
        for attr in ('btn_start', 'chk_exam', 'sp_exam_min', 'sp_exam_parts', 'sp_exam_breaks', 'sp_exam_bmin', 'chk_autostart', 'btn_new_prof', 'btn_sub_add', 'btn_sub_del', 'sub_name', 'sub_url', 'sub_min', 'btn_app_add', 'btn_app_del', 'btn_import_cfg'):
            w = getattr(self, attr, None)
            if w is not None: w.setEnabled(False)
        for trio in self.sched_cbs:
            for cb in trio: cb.setEnabled(False)
        if hasattr(self, 'lbl_lock_banner'): self.lbl_lock_banner.setVisible(True)
    def closeEvent(self, event):
        if self.locked_mode:
            try: self._tick_timer.stop(); self.commit_pending_subject(); self.save_all(True)
            except Exception: pass
            UIREF['full_app'] = None
            if UIREF.get('lock_win') is not None and _qt_valid(UIREF['lock_win']): UIREF['parent'] = UIREF['lock_win']
            event.accept(); return
        if self.force_exited or self.closing_for_session or self.restart: event.accept(); return
        event.ignore(); self.minimize_to_tray()
    def changeEvent(self, event):
        if not self.locked_mode and event.type() == QtCore.QEvent.WindowStateChange and (self.windowState() & QtCore.Qt.WindowMinimized): QtCore.QTimer.singleShot(10, self.minimize_to_tray)
        super().changeEvent(event)
    def minimize_to_tray(self, silent=False):
        try: self.commit_pending_subject(); self.save_all(True)
        except Exception: pass
        self.hide()
        if not silent and not self._balloon_shown and self.tray:
            self._balloon_shown = True; self.tray.balloon('Riwaq', T('البرنامج صغّر بجانب الساعة — كليك يمين على الأيقونة للإغلاق (كودين).'))
    def restore_from_tray(self, view=None):
        self.showNormal(); self.raise_(); self.activateWindow()
        if view: self.show_view(view)
    def on_tray_action(self, act):
        if act == 'open': self.restore_from_tray()
        elif act == 'islamic': self.restore_from_tray('islamic')
        elif act == 'about': show_about_dialog(self if self.isVisible() else None)
        elif act == 'exit': self.request_exit()
    def request_exit(self):
        if self.locked_mode or self.in_exit_code: return
        self.restore_from_tray(); self.in_exit_code = True
        try:
            ok1 = show_code_challenge(self, new_secret_code(), 'كود الإغلاق الأول — 10 ثواني')
            ok2 = show_code_challenge(self, new_secret_code(), 'كود الإغلاق التاني — 10 ثواني') if ok1 else False
        finally: self.in_exit_code = False
        if ok1 and ok2: self.force_quit()
        else: show_msg('فات الكود أو غلط! لازم تكتب الكودين صح عشان البرنامج يقفل.', 'warning')
    def force_quit(self):
        self.force_exited = True
        try: self._tick_timer.stop(); self.commit_pending_subject(); self.save_all(True)
        finally: stop_alarm_sound(); stop_adhan_sound(); self.tray and self.tray.stop(); self.close(); QtWidgets.QApplication.instance().exit(0)
    def num(self, key):
        lo, hi = NUM_RANGES[key]
        try: x = int(self.w[key].value()) if key in self.w else int(self.s.get(key) or DEFAULTS[key])
        except Exception: x = DEFAULTS[key]
        return max(lo, min(hi, x))
    def clean(self, txt): s = (txt or '').strip(); return '' if s == NONE_LABEL else s
    def build_shell(self):
        central = QtWidgets.QWidget(); central.setObjectName('RootWin'); self.setCentralWidget(central)
        outer = QtWidgets.QVBoxLayout(central); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        hdr = QtWidgets.QFrame(); hdr.setObjectName('HeaderBar'); hdr.setFixedHeight(56)
        hl = QtWidgets.QHBoxLayout(hdr); hl.setContentsMargins(12, 6, 12, 6)
        tb = QtWidgets.QVBoxLayout(); tb.setSpacing(0); tb.addWidget(mk_lbl('%s %s' % (APP_NAME, APP_VERSION), N['Green'], 13, True))
        tb.addWidget(mk_lbl(T('النهارده: %s — وضع التركيز%s') % (dict(WEEKDAYS)[today_idx()], '   [SAFE]' if SAFE else ''), N['TextDim'], 8))
        hl.addLayout(tb); hl.addStretch(1); hl.addWidget(mk_btn('English' if LANG == 'ar' else 'العربية', self.toggle_lang, N['Cyan'], size=9, pad_y=5)); hl.addSpacing(10)
        self.lbl_live_clock = mk_lbl('', N['TextDim'], 12, True, mono=True); hl.addWidget(self.lbl_live_clock); outer.addWidget(hdr)
        sep = QtWidgets.QFrame(); sep.setFixedHeight(1); sep.setStyleSheet(f'background-color: {N["Line"]};'); outer.addWidget(sep)
        body = QtWidgets.QVBoxLayout(); body.setContentsMargins(0, 0, 0, 0); body.setSpacing(0)
        sb = QtWidgets.QFrame(); sb.setObjectName('SideBar'); sb.setFixedHeight(54); sbl = QtWidgets.QHBoxLayout(sb); sbl.setContentsMargins(10, 5, 10, 5); sbl.setSpacing(6); self.nav = {}
        for key, text in (('dash', 'الرئيسية'), ('settings', 'الإعدادات'), ('stats', 'الإحصائيات'), ('islamic', 'القسم الديني'), ('clock', 'المنبه')):
            b = QtWidgets.QPushButton('  ' + T(text).replace('&', '&&')); b.setObjectName('NavBtn'); b.setCursor(QtCore.Qt.PointingHandCursor)
            b.setIcon(nav_qicon(NAV_ICON[key], N['TextMain'])); b.setIconSize(QtCore.QSize(20, 20)); b.clicked.connect(lambda _=False, k=key: self.show_view(k))
            sbl.addWidget(b, 1); self.nav[key] = b
        self.btn_clock = self.nav['clock']; sbl.addStretch(1)
        mini = QtWidgets.QPushButton(T('إغلاق') if self.locked_mode else T('تصغير  🗕')); mini.setObjectName('NavBtn'); mini.setCursor(QtCore.Qt.PointingHandCursor)
        mini.setStyleSheet(f'color: {N["TextDim"]};'); mini.clicked.connect(lambda _=False: (self.close() if self.locked_mode else self.minimize_to_tray())); sbl.addWidget(mini)
        if not self.locked_mode:
            qb = QtWidgets.QPushButton(T('⏻ إغلاق نهائي')); qb.setObjectName('NavBtn'); qb.setCursor(QtCore.Qt.PointingHandCursor); qb.setStyleSheet(f'color: {N["Red"]};')
            qb.clicked.connect(lambda _=False: self.request_exit()); sbl.addWidget(qb)
        body.addWidget(sb)
        vsep = QtWidgets.QFrame(); vsep.setFixedHeight(1); vsep.setStyleSheet(f'background-color: {N["Line"]};'); body.addWidget(vsep)
        self.stack = QtWidgets.QStackedWidget(); body.addWidget(self.stack, 1); outer.addLayout(body, 1); self.w = {}

    def show_view(self, view, tab=None):
        self.stack.setCurrentIndex({'dash': 0, 'settings': 1, 'stats': 2, 'islamic': 3, 'clock': 4}[view])
        if view == 'settings' and tab is not None: self.set_tabs.setCurrentIndex(tab)
        self.cur_view = view
        for k, b in self.nav.items():
            act = (k == view); b.setProperty('active', 'true' if act else 'false'); b.setIcon(nav_qicon(NAV_ICON[k], N['Green'] if act else N['TextMain'])); b.style().unpolish(b); b.style().polish(b)
        if view == 'clock': self.refresh_alarms()
        elif view == 'settings': self.rebuild_syllabus_rows()
        elif view == 'dash': self.refresh_extra_cards()
        elif view == 'islamic': self.islamic.refresh_fard_ui()
        elif view == 'stats': QtCore.QTimer.singleShot(30, self.refresh_stats)

    def toggle_lang(self): set_pref(Lang='en' if LANG == 'ar' else 'ar'); QtCore.QTimer.singleShot(60, self.restart_ui)

    def open_phone_pairing(self):
        if self.locked_mode: return
        dlg = PairingDialog(self, APP_DIR)
        if dlg.exec() == QtWidgets.QDialog.Accepted and dlg.pairing and PHONE_BRIDGE is not None:
            PHONE_BRIDGE.configure(dlg.pairing)
            show_msg('✔ تم حفظ الربط. امسح رمز QR من تطبيق Riwaq على الهاتف.\nالكمبيوتر هو مصدر الإعدادات، والربط الخارجي يحتاج خادم relay شغال.')
    def _handle_phone_request(self, msg):
        if self.locked_mode:
            show_msg('وصل طلب طوارئ من الهاتف؛ افتح التطبيق الكامل على الكمبيوتر للتأكيد.')
            return
        if ask_yes_no('الهاتف يطلب بدء وضع الامتحانات الطارئ. الكمبيوتر هو صاحب القرار.\nهل تفتح إعداد وضع الطوارئ الآن؟'):
            self.open_emg_setup()

    def build_dash(self):
        page = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(page); lay.setContentsMargins(14, 14, 14, 14); lay.setSpacing(10)
        self.lbl_lock_banner = mk_lbl('🔒 وضع القفل شغّال — الإعدادات الحساسة وبدء الجلسات مقفولة مؤقتاً لحماية تركيزك', N['Orange'], 10, True, QtCore.Qt.AlignCenter, wrap=True)
        self.lbl_lock_banner.setVisible(self.locked_mode); lay.addWidget(self.lbl_lock_banner)
        ring_card, ring_lay = mk_card(N['Green']); self.cv_dash_ring = RingWidget(112); ring_lay.addWidget(self.cv_dash_ring, alignment=QtCore.Qt.AlignCenter); lay.addWidget(ring_card)
        info_card, info_lay = mk_card(N['Cyan']); self.lbl_today = mk_lbl('', N['TextMain'], 12, True); self.lbl_stats = mk_lbl('', N['Green'], 11, True); self.lbl_dist = mk_lbl('', N['Orange'], 10); self.lbl_suggest = mk_lbl('', N['Cyan'], 10, True, wrap=True)
        for x in (self.lbl_today, self.lbl_stats, self.lbl_dist, self.lbl_suggest): info_lay.addWidget(x)
        lay.addWidget(info_card)
        tools = QtWidgets.QHBoxLayout(); tools.setSpacing(8)
        tools.addWidget(mk_btn('💡 نصايح المذاكرة', lambda: show_tips_dialog(self), N['Purple'], size=9, pad_y=6), 1)
        tools.addWidget(mk_btn('🎧 الموسيقى والأصوات', lambda: show_music_dialog(self), N['Cyan'], size=9, pad_y=6), 1)
        tools.addWidget(mk_btn('📱 ربط الهاتف', self.open_phone_pairing, N['Pink'], size=9, pad_y=6), 1)
        tools.addWidget(mk_btn('ℹ عن البرنامج', lambda: show_about_dialog(self), N['Green'], size=9, pad_y=6), 1); lay.addLayout(tools)
        self.build_emg_card(lay)
        st_card, st_lay = mk_card(N['Purple']); st_lay.addWidget(mk_lbl('▶ ابدأ جلسة مذاكرة', N['TextMain'], 13, True)); self.period_cbs = []
        for title, sv, mv, color in (('الفترة 1', 'Sub1', 'SessMin', N['Green']), ('الفترة 2', 'Sub2', 'Min2', N['Cyan']), ('الفترة 3 (اختياري)', 'Sub3', 'Min3', N['Purple'])):
            rw = QtWidgets.QFrame(); rw.setObjectName('RowCard'); rl = QtWidgets.QHBoxLayout(rw); rl.setContentsMargins(0, 6, 10, 6); rl.setSpacing(8)
            bar = QtWidgets.QFrame(); bar.setFixedWidth(5); bar.setStyleSheet(f'background-color: {color}; border-radius: 2px;'); rl.addWidget(bar)
            tl = mk_lbl(title, color, 10, True); tl.setFixedWidth(130); rl.addWidget(tl); cb = mk_combo([], min_w=160); sp = mk_spin(DEFAULTS['StudyMin'], 1, 300, 1, 70)
            cb.currentTextChanged.connect(lambda _='', k=sv: self.on_change()); sp.valueChanged.connect(lambda _=0: self.on_change())
            self.w[sv] = cb; self.w[mv] = sp; self.period_cbs.append(cb); rl.addWidget(cb, 1); rl.addWidget(mk_lbl('المدة (د):', N['TextDim'], 9)); rl.addWidget(sp); st_lay.addWidget(rw)
        self.cb_sub = self.period_cbs[0]; self.cb_sub.currentTextChanged.connect(lambda _='': self.on_sub_pick())
        self.w['Sub2'].currentTextChanged.connect(lambda _='': self.on_period_pick('Sub2', 'Min2')); self.w['Sub3'].currentTextChanged.connect(lambda _='': self.on_period_pick('Sub3', 'Min3'))
        st_lay.addWidget(mk_lbl('فترة 1 ← بريك قصير ← فترة 2 ← بريك طويل ← فترة 3', N['TextDim'], 9, align=QtCore.Qt.AlignCenter))
        self.build_exam_option(st_lay)
        self.btn_start = mk_btn('▶  ابدأ الجلسة', lambda: self.on_start(), N['BgDark'], N['Green'], size=13, pad_y=11)
        self.btn_start.setStyleSheet(f"QPushButton {{ background-color: {N['Green']}; color: {N['BgDark']}; border: none; border-radius: 12px; padding: 11px 16px; font-weight: bold; font-size: 13pt; }} QPushButton:hover {{ background-color: {N['Cyan']}; }}")
        st_lay.addWidget(self.btn_start); self.lbl_sum = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter); st_lay.addWidget(self.lbl_sum); lay.addWidget(st_card)
        self.quick_lay = QtWidgets.QHBoxLayout(); self.quick_lay.setSpacing(8); lay.addLayout(self.quick_lay)
        self.build_extra_cards(lay)
        sc_card, sc_lay = mk_card(N['Cyan']); top2 = QtWidgets.QHBoxLayout(); top2.addWidget(mk_lbl('📚 الجدول الدراسي الأسبوعي', N['TextMain'], 12, True)); top2.addStretch(1)
        top2.addWidget(mk_btn('✏ تعديل', lambda: self.show_view('settings', 1), N['Cyan'], size=9, pad_y=4)); sc_lay.addLayout(top2)
        tbl = QtWidgets.QGridLayout(); tbl.setSpacing(4)
        for c in range(4): tbl.setColumnStretch(c, 1)
        for c, (t, col) in enumerate((('اليوم', N['Green']), ('المادة 1', N['Cyan']), ('المادة 2', N['Purple']), ('المادة 3', N['Pink']))):
            h = mk_lbl(t, col, 10, True, QtCore.Qt.AlignCenter); h.setStyleSheet(f'background-color: {N["BgInput"]}; color: {col}; border-radius: 7px; padding: 6px;'); tbl.addWidget(h, 0, c)
        self.grid_rows = []
        for i in range(7):
            cells = [mk_lbl('', None, 10, i == 0, QtCore.Qt.AlignCenter) for _ in range(4)]
            for c, w in enumerate(cells): tbl.addWidget(w, i + 1, c)
            self.grid_rows.append(cells)
        sc_lay.addLayout(tbl); lay.addWidget(sc_card); lay.addStretch(1); self.stack.addWidget(_scroll_wrap(page))

    def build_settings(self):
        cont = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(cont); lay.setContentsMargins(12, 10, 12, 10); lay.setSpacing(8)
        bar = QtWidgets.QHBoxLayout()
        bar.addWidget(mk_btn('→ رجوع', lambda: (self.commit_pending_subject(), self.save_all(True), self.refresh_dash(), self.show_view('dash')), N['Cyan'], size=9, pad_y=5))
        bar.addWidget(mk_btn('💾 حفظ', self.manual_save, N['Green'], size=9, pad_y=5)); bar.addStretch(1)
        self.lbl_status = mk_lbl('حفظ تلقائي ✔', N['Green'], 9, True); bar.addWidget(self.lbl_status); lay.addLayout(bar)
        self.set_tabs = SideTabs(cont, sidebar_w=192); lay.addWidget(self.set_tabs, 1)
        def mk(title, widget): self.set_tabs.addTab(widget, tab_text(title))

        p = QtWidgets.QWidget(); pl = QtWidgets.QVBoxLayout(p); pl.setContentsMargins(14, 12, 14, 12); pl.setSpacing(8); g = QtWidgets.QGridLayout(); g.setSpacing(8)
        def add_sp(key, lo, hi, step=1): sp = mk_spin(DEFAULTS[key], lo, hi, step, 85); sp.valueChanged.connect(lambda _=0: self.on_change()); self.w[key] = sp; return sp
        _gr = [0]
        def g_pair(text, widget): g.addWidget(mk_lbl(text, None, 10, wrap=True), _gr[0], 0); g.addWidget(widget, _gr[0], 1); _gr[0] += 1
        for text, k, lo, hi, st in (('مدة الجلسة الافتراضية (د)', 'StudyMin', 1, 300, 5), ('بريك قصير', 'BreakMin', 1, 120, 1), ('بريك طويل', 'LongBreakMin', 1, 180, 5), ('كل كام جلسة', 'LongBreakEvery', 1, 12, 1), ('هدف اليوم (ساعات)', 'DailyGoal', 1, 24, 1), ('نت البريك (ميجا)', 'BreakDataMB', 0, 100000, 50)):
            g_pair(text, add_sp(k, lo, hi, st))
        self.chk_autostart = QtWidgets.QCheckBox(T('تشغيل تلقائي مع بدء الويندوز')); self.chk_autostart.setStyleSheet(f'color: {N["Green"]};')
        self.chk_autostart.stateChanged.connect(lambda _=0: None if self.suppress else (sync_autostart(self.chk_autostart.isChecked()), self.save_all(True)))
        g.addWidget(self.chk_autostart, _gr[0], 0, 1, 2); pl.addLayout(g)
        self.lbl_sum2 = mk_lbl('', N['Cyan'], 10, True); pl.addWidget(self.lbl_sum2)
        cb_br = mk_combo(self.browsers, min_w=160); cb_br.currentTextChanged.connect(lambda _='': self.on_change()); self.w['Browser'] = cb_br
        br_row = QtWidgets.QHBoxLayout(); br_row.addWidget(mk_lbl('المتصفح', None, 10)); br_row.addWidget(cb_br); br_row.addStretch(1); pl.addLayout(br_row)
        pl.addWidget(mk_lbl('رابط المنصة (كل صفحاتها ومشغلات الفيديو جواها مسموحة تلقائيًا)', None, 10, wrap=True))
        e_url = mk_ent(''); e_url.textChanged.connect(lambda _='': self.on_change()); self.w['StudyUrl'] = e_url; pl.addWidget(e_url)
        ai_row = QtWidgets.QHBoxLayout(); cb_ai = mk_combo(list(AI_PRESETS) + [CUSTOM_AI_LABEL], min_w=150); self.ai_ent = mk_ent('', min_w=150)
        cb_ai.currentTextChanged.connect(lambda txt: (self.ai_ent.setEnabled(txt == CUSTOM_AI_LABEL), self.on_change())); self.ai_ent.textChanged.connect(lambda _='': self.on_change())
        self.w['AiChoice'] = cb_ai; self.w['AiCustomUrl'] = self.ai_ent; ai_row.addWidget(mk_lbl('الذكاء الاصطناعي', None, 10)); ai_row.addWidget(cb_ai, 1); pl.addLayout(ai_row)
        ai_row2 = QtWidgets.QHBoxLayout(); ai_row2.addWidget(mk_lbl('رابط AI', None, 10)); ai_row2.addWidget(self.ai_ent, 1); pl.addLayout(ai_row2)
        pl.addWidget(mk_lbl('مواقع إضافية خارجية مسموحة (اختياري)', None, 10)); e_ext = mk_ent(''); e_ext.textChanged.connect(lambda _='': self.on_change()); self.w['ExtraSites'] = e_ext; pl.addWidget(e_ext)
        pl.addWidget(mk_lbl('✔ أي مشغّل فيديو جوه المنصة يشتغل تلقائيًا — وللإغلاق: كليك يمين بجانب الساعة (كودين فقط).', N['Green'], 9, True, wrap=True))
        self.btn_new_prof = mk_btn('🧹 ملف شخصي جديد لمتصفح المذاكرة', self.new_profile, N['Orange'], size=9, pad_y=6); pl.addWidget(self.btn_new_prof, alignment=QtCore.Qt.AlignLeading); pl.addStretch(1); mk('  الجلسة  ', _scroll_wrap(p))

        ps = QtWidgets.QWidget(); psl = QtWidgets.QVBoxLayout(ps); psl.setContentsMargins(14, 12, 14, 12); sg = QtWidgets.QGridLayout(); sg.setSpacing(8)
        for c in range(4): sg.setColumnStretch(c, 1)
        for c, (t, col) in enumerate((('اليوم', N['TextDim']), ('م1', N['Cyan']), ('م2 (اختياري)', N['Purple']), ('م3 (اختياري)', N['Pink']))): sg.addWidget(mk_lbl(t, col, 9, True, QtCore.Qt.AlignCenter), 0, c)
        self.sched_cbs = []
        for i, (_di, nm) in enumerate(WEEKDAYS):
            sg.addWidget(mk_lbl(nm, None, 10, True, QtCore.Qt.AlignCenter), i + 1, 0); c1, c2, c3 = mk_combo([], editable=True), mk_combo([], editable=True), mk_combo([], editable=True)
            c1.currentTextChanged.connect(lambda _='': self.on_sched()); c2.currentTextChanged.connect(lambda _='': self.on_sched()); c3.currentTextChanged.connect(lambda _='': self.on_sched())
            sg.addWidget(c1, i + 1, 1); sg.addWidget(c2, i + 1, 2); sg.addWidget(c3, i + 1, 3); self.sched_cbs.append((c1, c2, c3))
        psl.addLayout(sg); psl.addStretch(1); mk('  الجدول  ', _scroll_wrap(ps))

        pm = QtWidgets.QWidget(); pml = QtWidgets.QHBoxLayout(pm); pml.setContentsMargins(12, 12, 12, 12); pml.setSpacing(12)
        left = QtWidgets.QVBoxLayout(); left.addWidget(mk_lbl('المواد المسجلة', N['Green'], 10, True)); self.sub_list = QtWidgets.QListWidget(); self.sub_list.setFixedWidth(145)
        self.sub_list.currentRowChanged.connect(self.on_sub_select); left.addWidget(self.sub_list, 1); self.btn_sub_del = mk_btn('حذف', self.sub_del, N['Red'], size=9, pad_y=5); left.addWidget(self.btn_sub_del); pml.addLayout(left)
        right = QtWidgets.QVBoxLayout(); right.setSpacing(6); self.sub_name, self.sub_url, self.sub_review_url, self.sub_min = mk_ent(''), mk_ent('', N['Cyan']), mk_ent('', N['Purple']), mk_spin(DEFAULTS['StudyMin'], 1, 300, 5, 85)
        for lb, wid in (('اسم المادة', self.sub_name), ('رابط البلاي ليست (اختياري)', self.sub_url), ('رابط فيديو المراجعة (اختياري)', self.sub_review_url)): right.addWidget(mk_lbl(lb, None, 10)); right.addWidget(wid)
        right.addWidget(mk_lbl('اسم الفيديو لازم يحتوي اسم المادة أو كلمة مراجعة أو اسم صف دراسي.', N['TextDim'], 9, wrap=True))
        right.addWidget(mk_lbl('مدة الجلسة (د)', None, 10)); right.addWidget(self.sub_min, alignment=QtCore.Qt.AlignLeading)
        rb = QtWidgets.QHBoxLayout(); self.btn_sub_add = mk_btn('+ إضافة', self.sub_add, N['Green'], size=9, pad_y=5); rb.addWidget(self.btn_sub_add); rb.addWidget(mk_btn('▶ معاينة البلاي ليست', self.sub_preview, N['Cyan'], size=9, pad_y=5)); rb.addWidget(mk_btn('▶ معاينة فيديو المراجعة', self.review_preview, N['Purple'], size=9, pad_y=5)); rb.addStretch(1); right.addLayout(rb)
        self.sub_info = mk_lbl('', N['TextDim'], 9); right.addWidget(self.sub_info); self.sub_videos = QtWidgets.QListWidget(); right.addWidget(self.sub_videos, 1); pml.addLayout(right, 1); mk('  المواد  ', pm)

        pa = QtWidgets.QWidget(); pal = QtWidgets.QVBoxLayout(pa); pal.setContentsMargins(14, 12, 14, 12); pal.setSpacing(8)
        pal.addWidget(mk_lbl('البرامج دي مش هتتقفل:', None, 10)); self.app_list = QtWidgets.QListWidget(); pal.addWidget(self.app_list, 1)
        ab = QtWidgets.QHBoxLayout(); self.btn_app_add = mk_btn('+ إضافة .exe', self.app_add, N['Green'], size=9, pad_y=6); self.btn_app_del = mk_btn('حذف', self.app_del, N['Red'], size=9, pad_y=6); ab.addWidget(self.btn_app_add); ab.addWidget(self.btn_app_del); ab.addStretch(1); pal.addLayout(ab); mk('  برامج  ', pa)

        plk = QtWidgets.QWidget(); plkl = QtWidgets.QVBoxLayout(plk); plkl.setContentsMargins(16, 16, 16, 16); plkl.setSpacing(10)
        plkl.addWidget(mk_lbl('اللغة / Language', None, 10, True)); self.cb_lang = mk_combo(['العربية', 'English'], min_w=200); self.cb_lang.setCurrentText('English' if LANG == 'en' else 'العربية'); self.cb_lang.activated.connect(lambda _=0: self.on_look_change()); plkl.addWidget(self.cb_lang, alignment=QtCore.Qt.AlignLeading)
        plkl.addWidget(mk_lbl('المظهر', None, 10, True)); self.cb_theme = mk_combo([T('داكن'), T('فاتح'), T('تلقائي (حسب الوقت)')], min_w=200); self.cb_theme.setCurrentText({'dark': T('داكن'), 'light': T('فاتح'), 'auto': T('تلقائي (حسب الوقت)')}[PREF_THEME]); self.cb_theme.activated.connect(lambda _=0: self.on_look_change()); plkl.addWidget(self.cb_theme, alignment=QtCore.Qt.AlignLeading)
        plkl.addWidget(mk_lbl('خلفية رِواق', None, 10, True))
        self.cb_bg_style = mk_combo(['Aurora • الشفق','Ocean • المحيط','Sunset • الغروب','Forest • الغابة','Illustration • رسومات','Photo • صورة من الجهاز'], min_w=250)
        bg_labels = {'aurora':'Aurora • الشفق','ocean':'Ocean • المحيط','sunset':'Sunset • الغروب','forest':'Forest • الغابة','illustration':'Illustration • رسومات','photo':'Photo • صورة من الجهاز'}
        self.cb_bg_style.setCurrentText(bg_labels.get(BG_STYLE, bg_labels['aurora']))
        self.cb_bg_style.activated.connect(lambda _=0: self.on_bg_style_change())
        plkl.addWidget(self.cb_bg_style, alignment=QtCore.Qt.AlignLeading)
        plkl.addWidget(mk_lbl('بطاقات شفافة بحواف مضيئة، وخلفيات قابلة للاختيار. للصور اختر ملفًا من جهازك.', N['TextDim'], 9, wrap=True))
        plkl.addWidget(mk_lbl('التغيير بيتطبق فورًا (البرنامج بيعيد فتح الواجهة).', N['TextDim'], 9, wrap=True))
        sep_bk = QtWidgets.QFrame(); sep_bk.setFixedHeight(1); sep_bk.setStyleSheet(f'background-color: {N["Line"]};'); plkl.addWidget(sep_bk)
        plkl.addWidget(mk_lbl('النسخ الاحتياطي ونقل الإعدادات لجهاز تاني', N['Cyan'], 10, True))
        plkl.addWidget(mk_lbl('احفظ كل إعداداتك وجدولك وموادك ومنبهاتك في ملف واحد، أو استورد ملف من جهاز تاني.', N['TextDim'], 9, wrap=True))
        bkr = QtWidgets.QHBoxLayout()
        bkr.addWidget(mk_btn('📤 تصدير الإعدادات (ملف)', self.export_settings_ui, N['Green'], size=9, pad_y=6))
        self.btn_import_cfg = mk_btn('📥 استيراد الإعدادات (ملف)', self.import_settings_ui, N['Orange'], size=9, pad_y=6)
        bkr.addWidget(self.btn_import_cfg); bkr.addStretch(1); plkl.addLayout(bkr)
        plkl.addStretch(1); mk('  المظهر واللغة  ', plk)

        self.build_extra_settings(mk); self.refresh_sub_list(); self.refresh_app_list(); self.stack.addWidget(cont)

    def build_stats(self):
        cont = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(cont); lay.setContentsMargins(12, 10, 12, 10); lay.setSpacing(8)
        bar = QtWidgets.QHBoxLayout(); bar.addWidget(mk_btn('→ رجوع', lambda: self.show_view('dash'), N['Cyan'], size=9, pad_y=5)); bar.addWidget(mk_lbl('📊 ' + T('الإحصائيات'), N['Purple'], 12, True)); bar.addStretch(1)
        bar.addWidget(mk_btn('📄 التقرير الأسبوعي', self.show_weekly_report, N['Purple'], size=9, pad_y=5)); bar.addWidget(mk_btn('🧾 تقرير PDF', self.save_pdf_report, N['Green'], size=9, pad_y=5)); bar.addSpacing(8); bar.addWidget(mk_lbl('آخر (أيام):', None, 9))
        self.cb_stat_days = mk_combo(['7', '14', '30'], min_w=70); self.cb_stat_days.currentTextChanged.connect(lambda _='': self.refresh_stats()); bar.addWidget(self.cb_stat_days); lay.addLayout(bar)
        inner = QtWidgets.QWidget(); il = QtWidgets.QVBoxLayout(inner); il.setContentsMargins(2, 2, 2, 2); il.setSpacing(8)
        c1, l1 = mk_card(N['Green']); l1.addWidget(mk_lbl('🎯 تقدم اليوم', N['Green'], 10, True)); self.cv_ring = RingWidget(132); l1.addWidget(self.cv_ring, alignment=QtCore.Qt.AlignCenter); self.lbl_ring = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter); l1.addWidget(self.lbl_ring); il.addWidget(c1)
        c2, l2 = mk_card(N['Cyan']); l2.addWidget(mk_lbl('⏱ وقت المذاكرة يوميًا', N['Cyan'], 10, True)); self.cv_days = BarChartWidget('Cyan', lambda h: fmt_dur(h * 60.0, True)); l2.addWidget(self.cv_days); il.addWidget(c2)
        c_emg, l_emg = mk_card(N['Red']); l_emg.addWidget(mk_lbl('🔓 وقت الفتح في الوضع الطارئ يوميًا', N['Red'], 10, True)); self.cv_emg_open = BarChartWidget('Red', lambda h: fmt_dur(h * 60.0, True)); l_emg.addWidget(self.cv_emg_open); il.addWidget(c_emg)
        c3, l3 = mk_card(N['Purple']); l3.addWidget(mk_lbl('📚 المذاكرة حسب المادة', N['Purple'], 10, True)); self.cv_subj = HBarChartWidget('Purple', lambda h: fmt_dur(h * 60.0, True)); l3.addWidget(self.cv_subj); il.addWidget(c3)
        c4, l4 = mk_card(N['Orange']); l4.addWidget(mk_lbl('⚠ محاولات التشتت يوميًا (عدد المرات)', N['Orange'], 10, True)); self.cv_dist = BarChartWidget('Orange', '%d'); l4.addWidget(self.cv_dist); il.addWidget(c4)
        c5, l5 = mk_card(N['Green']); l5.addWidget(mk_lbl('🕘 أكتر ساعات بتذاكر فيها', N['Green'], 10, True)); self.cv_hours = BarChartWidget('Green', lambda h: fmt_dur(h * 60.0, True)); self.cv_hours.show_vals = False; l5.addWidget(self.cv_hours)
        self.lbl_best_hours = mk_lbl('', N['Cyan'], 10, True, wrap=True); l5.addWidget(self.lbl_best_hours); il.addWidget(c5)
        lay.addWidget(_scroll_wrap(inner), 1); self.stack.addWidget(cont)

    def build_islamic(self):
        cont = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(cont); lay.setContentsMargins(12, 8, 12, 10); lay.setSpacing(6)
        bar = QtWidgets.QHBoxLayout(); bar.addWidget(mk_btn('→ رجوع', lambda: self.show_view('dash'), N['Cyan'], size=9, pad_y=5)); bar.addWidget(mk_lbl('🕌 القسم الديني', N['Green'], 12, True)); bar.addStretch(1); lay.addLayout(bar)
        self.islamic = IslamicSection(self); lay.addWidget(self.islamic, 1); self.stack.addWidget(cont)

    def build_clock(self):
        cont = QtWidgets.QWidget(); lay = QtWidgets.QVBoxLayout(cont); lay.setContentsMargins(12, 10, 12, 10); lay.setSpacing(8)
        bar = QtWidgets.QHBoxLayout(); bar.addWidget(mk_btn('→ رجوع', lambda: self.show_view('dash'), N['Cyan'], size=9, pad_y=5)); bar.addWidget(mk_lbl('المنبه والمؤقت (12 ساعة ص/م)', N['Orange'], 12, True)); bar.addStretch(1); lay.addLayout(bar)
        inner = QtWidgets.QWidget(); il = QtWidgets.QVBoxLayout(inner); il.setContentsMargins(2, 2, 2, 2); il.setSpacing(10)
        ca, cal = mk_card(N['Orange']); cal.addWidget(mk_lbl('⏰ المنبهات', N['Orange'], 11, True)); self.al_list = QtWidgets.QListWidget(); self.al_list.setMaximumHeight(120); cal.addWidget(self.al_list)
        ab = QtWidgets.QHBoxLayout(); ab.addWidget(mk_btn('تفعيل/إيقاف', self.al_toggle, N['Green'], size=9, pad_y=5)); ab.addWidget(mk_btn('حذف', self.al_del, N['Red'], size=9, pad_y=5)); ab.addStretch(1); cal.addLayout(ab)
        r = QtWidgets.QHBoxLayout(); _n1 = dtm.datetime.now() + dtm.timedelta(minutes=1); self.al_h, self.al_m = mk_spin(_n1.hour % 12 or 12, 1, 12, 1, 60), mk_spin(_n1.minute, 0, 59, 1, 60); self.al_ap, self.al_mode = mk_combo(['ص', 'م'], min_w=60), mk_combo(['مرة واحدة', 'يوميًا', 'أيام محددة'], min_w=120); self.al_ap.setCurrentText('ص' if _n1.hour < 12 else 'م')
        r.addWidget(mk_lbl('س', None, 9)); r.addWidget(self.al_h); r.addWidget(mk_lbl('د', None, 9)); r.addWidget(self.al_m); r.addWidget(self.al_ap); r.addWidget(self.al_mode); r.addStretch(1); cal.addLayout(r)
        self.al_label = mk_ent('منبه المذاكرة'); cal.addWidget(self.al_label); dr = QtWidgets.QGridLayout(); dr.setSpacing(4); self.al_days = {}
        for idx_d, (di, nm) in enumerate(WEEKDAYS): cb = QtWidgets.QCheckBox(nm); cb.setFont(QtGui.QFont(FONT, 8)); self.al_days[di] = cb; dr.addWidget(cb, idx_d // 4, idx_d % 4)
        cal.addLayout(dr); rw_ab = QtWidgets.QHBoxLayout(); rw_ab.addWidget(mk_btn('+ إضافة منبه', self.al_add, N['Orange'], size=10, pad_y=7), 1); rw_ab.addWidget(mk_btn('🔊 تجربة المنبه', self.al_test, N['Cyan'], size=10, pad_y=7)); cal.addLayout(rw_ab); il.addWidget(ca)
        ct, ctl = mk_card(N['Cyan']); ctl.addWidget(mk_lbl('⏱ مؤقت', N['Cyan'], 11, True, QtCore.Qt.AlignCenter)); self.lbl_timer = mk_lbl('00:25:00', N['Green'], 28, True, QtCore.Qt.AlignCenter, mono=True); ctl.addWidget(self.lbl_timer)
        pr = QtWidgets.QHBoxLayout(); pr.addStretch(1)
        for m in (5, 15, 25, 45, 60): pr.addWidget(mk_btn('%d%s' % (m, T('د')), lambda _=False, m=m: self.timer_preset(m), N['Cyan'], size=8, pad_y=4))
        pr.addStretch(1); ctl.addLayout(pr)
        cr = QtWidgets.QHBoxLayout(); cr.addStretch(1); sp_tm, sp_ts = mk_spin(DEFAULTS['TimerMin'], 0, 300, 1, 75), mk_spin(DEFAULTS['TimerSec'], 0, 59, 5, 65)
        sp_tm.valueChanged.connect(lambda _=0: self.on_change()); sp_ts.valueChanged.connect(lambda _=0: self.on_change()); self.w['TimerMin'] = sp_tm; self.w['TimerSec'] = sp_ts
        cr.addWidget(sp_tm); cr.addWidget(mk_lbl('د', None, 9)); cr.addWidget(sp_ts); cr.addWidget(mk_lbl('ث', None, 9)); cr.addWidget(mk_btn('ضبط', self.timer_set, N['Cyan'], size=9, pad_y=4)); cr.addStretch(1); ctl.addLayout(cr)
        ctl.addWidget(mk_btn('▶  ابدأ', self.timer_start, N['Green'], N['BgToday'], size=11, pad_y=8))
        br = QtWidgets.QHBoxLayout(); br.addWidget(mk_btn('⏸', lambda: self.ind.update(Running=False), N['Orange'], size=10, pad_y=6), 1); br.addWidget(mk_btn('↺', self.timer_reset, N['Red'], size=10, pad_y=6), 1)
        ctl.addLayout(br); il.addWidget(ct); il.addStretch(1); lay.addWidget(_scroll_wrap(inner), 1); self.stack.addWidget(cont)

    def populate_combos(self):
        was = self.suppress; self.suppress = True
        try:
            names = [s['Name'] for s in self.subjects]
            for cb, items in ((self.period_cbs[0], names), (self.period_cbs[1], names), (self.period_cbs[2], [NONE_LABEL] + names)):
                cur = cb.currentText(); cb.clear(); cb.addItems(items)
                if cur in items: cb.setCurrentText(cur)
            for trio in self.sched_cbs:
                for cb in trio:
                    cur = cb.currentText(); cb.clear(); cb.addItems([NONE_LABEL] + names)
                    if cur: cb.setCurrentText(cur)
        finally: self.suppress = was
    def load_schedule_ui(self):
        was = self.suppress; self.suppress = True
        try:
            for trio, row in zip(self.sched_cbs, self.sched):
                for cb, key in zip(trio, ('Sub1', 'Sub2', 'Sub3')): cb.setCurrentText(row.get(key) or NONE_LABEL)
        finally: self.suppress = was
    def sync_dash(self):
        was = self.suppress; self.suppress = True
        try:
            r = next((x for x in self.sched if x['DayIndex'] == today_idx()), dict(Sub1='', Sub2='', Sub3='')); names = [s['Name'] for s in self.subjects]
            cand = r['Sub1'] or r['Sub2'] or self.s.get('LastSubject') or ''; self.w['Sub1'].setCurrentText(cand if cand in names else (names[0] if names else ''))
            second = r['Sub2'] if r['Sub1'] and r['Sub2'] in names else (self.s.get('LastSubject2') or '')
            if second not in names: second = next((n for n in names if n != self.w['Sub1'].currentText()), names[0] if names else '')
            self.w['Sub2'].setCurrentText(second); s3 = (r.get('Sub3') if r.get('Sub3') in names else self.s.get('LastSubject3')) or NONE_LABEL; self.w['Sub3'].setCurrentText(s3 if s3 in names else NONE_LABEL)
        finally: self.suppress = was
    def refresh_dash(self):
        ti = today_idx()
        for i, (cells, r) in enumerate(zip(self.grid_rows, self.sched)):
            today = r['DayIndex'] == ti; bg = N['BgToday'] if today else (N['BgPanel'] if i % 2 == 0 else N['BgRowAlt'])
            ts = [r.get(k) if r.get(k) and r.get(k) != NONE_LABEL else '—' for k in ('Sub1', 'Sub2', 'Sub3')]
            cells[0].setText((T('◀ %s (اليوم)') % r['DayName']) if today else r['DayName'])
            for cell, t in zip(cells[1:], ts): cell.setText(t)
            cols = [N['Green'] if today else N['TextMain']] + [N['TextDim'] if t == '—' else (N['Green'] if today else c) for t, c in zip(ts, (N['Cyan'], N['TextMain'], N['TextMain']))]
            for cell, col in zip(cells, cols): cell.setStyleSheet(f'background-color: {bg}; color: {col}; border-radius: 7px; padding: 6px;')
        goal = self.num('DailyGoal'); tm = get_today_minutes()
        self.cv_dash_ring.set_data(min(100.0, tm / (goal * 60.0) * 100.0) if goal else 0.0, '%s / %d %s' % (fmt_dur(tm, True), goal, T('ساعة')))
        self.lbl_today.setText(T('📅 النهارده: %s') % today_full_str()); self.lbl_stats.setText(T('🔥 سلسلة: %d يوم') % get_streak() + '   |   ' + T('جلسات النهارده: %d') % get_today_cycles() + '   |   ⏱ ' + fmt_dur(get_today_minutes()))
        self.lbl_dist.setText(T('محاولات التشتت النهارده: %d') % get_today_distracts()); self.lbl_suggest.setText(suggest_text(self.subjects)); self.refresh_extra_cards(); self._clear_lay(self.quick_lay)
        r = next((x for x in self.sched if x['DayIndex'] == ti), None)
        for nm in ([r['Sub1'], r['Sub2'], r.get('Sub3')] if r else []):
            s = next((x for x in self.subjects if x['Name'] == nm), None) if nm else None
            if s:
                m = s.get('Min') or DEFAULTS['StudyMin']
                bt_q = mk_btn('▶ %s · %d %s' % (nm, m, T('د')), lambda _=False, nm=nm, m=m: self.on_start(nm, m), N['Cyan'], size=9, pad_y=6)
                bt_q.setEnabled(not self.locked_mode); self.quick_lay.addWidget(bt_q, 1)
    def update_sum(self): t = T('بريك بعد الجلسة: %d د  •  الجلسة الافتراضية: %d د') % (self.num('BreakMin'), self.num('StudyMin')); self.lbl_sum.setText(t); self.lbl_sum2.setText(t)
    def update_start_text(self): n = self.clean(self.w['Sub1'].currentText()); self.btn_start.setText((T('▶  ابدأ  (%s)') % n) if n else T('▶  ابدأ الجلسة'))
    def on_change(self):
        if not self.suppress: self.update_sum(); self.update_start_text(); self._save_timer.start(900)
    def on_sched(self):
        if not self.suppress:
            self.sched = [dict(DayIndex=di, DayName=nm, Sub1=self.clean(c1.currentText()), Sub2=self.clean(c2.currentText()), Sub3=self.clean(c3.currentText())) for (di, nm), (c1, c2, c3) in zip(WEEKDAYS, self.sched_cbs)]
            self.sync_dash(); self.refresh_dash(); self.update_start_text(); self.on_change()
    def save_all(self, force=False):
        if not getattr(self, '_ready', False) or (self.suppress and not force): return True
        baseline = getattr(self, '_manual_baseline', {'settings': dict(self.s), 'schedule': [], 'extras': li_get()})
        try: self.save_li_extras()
        except Exception: pass
        self.sched = [dict(DayIndex=di, DayName=nm, Sub1=self.clean(c1.currentText()), Sub2=self.clean(c2.currentText()), Sub3=self.clean(c3.currentText())) for (di, nm), (c1, c2, c3) in zip(WEEKDAYS, self.sched_cbs)]
        old_extras = baseline.get('extras') or {}
        new_extras = li_get()
        ok1 = save_json(self.sched, SCHEDULE_FILE); cfg = dict(load_json(SETTINGS_FILE, {}) or {})
        cfg.update({k: self.num(k) for k in DEFAULTS})
        cfg.update(Browser=self.w['Browser'].currentText(), StudyUrl=self.w['StudyUrl'].text(), AiChoice=self.w['AiChoice'].currentText(), AiCustomUrl=self.w['AiCustomUrl'].text(),
                   ExtraSites=self.w['ExtraSites'].text(), Apps=list(self.apps), Subjects=list(self.subjects), LastSubject=self.w['Sub1'].currentText(), LastSubject2=self.w['Sub2'].currentText(),
                   LastSubject3=self.w['Sub3'].currentText(), Min1=self.w['SessMin'].value(), Min2=self.w['Min2'].value(), Min3=self.w['Min3'].value(), AutoStart=bool(self.chk_autostart.isChecked()))
        ok = save_json(cfg, SETTINGS_FILE) and ok1
        if ok:
            names = {'StudyMin': 'مدة الجلسة الافتراضية', 'BreakMin': 'مدة البريك القصير', 'LongBreakMin': 'مدة البريك الطويل', 'LongBreakEvery': 'عدد الجلسات قبل البريك الطويل', 'DailyGoal': 'هدف اليوم', 'BreakDataMB': 'حد بيانات البريك', 'TimerMin': 'دقائق المؤقت', 'TimerSec': 'ثواني المؤقت', 'Browser': 'المتصفح', 'StudyUrl': 'رابط منصة الدراسة', 'AiChoice': 'مساعد الذكاء الاصطناعي', 'AiCustomUrl': 'رابط مساعد الذكاء الاصطناعي', 'ExtraSites': 'المواقع المسموحة', 'Apps': 'قائمة البرامج المستثناة', 'Subjects': 'المواد وبلاي ليستاتها', 'LastSubject': 'المادة المختارة', 'LastSubject2': 'المادة الثانية', 'LastSubject3': 'المادة الثالثة', 'Min1': 'مدة الفترة الأولى', 'Min2': 'مدة الفترة الثانية', 'Min3': 'مدة الفترة الثالثة', 'AutoStart': 'التشغيل مع ويندوز'}
            defaults = dict(DEFAULTS, Apps=[], Subjects=[], LastSubject='', LastSubject2='', LastSubject3='', Min1=DEFAULTS['StudyMin'], Min2=DEFAULTS['StudyMin'], Min3=DEFAULTS['StudyMin'], AutoStart=False)
            base_cfg = baseline.get('settings') or {}
            for key, value in cfg.items():
                if value != base_cfg.get(key, defaults.get(key, value)):
                    self._changes_since_manual_save.add(T(names.get(key, 'إعدادات البرنامج')))
            if self.sched != baseline.get('schedule', []): self._changes_since_manual_save.add(T('الجدول الدراسي'))
            extra_names = {'NotifyOn': 'إشعارات المذاكرة', 'NotifyTimes': 'مواعيد الإشعار', 'PrayerAuto': 'إعدادات الصلاة', 'PrayerMin': 'مدة الصلاة', 'ReopenApps': 'استعادة البرامج', 'ReopenSkip': 'استثناءات استعادة البرامج', 'HealthOn': 'التذكير الصحي', 'HealthMin': 'موعد التذكير الصحي', 'WirdPages': 'عدد صفحات الورد', 'WirdPage': 'الصفحة الحالية في الورد', 'RemindOn': 'التذكيرات العائمة', 'RemindSound': 'صوت التذكيرات', 'RemindPrayerMin': 'تكرار تذكير الصلاة', 'RemindSalawatMin': 'تكرار الصلاة على النبي', 'RemindDuaMin': 'تكرار تذكير الأدعية', 'Exams': 'مواعيد الامتحانات', 'Syllabus': 'تقدم المنهج', 'Sound': 'الصوت الافتراضي'}
            for key, value in new_extras.items():
                if value != old_extras.get(key): self._changes_since_manual_save.add(T(extra_names.get(key, 'إعدادات إضافية')))
        self.lbl_status.setText(('✔ %s (%s)' % (T('حفظ'), fmt_12h(dtm.datetime.now().hour, dtm.datetime.now().minute))) if ok else '✖ فشل الحفظ')
        self.lbl_status.setStyleSheet(f'color: {N["Green"] if ok else N["Red"]};'); return ok
    def manual_save(self):
        self.commit_pending_subject(); ok = self.save_all(True); self.refresh_dash(); self.update_sum()
        if ok:
            changed = sorted(self._changes_since_manual_save)
            self._manual_baseline = {'settings': dict(load_json(SETTINGS_FILE, {}) or {}), 'schedule': load_schedule(), 'extras': li_get()}
            self._changes_since_manual_save.clear()
            msg = '✔ تم حفظ: ' + '، '.join(changed) if changed else '✔ تم الحفظ — مفيش تغييرات جديدة'
            show_msg(msg)
    def refresh_sub_list(self):
        self.sub_list.clear()
        for s in self.subjects: self.sub_list.addItem(s['Name'])
    def refresh_app_list(self):
        self.app_list.clear()
        for a in self.apps: self.app_list.addItem('%s   (%s)' % (os.path.splitext(os.path.basename(a))[0], a))
    def on_sub_select(self, row):
        if 0 <= row < len(self.subjects): s = self.subjects[row]; self.sub_name.setText(s['Name']); self.sub_url.setText(s.get('Url','')); self.sub_review_url.setText(s.get('ReviewUrl','')); self.sub_min.setValue(s.get('Min') or DEFAULTS['StudyMin'])
    def sub_add(self):
        nm, ur, rv = self.sub_name.text().strip(), self.sub_url.text().strip(), self.sub_review_url.text().strip()
        if not nm: show_msg('اكتب اسم المادة.', 'warning'); return
        if ur and not get_playlist_id(ur): show_msg('رابط البلاي ليست مش صحيح.', 'warning'); return
        if not ur and not rv: show_msg('أضف رابط بلاي ليست أو فيديو مراجعة واحدًا على الأقل.', 'warning'); return
        title = ''
        if rv:
            if not youtube_video_id(rv): show_msg('رابط فيديو المراجعة لازم يكون رابط فيديو YouTube صحيح.', 'warning'); return
            title = youtube_video_title(rv)
            if not title: show_msg('تعذّر قراءة عنوان الفيديو من YouTube؛ اتأكد من الرابط والإنترنت ثم جرّب تاني.', 'warning'); return
            if not is_review_title(title, nm): show_msg('عنوان الفيديو لا يحتوي اسم المادة أو كلمة مراجعة أو اسم صف دراسي.\nعنوان الفيديو: ' + title, 'warning'); return
        self.subjects = [s for s in self.subjects if s['Name'] != nm] + [dict(Name=nm, Url=ur, ReviewUrl=rv, ReviewTitle=title, Min=self.sub_min.value())]
        self.refresh_sub_list(); self.populate_combos(); self.save_all(True); self.on_sub_pick(); show_msg('✔ تم حفظ المادة وفيديو المراجعة')
    def commit_pending_subject(self):
        if self.locked_mode: return
        try: nm, ur, rv = self.sub_name.text().strip(), self.sub_url.text().strip(), self.sub_review_url.text().strip()
        except Exception: return
        if not nm or (not ur and not rv) or (ur and not get_playlist_id(ur)) or (rv and not youtube_video_id(rv)): return
        self.subjects = [s for s in self.subjects if s['Name'] != nm] + [dict(Name=nm, Url=ur, ReviewUrl=rv, ReviewTitle=next((x.get('ReviewTitle','') for x in self.subjects if x['Name']==nm), ''), Min=self.sub_min.value())]; self.refresh_sub_list(); self.populate_combos()
    def sub_del(self):
        row = self.sub_list.currentRow()
        if row >= 0: name = self.subjects[row]['Name']; self.subjects = [s for s in self.subjects if s['Name'] != name]; self.refresh_sub_list(); self.populate_combos(); self.save_all(True)
    def sub_preview(self):
        # Selecting a saved subject fills its playlist link; a new link can also be previewed.
        self.sub_test()
    def review_preview(self):
        url = self.sub_review_url.text().strip()
        if not youtube_video_id(url): show_msg('أدخل رابط فيديو YouTube صحيحًا.', 'warning'); return
        title = youtube_video_title(url)
        if not title: show_msg('تعذّر قراءة عنوان الفيديو؛ راجع الرابط والاتصال.', 'warning'); return
        if not is_review_title(title, self.sub_name.text().strip()): show_msg('العنوان لا يطابق شروط فيديو المراجعة. عنوان الفيديو: ' + title, 'warning'); return
        open_url(self.w['Browser'].currentText() if hasattr(self, 'w') else 'Google Chrome', url)
    def sub_test(self):
        url=(self.sub_url.text() or '').strip()
        if not get_playlist_id(url): show_msg('الرابط مش صحيح.', 'warning'); return
        browser=self.w['Browser'].currentText() if hasattr(self,'w') and 'Browser' in self.w else 'Google Chrome'
        link = normalize_url(url)
        if self.locked_mode: open_url(browser, link)
        else:
            exe = find_browser_exe(browser)
            try:
                if exe: subprocess.Popen([exe, link])
                else: os.startfile(link)
            except Exception as e: show_msg('معرفتش أفتح المتصفح: %s' % e, 'error'); return
        self.sub_info.setText('تم فتح البلاي ليست في المتصفح المحدد.')
    def new_profile(self):
        if not ask_yes_no('هيتمسح الملف الشخصي بتاع متصفح المذاكرة (تسجيل الدخول والكوكيز) ويتعمل واحد جديد نضيف. نكمل؟'): return
        if psutil:
            prof = STUDY_PROFILE.lower()
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    if prof in ' '.join(p.cmdline()).lower(): p.kill()
                except Exception: pass
            time.sleep(1.0)
        shutil.rmtree(STUDY_PROFILE, ignore_errors=True); show_msg('✔ تم عمل ملف شخصي جديد للمتصفح.')
    def app_add(self):
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'اختار البرنامج', '', 'Programs (*.exe);;All (*.*)')
        if p and p not in self.apps: self.apps.append(p); self.refresh_app_list(); self.save_all(True)
    def app_del(self):
        row = self.app_list.currentRow()
        if row >= 0: del self.apps[row]; self.refresh_app_list(); self.save_all(True)
    def refresh_alarms(self):
        self.al_cache = load_alarms(); self.al_list.clear()
        for a in self.al_cache: self.al_list.addItem(format_alarm_text(a))
    def al_add(self):
        self.al_h.interpretText(); self.al_m.interpretText()
        h12, m, ap = self.al_h.value(), self.al_m.value(), self.al_ap.currentText()
        h = (0 if h12 == 12 else h12) if ap == 'ص' else (12 if h12 == 12 else h12 + 12)
        mode = {'مرة واحدة': 'Once', 'يوميًا': 'Daily', 'أيام محددة': 'Days'}.get(self.al_mode.currentText(), 'Daily')
        days = [di for di, cb in self.al_days.items() if cb.isChecked()]
        if mode == 'Days' and not days: show_msg('اختار يوم.', 'warning'); return
        al = load_alarms(); al.append(dict(Id=uuid.uuid4().hex, Label=self.al_label.text().strip() or 'منبه', Hour=h, Minute=m, Mode=mode, Days=days, Enabled=True, LastFiredDate='', SnoozeUntil=''))
        save_alarms(al); self.refresh_alarms()
        show_msg('✔ تم إضافة المنبه للساعة %s' % fmt_12h(h, m))
    def al_test(self):
        n = dtm.datetime.now()
        show_alarm_popup(self, dict(Id='__test__', Label='تجربة المنبه', Hour=n.hour, Minute=n.minute, Mode='Once', Days=[], Enabled=True, LastFiredDate='', SnoozeUntil=''), False)
    def al_toggle(self):
        row = self.al_list.currentRow(); al = load_alarms()
        if 0 <= row < len(al): al[row]['Enabled'] = not al[row]['Enabled']; al[row]['SnoozeUntil'] = ''; save_alarms(al); self.refresh_alarms()
    def al_del(self):
        row = self.al_list.currentRow(); al = load_alarms()
        if 0 <= row < len(al): del al[row]; save_alarms(al); self.refresh_alarms()
    def timer_preset(self, m): self.ind.update(Running=False, Total=m * 60, Remaining=m * 60); self.w['TimerMin'].setValue(m); self.w['TimerSec'].setValue(0); self.lbl_timer.setText(fmt_time(m * 60))
    def timer_set(self): tot = self.num('TimerMin') * 60 + self.num('TimerSec') or 60; self.ind.update(Running=False, Total=tot, Remaining=tot); self.lbl_timer.setText(fmt_time(tot)); self.save_all(True)
    def timer_start(self):
        if self.ind['Remaining'] <= 0: self.ind['Remaining'] = self.ind['Total']
        self.ind['Running'] = True
    def timer_reset(self): self.ind.update(Running=False, Remaining=self.ind['Total']); self.lbl_timer.setText(fmt_time(self.ind['Total']))
    def dash_tick(self):
        if self.force_exited: return
        try:
            now = dtm.datetime.now(); self.lbl_live_clock.setText('🕒 ' + fmt_12h(now.hour, now.minute, now.second))
            if self.ind['Running']:
                self.ind['Remaining'] -= 1; t = fmt_time(self.ind['Remaining']); self.lbl_timer.setText(t); self.btn_clock.setText('  ⏱ ' + t)
                if self.ind['Remaining'] <= 0: self.ind['Running'] = False; self.btn_clock.setText('  ' + T('المنبه')); show_timer_done(self)
            else: self.btn_clock.setText('  ' + T('المنبه'))
            if not self.locked_mode:
                try: check_alarms_tick(self, self.refresh_alarms if self.cur_view == 'clock' else None)
                except Exception as e: dbg('alarm tick %r' % e)
                try: check_adhan_tick(self, self.islamic.refresh_fard_ui)
                except Exception as e: dbg('adhan tick %r' % e)
                try: self.tick_extras_main()
                except Exception as e: dbg('extras tick %r' % e)
        except Exception as e: dbg('dash_tick %r' % e)
    def on_start(self, name=None, minutes=None):
        if self.locked_mode: return
        self.commit_pending_subject(); exam = name is None and self.chk_exam.isChecked()
        if name is not None: rows = [(name, _min_of(minutes))]
        elif exam:
            rows = self.exam_rows()
            if rows is None: return
        else:
            rows = [(self.clean(self.w[a].currentText()), _min_of(self.w[b].value())) for a, b in (('Sub1', 'SessMin'), ('Sub2', 'Min2'), ('Sub3', 'Min3'))]
            names = [x['Name'] for x in self.subjects]
            if rows[0][0] not in names or rows[1][0] not in names: show_msg('لازم تختار مادة للفترة 1 ومادة للفترة 2. ضيف المواد من الإعدادات.', 'warning'); return
            rows = rows[:2] + [r for r in rows[2:] if r[0] in names]
        if self.w['AiChoice'].currentText() == CUSTOM_AI_LABEL and not get_domain(self.w['AiCustomUrl'].text()): show_msg('اكتب رابط AI صح.', 'warning'); return
        items, vcache = [], {}
        for nm, mins in rows:
            sub = next((x for x in self.subjects if x['Name'] == nm), None)
            if sub and not exam: sub['Min'] = mins
            pid = get_playlist_id(sub['Url']) if sub else None
            if get_domain(self.w['StudyUrl'].text()) is None and not pid and not (sub and sub.get('ReviewUrl')): show_msg('اكتب رابط المنصة أو اختار مادة لها بلاي ليست أو فيديو مراجعة.', 'warning'); return
            vids = []
            if pid:
                vids = vcache.get(pid) or (get_playlist_videos(pid, cache_only=True) if playlist_cache_fresh(pid) else fetch_with_dialog(self, pid)); vcache[pid] = vids
                if not vids: show_msg('مقدرتش أجيب فيديوهات البلاي ليست. اتأكد من النت والرابط وجرّب تاني.', 'warning'); return
            items.append((nm, mins, pid, vids))
        self.save_all(True)
        extra = T('\n(وضع SAFE: مفيش قفل نظام)') if SAFE else T('\nكل البرامج هتتقفل، ويتقفل Task Manager و Regedit و CMD، وأي فيديو أو تبويب خارجي هيتقفل فورًا.')
        summary = '\n'.join('%d) %s — %d %s' % (k + 1, T(nm) if nm else T('مذاكرة حرة'), m, T('د')) for k, (nm, m, _, _) in enumerate(items))
        if exam: extra = T('\n🎓 وضع الامتحان: مفيش خروج طوارئ، والراحة بس في البريكات المحددة (%d × %d د).') % (len([x for x in self.exam_break_list if x]), max(self.exam_break_list or [0])) + extra
        if ask_yes_no('%s\n%s\n%s\n%s' % (summary, extra, preflight_text(sum(it[1] for it in items), exam), T('نبدأ؟'))):
            built = [self.build_result(*it) for it in items]; S = built[0]
            if exam: S['Exam'] = True; S['ExamBreaks'] = list(self.exam_break_list)
            if len(built) > 1: S['Plan'] = [{k: b[k] for k in ('SubjectName', 'StudyMin', 'Playlists', 'Domains', 'ReviewUrl', 'ReviewTitle')} for b in built]; S['Step'] = 0
            self.result = S; self.closing_for_session = True; self._tick_timer.stop(); self.tray.stop(); self.close(); QtWidgets.QApplication.instance().exit(0)

    def build_result(self, name, mins, pid, vids):
        subject = next((s for s in self.subjects if s['Name'] == name), {})
        review_url = subject.get('ReviewUrl', '')
        review_title = subject.get('ReviewTitle', '') if review_url else ''
        plist = [dict(Name=name, Url=subject.get('Url',''), Id=pid, Videos=[dict(Id=v['Id'], Title=str(v['Title'])[:70]) for v in vids])] if pid else []
        domains = []; sdom = get_domain(self.w['StudyUrl'].text())
        if sdom: domains.append(sdom); domains += DEFAULT_PLATFORM_HOSTS + LOGIN_HOSTS
        if self.w['AiChoice'].currentText() == CUSTOM_AI_LABEL:
            ai_final = normalize_url(self.w['AiCustomUrl'].text()); ad = get_domain(ai_final)
            if ad: domains.append(ad)
        else: pr = AI_PRESETS[self.w['AiChoice'].currentText()]; ai_final = pr['Url']; domains += pr['Domains']
        for x in split_list(self.w['ExtraSites'].text()):
            e = get_allow_entry(x)
            if e: domains.append(e)
        domains += COMMON_DOMAINS
        if plist or review_url:
            domains += ['127.0.0.1', 'youtube.com/watch', 'youtube.com/playlist', 'youtube.com/embed', 'googlevideo.com', 'ytimg.com'] + LOGIN_HOSTS
            if pid: domains += ['youtube.com/watch?list=%s' % pid, 'youtube.com/playlist?list=%s' % pid, 'youtube.com/watch@list=%s' % pid, 'youtube.com/playlist@list=%s' % pid, 'youtube.com/embed?list=%s' % pid, 'youtube.com/embed@list=%s' % pid]
        return dict(Browser=self.w['Browser'].currentText(), StudyUrl=normalize_url(self.w['StudyUrl'].text()), AiUrl=ai_final, ReviewUrl=review_url, ReviewTitle=review_title,
                    Domains=list(dict.fromkeys(d for d in domains if d)), Apps=[a for a in self.apps if os.path.exists(a)],
                    StudyMin=mins, BreakMin=self.num('BreakMin'), LongBreakMin=self.num('LongBreakMin'), LongBreakEvery=self.num('LongBreakEvery'),
                    Cycles=1, DailyGoal=self.num('DailyGoal'), BreakDataMB=self.num('BreakDataMB'), SubjectName=name or 'مذاكرة حرة',
                    Playlists=plist, Phase='study', Cycle=1, PhaseElapsed=0.0, CancelStage=0, CancelElapsed=0.0, BreakBytes=0, IsLongBreak=False,
                    PrevToast=(1 if reg_get(TOAST_KEY, 'ToastEnabled') in (None, 0) else reg_get(TOAST_KEY, 'ToastEnabled')), Code1='', Code2='', Safe=SAFE)

    def save_pdf_report(self):
        default = os.path.join(os.path.expanduser('~'), 'Riwaq-report-%s.pdf' % dtm.date.today().isoformat())
        opts = QtWidgets.QFileDialog.DontUseNativeDialog if any_lock_running() else QtWidgets.QFileDialog.Options()
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, T('🧾 تقرير PDF'), default, 'PDF (*.pdf)', options=opts)
        if not path: return
        if not path.lower().endswith('.pdf'): path += '.pdf'
        try:
            export_pdf_report(path, int(self.cb_stat_days.currentText()))
            if not os.path.getsize(path): raise OSError('empty file')
        except Exception as e: show_msg('مقدرتش أحفظ التقرير:\n%s' % e, 'error'); return
        show_msg('✔ تم حفظ التقرير:\n%s' % path)

    def refresh_stats(self):
        if not hasattr(self, 'cv_dist'): return
        try: days = int(self.cb_stat_days.currentText())
        except ValueError: days = 7
        today = dtm.date.today(); dl = [today - dtm.timedelta(days=i) for i in range(days - 1, -1, -1)]; step = max(1, int(math.ceil(days / 10.0)))
        labels = [d.strftime('%d/%m') if (len(dl) - 1 - i) % step == 0 else '' for i, d in enumerate(dl)]
        mins, om, dist = minutes_by_day(), open_minutes_by_day(), distracts_by_day(); tm = mins.get(today.isoformat(), 0.0); goal = self.num('DailyGoal')
        self.cv_ring.set_data(min(100.0, tm / (goal * 60.0) * 100.0) if goal else 0.0, '%s / %d %s' % (fmt_dur(tm, True), goal, T('ساعة')))
        self.lbl_ring.setText(T('🔥 سلسلة: %d يوم') % get_streak() + '   |   ⏱ ' + fmt_dur(tm))
        self.cv_days.set_data(labels, [mins.get(d.isoformat(), 0.0) / 60.0 for d in dl])
        self.cv_emg_open.set_data(labels, [om.get(d.isoformat(), 0.0) / 60.0 for d in dl])
        self.cv_subj.set_data([(k, v / 60.0) for k, v in sorted(minutes_by_subject(days).items(), key=lambda kv: -kv[1])[:8]])
        self.cv_dist.set_data(labels, [float(dist.get(d.isoformat(), 0)) for d in dl])
        self.cv_hours.set_data([hour_label(h) if h % 3 == 0 else '' for h in range(24)], [m / 60.0 for m in minutes_by_hour(days)]); bh = best_focus_hours(days)
        self.lbl_best_hours.setText((T('🏆 أفضل ساعات تركيزك: %s') % ' ، '.join(hour_label(h) for h in bh)) if bh else T('لسه مفيش بيانات كفاية لتحديد أفضل ساعات.'))

    def on_sub_pick(self):
        nm = self.clean(self.w['Sub1'].currentText()); s = next((x for x in self.subjects if x['Name'] == nm), None)
        if s: self.w['SessMin'].setValue(s.get('Min') or DEFAULTS['StudyMin'])
        self.update_start_text()
    def on_period_pick(self, sv, mv):
        if self.suppress: return
        sub = next((x for x in self.subjects if x['Name'] == self.clean(self.w[sv].currentText())), None)
        if sub: self.w[mv].setValue(sub.get('Min') or DEFAULTS['StudyMin'])
    def on_look_change(self):
        set_pref(Lang='en' if self.cb_lang.currentText() == 'English' else 'ar', Theme={T('داكن'): 'dark', T('فاتح'): 'light', T('تلقائي (حسب الوقت)'): 'auto'}.get(self.cb_theme.currentText(), 'dark'))
        QtCore.QTimer.singleShot(60, self.restart_ui)
    def on_bg_style_change(self):
        labels = {'Aurora • الشفق':'aurora','Ocean • المحيط':'ocean','Sunset • الغروب':'sunset','Forest • الغابة':'forest','Illustration • رسومات':'illustration','Photo • صورة من الجهاز':'photo'}
        choice = labels.get(self.cb_bg_style.currentText(), 'aurora')
        image = BG_IMAGE
        if choice == 'photo':
            path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'اختار صورة للخلفية', os.path.expanduser('~'), 'Images (*.png *.jpg *.jpeg *.bmp *.webp)')
            if not path:
                self.cb_bg_style.setCurrentText({'aurora':'Aurora • الشفق','ocean':'Ocean • المحيط','sunset':'Sunset • الغروب','forest':'Forest • الغابة','illustration':'Illustration • رسومات','photo':'Photo • صورة من الجهاز'}.get(BG_STYLE, 'Aurora • الشفق')); return
            image = path
        set_pref(BgStyle=choice, BgImage=image)
        QtCore.QTimer.singleShot(60, self.restart_ui)
    def export_settings_ui(self):
        self.commit_pending_subject(); self.save_all(True)
        default = os.path.join(os.path.expanduser('~'), 'Riwaq-backup-%s.json' % dtm.date.today().isoformat())
        opts = QtWidgets.QFileDialog.DontUseNativeDialog if any_lock_running() else QtWidgets.QFileDialog.Options()
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, T('📤 تصدير الإعدادات (ملف)'), default, 'JSON (*.json)', options=opts)
        if not path: return
        if not path.lower().endswith('.json'): path += '.json'
        export_settings_bundle(path); show_msg('✔ تم تصدير الإعدادات بنجاح:\n%s' % path)
    def import_settings_ui(self):
        if self.locked_mode: return
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, T('📥 استيراد الإعدادات (ملف)'), os.path.expanduser('~'), 'JSON (*.json)')
        if not path: return
        if import_settings_bundle(path): show_msg('✔ تم استيراد الإعدادات بنجاح! سيتم إعادة تحميل الواجهة.'); QtCore.QTimer.singleShot(80, self.restart_ui)
        else: show_msg('الملف غير صالح.', 'warning')
    def restart_ui(self):
        try: self._tick_timer.stop(); self.commit_pending_subject(); self.save_all(True)
        except Exception: pass
        init_prefs()
        if self.locked_mode:
            apply_qapp_style(); UIREF['full_app'] = None; self.close(); open_full_app_window(); return
        self.restart = True
        try: self.tray.stop()
        except Exception: pass
        self.close(); QtWidgets.QApplication.instance().exit(0)
    def run(self):
        if not self.valid: return None, True
        QtWidgets.QApplication.instance().exec(); return self.result, self.force_exited

def save_state(S): save_json(S, STATE_FILE, backup=False)
def policies_present(browser):
    if not winreg: return True
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, BROWSERS[browser]['RegKeys'][0] + r'\URLBlocklist'): return True
    except OSError: return False

class LockWindow(QtWidgets.QWidget, LockExtras, TrayHost):
    def __init__(self, S, resuming):
        super().__init__(); self.S = S; self.active = True; self.tick_n = 0; self.in_code = False; self.warned = False; self.info_note = ''
        self.notes_dirty = False; self.last = time.monotonic(); self.last_net = net_bytes(); self._adhan_dlg = None
        S.setdefault('PausesUsed', 0); S.setdefault('Paused', False); S.setdefault('PauseElapsed', 0.0); S.setdefault('DistractBase', get_today_distracts())
        UIREF['parent'] = self; UIREF['lock_win'] = self; ico = ensure_app_ico()
        if ico: self.setWindowIcon(QtGui.QIcon(ico))
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.CustomizeWindowHint | QtCore.Qt.WindowTitleHint | QtCore.Qt.WindowMinimizeButtonHint | (QtCore.Qt.WindowCloseButtonHint if SAFE else QtCore.Qt.Window))
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        self.server = None
        for p in (S.get('Playlists') or []): p['Videos'] = p.get('Videos') or get_playlist_videos(p['Id'], cache_only=True); YT_IDS[p['Id']] = set(v['Id'] for v in p['Videos'])
        self.start_player_server(); self.init_extras(); self.build(); self.make_tray(T('وضع المذاكرة') + ' — Riwaq'); self.pill = FloatingTimerPill(self); self.update_look()
        self.enforcer = Enforcer(lambda: self.S if self.active else None); self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self.tick)
        if S['Phase'] == 'study': QtCore.QTimer.singleShot(80, self._deferred_study_init)
        else: remove_browser_policies(); restore_toast(S); self.enforcer.start()

    def showEvent(self, event): super().showEvent(event); set_win_dark_bar(self, THEME == 'dark')
    def closeEvent(self, event):
        if not self.active: event.accept(); return
        event.ignore()
        if SAFE: QtCore.QTimer.singleShot(0, lambda: self.finish(True))
    def start_player_server(self):
        if self.server: self.server.stop(); self.server = None
        pls = self.S.get('Playlists') or []
        if not pls: return
        for p in pls: p['Videos'] = p.get('Videos') or get_playlist_videos(p['Id'], cache_only=True); YT_IDS[p['Id']] = set(v['Id'] for v in p['Videos'])
        self.server = PlayerServer(pls)
        if not self.server.start(): show_msg('مقدرتش أشغّل مشغّل البلاي ليست.', 'warning'); self.server = None
    def build(self):
        S = self.S; outer = QtWidgets.QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        self.root_box = QtWidgets.QFrame(); self.root_box.setObjectName('LockRoot'); outer.addWidget(scroll_wrap(self.root_box))
        lay = QtWidgets.QVBoxLayout(self.root_box); lay.setContentsMargins(10, 8, 10, 10); lay.setSpacing(6)
        bar = QtWidgets.QFrame(); bar.setFixedHeight(3); bar.setStyleSheet(f'background-color: {N["Green"]}; border-radius: 2px;'); lay.addWidget(bar)
        self.l_clock, self.l_title, self.l_time = mk_lbl('', N['Cyan'], 10, True, QtCore.Qt.AlignCenter), mk_lbl('', N['Green'], 10, True, QtCore.Qt.AlignCenter), mk_lbl('', N['Green'], 27, True, QtCore.Qt.AlignCenter, mono=True)
        self.l_info = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter, wrap=True)
        for w in (self.l_clock, self.l_title, self.l_time, self.l_info): lay.addWidget(w)
        self.tips = TipsPanel(); lay.addWidget(self.tips)
        self.study_widgets = [self.tips]

        opens = QtWidgets.QWidget(); orow = QtWidgets.QHBoxLayout(opens); orow.setContentsMargins(0, 0, 0, 0); orow.setSpacing(6)
        for cond, text, col, cmd in (
            (S.get('StudyUrl'), '▶ المنصة', N['Cyan'], lambda: open_url(S['Browser'], S['StudyUrl'])),
            (S.get('Playlists') or any(p.get('Playlists') for p in S.get('Plan') or []), '▶ البلاي ليست', N['Pink'], self.open_player),
            (bool(S.get('ReviewUrl') or any(p.get('ReviewUrl') for p in S.get('Plan') or [])), '▶ فيديو المراجعة', N['Purple'], lambda: open_url(S['Browser'], S.get('ReviewUrl', '')) if S.get('ReviewUrl') else None),
            (True, '▶ مساعد AI', N['Purple'], lambda: open_url(S['Browser'], S['AiUrl'])),
        ):
            if cond: orow.addWidget(mk_btn(text, cmd, col, size=8, pad_y=4), 1)
        lay.addWidget(opens); self.study_widgets.append(opens)

        self.btn_pause = mk_btn('⏸  استراحة', self.pause_click, N['Orange'], size=9, pad_y=4); lay.addWidget(self.btn_pause); self.study_widgets.append(self.btn_pause)
        self.build_extras(lay)

        mrow = QtWidgets.QWidget(); mr = QtWidgets.QHBoxLayout(mrow); mr.setContentsMargins(0, 0, 0, 0); mr.setSpacing(6)
        self.btn_more = mk_btn('📝 المهام والملاحظات', None, N['TextDim'], size=8, pad_y=3); self.btn_more.setCheckable(True)
        self.btn_more.toggled.connect(lambda on: (self.more_tabs.setVisible(on), self.fit()))
        mr.addWidget(self.btn_more, 1); mr.addWidget(mk_btn('🕌 القسم الديني', lambda: self._on_tray('islamic'), N['Green'], size=8, pad_y=3), 1); lay.addWidget(mrow)
        lay.addWidget(mk_btn('📱 فتح التطبيق كامل', open_full_app_window, N['Cyan'], size=9, pad_y=5))
        tabs = self.more_tabs = QtWidgets.QTabWidget()
        pt = QtWidgets.QWidget(); ptl = QtWidgets.QVBoxLayout(pt); ptl.setContentsMargins(6, 6, 6, 6); ptl.setSpacing(4)
        self.tasks_lb = QtWidgets.QListWidget(); self.tasks_lb.setFixedHeight(80); self.tasks_lb.itemClicked.connect(self.on_task_click); ptl.addWidget(self.tasks_lb)
        tr = QtWidgets.QHBoxLayout(); self.task_var = mk_ent(''); self.task_var.returnPressed.connect(self.task_add); tr.addWidget(self.task_var, 1); tr.addWidget(mk_btn('+', self.task_add, N['Green'], size=9, pad_y=4)); ptl.addLayout(tr)
        tabs.addTab(pt, T('المهام')); self.refresh_tasks()

        pn = QtWidgets.QWidget(); pnl = QtWidgets.QVBoxLayout(pn); pnl.setContentsMargins(6, 6, 6, 6); pnl.setSpacing(4)
        self.notes = QtWidgets.QTextEdit(); self.notes.setFixedHeight(80)
        try:
            with open(NOTES_FILE, 'r', encoding='utf-8') as f: self.notes.setPlainText(f.read())
        except OSError: pass
        self.notes.textChanged.connect(lambda: setattr(self, 'notes_dirty', True)); pnl.addWidget(self.notes)
        pnl.addWidget(mk_btn('حفظ', self.save_notes, N['Green'], size=9, pad_y=4), alignment=QtCore.Qt.AlignLeading); tabs.addTab(pn, T('ملاحظات'))
        lay.addWidget(tabs); tabs.hide()

        self.l_cancel = mk_lbl('', N['Orange'], 9, True, QtCore.Qt.AlignCenter); lay.addWidget(self.l_cancel)
        self.l_link = QtWidgets.QPushButton(''); self.l_link.setFlat(True); self.l_link.setCursor(QtCore.Qt.PointingHandCursor)
        self.l_link.setStyleSheet(f'QPushButton {{ background: transparent; border: none; color: {N["Red"]}; text-decoration: underline; font-size: 9pt; padding: 2px; }}')
        self.l_link.clicked.connect(self.cancel_click); lay.addWidget(self.l_link)
    def pause_click(self):
        S = self.S
        if S['Phase'] != 'study' or S.get('Prayer') or S.get('Exam'): return
        if S.get('Paused'): self.end_pause(False); return
        used = int(S.get('PausesUsed', 0))
        if used < MAX_PAUSES: S.update(Paused=True, PauseElapsed=0.0, PausesUsed=used + 1); save_state(S)
    def end_pause(self, auto):
        self.S.update(Paused=False, PauseElapsed=0.0); save_state(self.S)
        if auto: self._lift()
    def refresh_tasks(self):
        self.tasks_lb.clear()
        for t in load_tasks(): self.tasks_lb.addItem(('[x] ' if t.get('Done') else '[ ] ') + str(t.get('Text', '')))
    def on_task_click(self, item):
        row = self.tasks_lb.row(item)
        if row >= 0: toggle_task(row); self.refresh_tasks()
    def task_add(self):
        t = self.task_var.text().strip()
        if t: add_task(t); self.task_var.setText(''); self.refresh_tasks()
    def save_notes(self):
        try:
            tmp = NOTES_FILE + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f: f.write(self.notes.toPlainText()); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, NOTES_FILE); self.notes_dirty = False
        except Exception: pass
    def _deferred_study_init(self):
        if not self.active: return
        self.begin_study_env(first=True)
        if not self.enforcer.is_alive(): self.enforcer.start()
    def begin_study_env(self, first=False):
        S = self.S; apply_browser_policies(S['Browser'], S['Domains'], S); apply_system_restrictions()
        close_browser(BROWSERS[S['Browser']]['Proc']); clear_study_tabs(); invoke_enforce(S)
        if S.get('Playlists'): self.open_player()
        elif S.get('StudyUrl'): open_url(S['Browser'], S['StudyUrl'])
    def open_player(self):
        if self.server and self.server.port: open_url(self.S['Browser'], 'http://127.0.0.1:%d/' % self.server.port)
        elif self.S.get('Playlists'): open_url(self.S['Browser'], playlist_start_url(self.S))
    def pump_requests(self):
        self.pump_progress()
        if not self.server or not self.server.pending: return
        q = urllib.parse.parse_qs(self.server.pending.lstrip('?')); self.server.pending = None
        l, v = (q.get('l') or [''])[0], (q.get('v') or [''])[0]
        if not l or l not in [p['Id'] for p in self.S.get('Playlists', [])] or not re.match(r'^[A-Za-z0-9_-]{6,20}$|^$', v): return
        if v and v not in session_video_ids(self.S): return
        exe = find_browser_exe(self.S['Browser'])
        if exe: popen_hidden([exe] + browser_args() + ['--new-window', ('https://www.youtube.com/watch?v=%s&list=%s' % (v, l)) if v else ('https://www.youtube.com/playlist?list=' + l)])
    def enter_study(self):
        S = self.S; S['Phase'] = 'study'; S['PhaseElapsed'] = 0.0; save_state(S); self.begin_study_env()
        self.update_look(); self.tips.step(1)
    def enter_break(self):
        S = self.S; add_log('study', S['StudyMin'], S.get('SubjectName', ''))
        if S.get('Exam') and self.exam_advance(): return
        n = get_today_cycles(); le = int(S['LongBreakEvery']); is_long = le > 0 and n % le == 0
        plan = S.get('Plan')
        if plan:
            step = int(S.get('Step', 0))
            if step >= 2 and step == len(plan) - 1: self.finish(False); return
            is_long = step == 1
        S.update(Phase='break', PhaseElapsed=0.0, Paused=False, PauseElapsed=0.0, Prayer=False, PrayerElapsed=0.0, BreakBytes=0, IsLongBreak=is_long)
        self.last_net = net_bytes(); self.warned = False; self.today_cycles = n; self.today_min = get_today_minutes()
        save_state(S); remove_browser_policies(); restore_toast(S); self.update_look(); play_alert(2)
    def end_break(self, by_data):
        S = self.S; add_log('breakMB', round(S['BreakBytes'] / 1048576, 1), S.get('SubjectName', ''))
        plan = S.get('Plan'); step = int(S.get('Step', 0)) + 1
        if not plan or step >= len(plan): self.finish(False); return
        S.update(plan[step]); S.update(Step=step, BreakBytes=0, IsLongBreak=False); self.warned = False; self.start_player_server(); self.enter_study(); play_alert(3)
    def finish(self, early):
        S = self.S; self.active = False; self.timer.stop(); self.finish_extras()
        close_full_app_window(); UIREF['lock_win'] = None
        try: self.pill.hide(); self.pill.deleteLater()
        except Exception: pass
        try: self.enforcer.stop_evt.set()
        except Exception: pass
        if self.server: self.server.stop()
        if early and S.get('Phase') == 'study' and float(S.get('PhaseElapsed', 0)) >= 60: add_log('partial', round(float(S['PhaseElapsed']) / 60.0, 1), S.get('SubjectName', ''))
        self.save_notes(); stop_alarm_sound(); stop_adhan_sound()
        if S.get('InEmergency') and emg_active():
            remove_browser_policies(); close_browser(BROWSERS[S['Browser']]['Proc'])
            show_msg('✔ خرجت من وضع المذاكرة — وضع الامتحانات الطارئ لسه شغال.' if early else '✔ انتهت جلسة المذاكرة — تم الرجوع لقفل الوضع الطارئ!')
        else:
            restore_all()
            if early: show_msg('تم إلغاء القفل وإرجاع كل إعدادات النظام.')
            elif S.get('Exam'): show_msg('🎓 خلص وقت الامتحان. ربنا يوفقك!')
            else:
                rate = ask_focus_rating(S.get('SubjectName', ''))
                show_msg(T('خلصت الجلسة والبريك! 🎉\nالنهارده: %s من هدف %s ساعة.\nسلسلة الأيام: %d\nاختار المادة الجاية من الشاشة الرئيسية.') % (fmt_dur(get_today_minutes()), S['DailyGoal'], get_streak()) + session_summary_extra(S, rate))
        self.close(); QtWidgets.QApplication.instance().exit(0)
    def update_look(self):
        S = self.S
        if S['Phase'] == 'study':
            self.setWindowTitle(T('وضع المذاكرة') + ' — ' + T(S['SubjectName'])); bg = N['BgDark']; self.l_title.setText(T('◆ %s — باقي ◆') % T(S['SubjectName'])); self.l_title.setStyleSheet(f'color: {N["Green"]};'); self.l_time.setStyleSheet(f'color: {N["Green"]};')
        else:
            lg = bool(S.get('IsLongBreak')); bg = N['BreakLong'] if lg else N['BreakShort']
            self.setWindowTitle(T('بريك طويل') if lg else T('بريك')); self.l_title.setText(T('◆ بريك طويل — باقي ◆') if lg else T('◆ بريك — باقي ◆')); self.l_title.setStyleSheet(f'color: {N["Purple"]};'); self.l_time.setStyleSheet(f'color: {N["Orange"]};')
        self.root_box.setStyleSheet(f'#LockRoot {{ background-color: {bg}; }}'); self.update_extras_look(bg)
        if S['Phase'] == 'break': self.raise_()
    def cancel_click(self):
        S = self.S
        if S.get('Exam'): return
        if int(S['CancelStage']) > 0:
            if ask_yes_no('متأكد إنك عايز تلغي طلب الخروج؟'):
                S.update(CancelStage=0, CancelElapsed=0.0, CancelTarget=float(WAIT_BEFORE_CODE1), CancelMistakes=0); save_state(S)
            return
        head = 'الخروج من وضع المذاكرة (الوضع الطارئ هيفضل شغال):' if S.get('InEmergency') else 'طلب الإلغاء الطارئ:'
        if ask_yes_no(head + '\n1) هتستنى 10 دقايق\n2) يظهر كود 6 حروف/أرقام (10 ثواني) وبعده كود تاني\n\nكل غلطة أو فوات كود بتضيف 5 دقايق انتظار، ولو وصلت 3 غلطات الوقت بيرجع من الأول.\n\nمتأكد؟'):
            S.update(CancelStage=1, CancelElapsed=0.0, CancelTarget=float(WAIT_BEFORE_CODE1), CancelMistakes=0, Code1='', Code2=''); save_state(S)
    def tick(self):
        if not self.active: return
        try: self._tick()
        except Exception as e: dbg('lock tick %r' % e)
    def _tick(self):
        S = self.S; now = time.monotonic(); dt = min(5.0, max(0.0, now - self.last)); self.last = now
        dt_now = dtm.datetime.now(); self.l_clock.setText('🕒 ' + fmt_12h(dt_now.hour, dt_now.minute, dt_now.second))
        paused = bool(S.get('Paused')) and S['Phase'] == 'study'
        if S['Phase'] != 'study' and S.get('Paused'): S['Paused'] = False
        if paused:
            S['PauseElapsed'] = float(S.get('PauseElapsed', 0)) + dt
            if S['PauseElapsed'] >= PAUSE_SEC: self.end_pause(True); paused = False
        elif S.get('Prayer') and S['Phase'] == 'study':
            S['PrayerElapsed'] = float(S.get('PrayerElapsed', 0)) + dt
            if S['PrayerElapsed'] >= self.prayer_len: self.end_prayer(True)
        else: S['PhaseElapsed'] = float(S['PhaseElapsed']) + dt
        self.tick_extras(dt, paused)
        if int(S['CancelStage']) > 0: S['CancelElapsed'] = float(S['CancelElapsed']) + dt
        if S['Phase'] == 'break':
            cur = net_bytes(); d = cur - self.last_net
            if d > 0: S['BreakBytes'] = int(S['BreakBytes']) + d
            self.last_net = cur
        length = int(S['StudyMin']) * 60 if S['Phase'] == 'study' else (int(S['LongBreakMin']) if S.get('IsLongBreak') else int(S['BreakMin'])) * 60
        left = length - float(S['PhaseElapsed'])
        if S['Phase'] == 'study' and left <= 0: self.enter_break(); return
        if S['Phase'] == 'break':
            cap = int(S['BreakDataMB']) > 0 and int(S['BreakBytes']) >= int(S['BreakDataMB']) * 1048576
            if left <= 0 or cap: self.end_break(cap); return
            if left <= 60 and not self.warned: self.warned = True; self._lift(); play_alert(3)
        c_target = float(S.get('CancelTarget') or WAIT_BEFORE_CODE1)
        if int(S['CancelStage']) == 1 and float(S['CancelElapsed']) >= c_target and not self.in_code:
            self.in_code = True
            S['Code1'] = new_secret_code(); save_state(S)
            ok1 = show_code_challenge(self, S['Code1'], 'الكود الأول — 10 ثواني')
            ok2 = False
            if ok1:
                S['Code2'] = new_secret_code(); save_state(S)
                ok2 = show_code_challenge(self, S['Code2'], 'الكود التاني — 10 ثواني')
            self.in_code = False
            if ok1 and ok2: self.finish(True); return
            mistakes = int(S.get('CancelMistakes', 0)) + 1
            if mistakes >= MAX_CODE_MISTAKES:
                S.update(CancelStage=1, CancelElapsed=0.0, CancelTarget=float(WAIT_BEFORE_CODE1), CancelMistakes=0, Code1='', Code2=''); save_state(S)
                show_msg('❌ غلطت %d مرات! رجعت مدة الـ 10 دقايق من الأول.' % MAX_CODE_MISTAKES, 'warning')
            else:
                S.update(CancelStage=1, CancelElapsed=c_target, CancelTarget=c_target + PENALTY_WAIT_SEC, CancelMistakes=mistakes, Code1='', Code2=''); save_state(S)
                show_msg('⚠ غلطت أو فاتك الكود (غلطة %d من %d) — اتضاف 5 دقايق انتظار!' % (mistakes, MAX_CODE_MISTAKES), 'warning')
        self.l_time.setText(fmt_time(left))
        if getattr(self, 'pill', None):
            p_lbl = '🕌' if S.get('Prayer') else ('☕' if S['Phase'] == 'break' else '🔒')
            p_col = N['Orange'] if S['Phase'] == 'break' else N['Green']
            self.pill.sync(p_lbl, fmt_time(left), p_col)
        line1 = T('جلسة: %s') % T(S['SubjectName']) + '   •   ' + T('النهارده %s من %s ساعة') % ('%.1f' % (self.today_min + (float(S['PhaseElapsed']) / 60.0 if S['Phase'] == 'study' else 0.0)), S['DailyGoal'])
        line2 = (T('⚠ أقل من دقيقة! احفظ شغلك') if self.warned else T('نت البريك: %s%s ميجا') % (round(int(S['BreakBytes']) / 1048576, 1), (' من %s' % S['BreakDataMB']) if int(S['BreakDataMB']) > 0 else '')) if S['Phase'] == 'break' else self.study_line2(paused)
        self.l_info.setText(line1 + '\n' + line2)
        if int(S['CancelStage']) == 1:
            m_cnt = int(S.get('CancelMistakes', 0))
            m_txt = (' (غلطة %d/%d)' % (m_cnt, MAX_CODE_MISTAKES)) if m_cnt > 0 else ''
            self.l_cancel.setText((T('◆ الكود الأول بعد %s ◆') % fmt_time(max(0, c_target - float(S['CancelElapsed'])))) + m_txt); self.l_link.setText(T('تراجع عن طلب الإلغاء')); self.l_link.setVisible(True)
        else:
            self.l_cancel.setText(''); self.l_link.setVisible(not (S.get('Exam') or S.get('Phase') == 'break'))
            self.l_link.setText(T('خروج من وضع المذاكرة (10 دقايق + كودين)') if S.get('InEmergency') else T('طلب إلغاء طارئ (10 دقايق + كودين)'))
        want = self.l_cancel.text() != ''
        if want != self.l_cancel.isVisibleTo(self): self.l_cancel.setVisible(want); self.fit()
        if S.get('Exam'): self.btn_pause.setText(T('🔒 وضع الامتحان — بدون استراحات')); self.btn_pause.setEnabled(False)
        elif S['Phase'] == 'study':
            left_p = max(0, MAX_PAUSES - int(S.get('PausesUsed', 0)))
            self.btn_pause.setText(T('▶  استئناف المذاكرة الآن') if paused else T('⏸  استراحة 5 دقايق (متبقي %d)') % left_p); self.btn_pause.setEnabled(paused or left_p > 0)
        else: self.btn_pause.setText(T('⏸  الاستراحة غير متاحة في البريك')); self.btn_pause.setEnabled(False)
        if S['Phase'] == 'study':
            self.pump_requests()
            if self.tick_n % 20 == 0:
                if not policies_present(S['Browser']): apply_browser_policies(S['Browser'], S['Domains'], S)
                if not SAFE and reg_get(SYSPOL_KEY, 'DisableTaskMgr') != 1: apply_system_restrictions()
        self.tick_n += 1
        if self.tick_n % 3 == 0: check_alarms_tick(self); check_adhan_tick(self)
        if self.tick_n % 10 == 0:
            save_state(S)
            if self.notes_dirty: self.save_notes()
        if self.tick_n % 4 == 0: ensure_watchdog()
    def run(self):
        self.today_cycles = get_today_cycles(); self.today_min = get_today_minutes(); self.show(); self.fit(); self.timer.start(350); QtWidgets.QApplication.instance().exec(); self.tray.stop()
class EmergencyLockWindow(QtWidgets.QWidget, TrayHost):
    def __init__(self):
        super().__init__(); self.active = True; self.switching = False; self.launch_study = None; self.in_code = False
        self.tick_n = 0; self.last = time.monotonic(); self.open_log_acc = 0.0; self.rem30_acc = 0.0; self._adhan_dlg = None; self._adhan_seen = _ADHAN_FIRED.get('key')
        self.main_s = load_json(SETTINGS_FILE, {}) or {}
        self.D = emg_get(); self.rollover_check(silent=True)

        UIREF['parent'] = self; UIREF['lock_win'] = self; ico = ensure_app_ico()
        if ico: self.setWindowIcon(QtGui.QIcon(ico))
        self.setWindowTitle('🚨 وضع الامتحانات الطارئ — Riwaq'); self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.CustomizeWindowHint | QtCore.Qt.WindowTitleHint | QtCore.Qt.WindowMinimizeButtonHint | (QtCore.Qt.WindowCloseButtonHint if SAFE else QtCore.Qt.Window))
        self.setLayoutDirection(QtCore.Qt.RightToLeft if LANG == 'ar' else QtCore.Qt.LeftToRight)
        self._build(); self.make_tray(T('🚨 وضع الامتحانات الطارئ') + ' — Riwaq'); self.pill = FloatingTimerPill(self); self._apply_enf_state()

        self.enforcer = Enforcer(self._enforcer_state); self.enforcer.start()
        self.timer = QtCore.QTimer(self); self.timer.timeout.connect(self.tick)

    def showEvent(self, e): super().showEvent(e); set_win_dark_bar(self, THEME == 'dark')
    def closeEvent(self, e):
        if not self.active: e.accept(); return
        e.ignore()
        if SAFE: QtCore.QTimer.singleShot(0, lambda: self._end_emergency('انتهى العرض التجريبي.'))
    def _end_emergency(self, msg):
        self._flush_open_log(); emg_set(Active=False); self.active = False; self.timer.stop()
        close_full_app_window(); UIREF['lock_win'] = None
        try: self.pill.hide(); self.pill.deleteLater()
        except Exception: pass
        try: self.enforcer.stop_evt.set()
        except Exception: pass
        restore_all(); stop_focus(False); show_msg(msg); self.close(); QtWidgets.QApplication.instance().exit(0)
    def _enforcer_state(self):
        if not self.active: return None
        if self.D.get('Paused'): return dict(Phase='break', OpenFree=True, EmergencyCaps=True, CategoryCaps=self.D.get('CategoryCaps',{}), CategoryUsedSec=self.D.get('CategoryUsedSec',{}), GameFolders=self.D.get('GameFolders',[]), GameExePaths=self.D.get('GameExePaths',[]), BrowserExePaths=self.D.get('BrowserExePaths',[]), MediaExePaths=self.D.get('MediaExePaths',[]), MediaFolders=self.D.get('MediaFolders',[]))
        if self.D.get('Prayer'): return dict(Phase='break', OpenFree=False)
        return dict(Phase='study', NoBrowser=True, Browser=self.main_s.get('Browser') or 'Google Chrome', Apps=[a for a in (self.main_s.get('Apps') or []) if a and os.path.exists(a)], Domains=[])

    def _apply_enf_state(self):
        save_state(dict(Mode='emergency', Safe=SAFE, PrevToast=(1 if reg_get(TOAST_KEY, 'ToastEnabled') in (None, 0) else reg_get(TOAST_KEY, 'ToastEnabled'))))
        if self.D.get('Paused') or self.D.get('Prayer'):
            remove_browser_policies()
            apply_system_restrictions()
        else:
            apply_system_restrictions(); remove_browser_policies()
            for b in BROWSERS.values(): close_browser(b['Proc'])
            invoke_enforce(self._enforcer_state())
        self.update_ui()

    def _build(self):
        outer = QtWidgets.QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        self.root_box = QtWidgets.QFrame(); self.root_box.setObjectName('LockRoot'); outer.addWidget(scroll_wrap(self.root_box))
        lay = QtWidgets.QVBoxLayout(self.root_box); lay.setContentsMargins(12, 10, 12, 12); lay.setSpacing(7)
        bar = QtWidgets.QFrame(); bar.setFixedHeight(4); bar.setStyleSheet(f'background-color: {N["Red"]}; border-radius: 2px;'); lay.addWidget(bar)
        self.l_clock = mk_lbl('', N['Cyan'], 10, True, QtCore.Qt.AlignCenter); lay.addWidget(self.l_clock)
        self.l_day = mk_lbl('', N['Red'], 11, True, QtCore.Qt.AlignCenter); lay.addWidget(self.l_day)
        self.l_state = mk_lbl('', N['Orange'], 10, True, QtCore.Qt.AlignCenter); lay.addWidget(self.l_state)
        self.l_time = mk_lbl('', N['Green'], 26, True, QtCore.Qt.AlignCenter, mono=True); lay.addWidget(self.l_time)
        self.l_sub = mk_lbl('', N['TextDim'], 9, align=QtCore.Qt.AlignCenter, wrap=True); lay.addWidget(self.l_sub)
        lay.addWidget(TipsPanel())

        rw_pp = QtWidgets.QHBoxLayout(); rw_pp.setSpacing(6)
        self.btn_pause_lock = mk_btn('⏸ إيقاف القفل (فتح مؤقت)', self.pause_lock_click, N['Orange'], size=9, pad_y=7)
        self.btn_resume_lock = mk_btn('▶ تشغيل القفل', self.resume_lock_click, N['Green'], size=9, pad_y=7)
        rw_pp.addWidget(self.btn_pause_lock, 1); rw_pp.addWidget(self.btn_resume_lock, 1); lay.addLayout(rw_pp)
        self.btn_skip = mk_btn('⏭ تخطي 1 ساعة (مرة في اليوم)', self.skip_hour_click, N['Purple'], size=9, pad_y=6); lay.addWidget(self.btn_skip)

        lay.addWidget(mk_btn('📚 ابدأ مذاكرة', self.start_study_click, N['BgDark'], N['Green'], size=11, pad_y=8))
        rw_rel = QtWidgets.QHBoxLayout(); rw_rel.setSpacing(6)
        rw_rel.addWidget(mk_btn('🕌 القسم الديني', lambda: IslamicDialog(self).exec(), N['Cyan'], size=9, pad_y=6), 1)
        self.btn_pray = mk_btn('🕌 صلاة + ورد (15 د)', self.prayer_click, N['Purple'], size=9, pad_y=6); rw_rel.addWidget(self.btn_pray, 1)
        lay.addLayout(rw_rel)

        lay.addWidget(mk_btn('📱 فتح التطبيق كامل', open_full_app_window, N['Cyan'], size=9, pad_y=6))
        lay.addWidget(SoundPanel())

        self.l_cancel = mk_lbl('', N['Orange'], 9, True, QtCore.Qt.AlignCenter); lay.addWidget(self.l_cancel)
        self.l_link = QtWidgets.QPushButton(T('طلب إلغاء طارئ (ساعة + 5 أكواد)')); self.l_link.setFlat(True); self.l_link.setCursor(QtCore.Qt.PointingHandCursor)
        self.l_link.setStyleSheet(f'QPushButton {{ background: transparent; border: none; color: {N["Red"]}; text-decoration: underline; font-size: 9pt; padding: 2px; }}')
        self.l_link.clicked.connect(self.cancel_click); lay.addWidget(self.l_link)

    def fit(self):
        w = 345; self.setMinimumSize(0, 0); self.setMaximumSize(16777215, 16777215); self.setFixedWidth(w)
        lay = self.root_box.layout(); lay.activate(); need = lay.totalHeightForWidth(w) if lay.hasHeightForWidth() else lay.totalSizeHint().height()
        scr = QtWidgets.QApplication.primaryScreen().availableGeometry(); h = min(max(need, 360), 520, int(scr.height() * 0.7))
        self.setFixedSize(w, h); self.move(scr.x() + scr.width() - w - 12, scr.y() + scr.height() - h - 12)

    def _flush_open_log(self):
        if self.open_log_acc >= 6.0: add_log('emg_open', round(self.open_log_acc / 60.0, 2), 'Emergency'); self.open_log_acc = 0.0

    def skip_hour_click(self):
        i = emg_period(); today = dtm.date.today().isoformat()
        if self.D.get('SkipDay') == today: return
        if emg_period_cap(self.D, i) + 3600 > 14400: show_msg('الفترة دي أقصاها 4 ساعات، مفيش تخطي.'); return
        if ask_yes_no('تاخد ساعة زيادة للفترة دي؟ مجموع اليوم هيفضل 6 ساعات.'):
            self.D.update(SkipDay=today, SkipPeriod=i); emg_set(**self.D); self.update_ui()

    def pause_lock_click(self):
        rem, _ = emg_remaining_open_sec(self.D)
        if rem <= 0 or self.D.get('Prayer'): return
        self.D['Paused'] = True; self.rem30_acc = 0.0; emg_set(**self.D); self._apply_enf_state()

    def resume_lock_click(self):
        if not self.D.get('Paused'): return
        self._flush_open_log(); self.D['Paused'] = False; emg_set(**self.D); self._apply_enf_state()

    def prayer_click(self):
        if self.D.get('Prayer'): self.D.update(Prayer=False, PrayerElapsed=0.0)
        else:
            self._flush_open_log(); self.D.update(Paused=False, Prayer=True, PrayerElapsed=0.0)
        emg_set(**self.D); self._apply_enf_state()

    def start_study_click(self):
        dlg = EmergencyStudyDialog(self, load_json(SETTINGS_FILE, {}) or {})
        if dlg.exec() == QtWidgets.QDialog.Accepted and dlg.study_state:
            self._flush_open_log(); self.D['Paused'] = False; self.D['Prayer'] = False; emg_set(**self.D)
            close_full_app_window(); UIREF['lock_win'] = None
            try: self.pill.hide(); self.pill.deleteLater()
            except Exception: pass
            self.launch_study = dlg.study_state; self.switching = True; self.active = False; self.timer.stop()
            try: self.enforcer.stop_evt.set()
            except Exception: pass
            stop_focus(False); self.close(); QtWidgets.QApplication.instance().exit(0)

    def cancel_click(self):
        if int(self.D.get('CancelStage', 0)) > 0:
            if ask_yes_no('متأكد إنك عايز تلغي طلب الإلغاء؟'):
                self.D.update(CancelStage=0, CancelElapsed=0.0, CancelTarget=float(WAIT_EMG_CANCEL), CancelMistakes=0); emg_set(**self.D)
        elif ask_yes_no('إلغاء وضع الامتحانات الطارئ:\n1) هتنتظر ساعة كاملة (60 دقيقة)\n2) بعدها يظهر 5 أكواد متتالية (6 حروف/أرقام، 10 ثواني للكود)\n\nكل غلطة أو فوات كود بتضيف 5 دقايق انتظار، ولو وصلت 3 غلطات بترجع الساعة كاملة من الأول.\n\nمتأكد؟'):
            self.D.update(CancelStage=1, CancelElapsed=0.0, CancelTarget=float(WAIT_EMG_CANCEL), CancelMistakes=0); emg_set(**self.D)

    def rollover_check(self, silent=False):
        today_s = dtm.date.today().isoformat(); prev_s = self.D.get('CurrentDate') or today_s
        if prev_s != today_s:
            self._flush_open_log(); open_h = open_minutes_by_day().get(prev_s, 0.0) / 60.0
            study_h = minutes_by_day().get(prev_s, 0.0) / 60.0
            self.D.update(CurrentDate=today_s, OpenUsedSec=0.0, PeriodUsed=[0.0,0.0], CategoryUsedSec={'Media':0.0,'Browser':0.0,'Game':0.0}, Paused=False, LastSummaryDate=prev_s); emg_set(**self.D)
            if not silent:
                show_msg('📊 ملخص يوم %s:\n🔓 الساعات المفتوحة: %.1f ساعة\n📚 ساعات المذاكرة: %.1f ساعة' % (prev_s, open_h, study_h))
        if not emg_active():
            self._flush_open_log(); emg_set(Active=False); self.active = False; self.timer.stop()
            close_full_app_window(); UIREF['lock_win'] = None
            try: self.pill.hide(); self.pill.deleteLater()
            except Exception: pass
            try: self.enforcer.stop_evt.set()
            except Exception: pass
            restore_all(); stop_focus(False)
            if not silent: show_msg('🎉 انتهت مدة وضع الامتحانات الطارئ بنجاح! ربنا يوفقك.')
            self.close(); QtWidgets.QApplication.instance().exit(0); return True
        return False

    def update_ui(self):
        info = emg_day_info(self.D); rem, lim = emg_remaining_open_sec(self.D)
        self.l_day.setText('🚨 وضع الامتحانات الطارئ — اليوم %d من %d' % (info['day_num'], info['total_days']))
        if self.D.get('Prayer'):
            self.l_state.setText('🕌 وقت الصلاة والورد (لا يُخصم من الـ 6 ساعات)')
            self.l_time.setText(fmt_time(max(0.0, EMG_PRAYER_SEC - float(self.D.get('PrayerElapsed', 0.0)))))
            self.btn_pray.setText('▶ رجعت من الصلاة')
        elif self.D.get('Paused'):
            self.l_state.setText('🔓 القفل متوقف مؤقتاً — جاري خصم الرصيد')
            self.l_time.setText(fmt_time(rem))
            self.btn_pray.setText('🕌 صلاة + ورد (15 د)')
        else:
            self.l_state.setText('🔒 مقفول 24 ساعة — المتصفح ممنوع')
            self.l_time.setText(fmt_time(rem))
            self.btn_pray.setText('🕌 صلاة + ورد (15 د)')
        now_i = emg_period(); lines = []
        for i, nm in enumerate(('الفترة الأولى 12ص - 11:59ص', 'الفترة التانية 12م - 11:59م')):
            cap = emg_period_cap(self.D, i)
            lines.append('%s %s: باقي %s من %s' % ('◀' if i == now_i else '•', nm, fmt_time(max(0.0, cap - emg_period_used(self.D, i))), fmt_time(cap)))
        used = self.D.get('CategoryUsedSec') or {}; caps = self.D.get('CategoryCaps') or {}
        for k, nm in (('Game', '🎮 الألعاب'), ('Media', '🎬 الفيديو والصوت'), ('Browser', '🌐 المتصفح')):
            total = float(caps.get(k, 0)); left = max(0.0, total - float(used.get(k, 0)))
            lines.append('%s: باقي %s من %s' % (nm, fmt_time(left), fmt_time(total)))
        self.l_sub.setText('\n'.join(lines))
        self.btn_skip.setEnabled(self.D.get('SkipDay') != dtm.date.today().isoformat())
        self.btn_pause_lock.setEnabled(not self.D.get('Paused') and not self.D.get('Prayer') and rem > 0)
        self.btn_resume_lock.setEnabled(bool(self.D.get('Paused')))

    def tick(self):
        if not self.active: return
        try:
            now = time.monotonic(); dt = min(5.0, max(0.0, now - self.last)); self.last = now
            dt_now = dtm.datetime.now(); self.l_clock.setText('🕒 ' + fmt_12h(dt_now.hour, dt_now.minute, dt_now.second))
            if self.rollover_check(): return
            if self.D.get('Prayer'):
                self.D['PrayerElapsed'] = float(self.D.get('PrayerElapsed', 0.0)) + dt
                if self.D['PrayerElapsed'] >= EMG_PRAYER_SEC:
                    self.D.update(Prayer=False, PrayerElapsed=0.0); emg_set(**self.D); self._apply_enf_state(); play_alert(2)
            elif self.D.get('Paused'):
                caps=self.D.setdefault('CategoryCaps',{'Media':9000,'Browser':7200,'Game':7200})
                used=self.D.setdefault('CategoryUsedSec',{'Media':0.0,'Browser':0.0,'Game':0.0})
                active_cat=None
                if psutil:
                    try:
                        hwnd=ctypes.windll.user32.GetForegroundWindow(); pid=ctypes.wintypes.DWORD()
                        ctypes.windll.user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
                        if pid.value:
                            st={'GameFolders':self.D.get('GameFolders',[]),'GameExePaths':self.D.get('GameExePaths',[]),'BrowserExePaths':self.D.get('BrowserExePaths',[]),'MediaExePaths':self.D.get('MediaExePaths',[]),'MediaFolders':self.D.get('MediaFolders',[])}
                            active_cat=_emg_category(psutil.Process(pid.value),st)
                    except Exception: pass
                if not active_cat or float(used.get(active_cat,0))>=float(caps.get(active_cat,0)):
                    active_cat=next((c for c in ('Media','Browser','Game') if float(used.get(c,0))<float(caps.get(c,0))),None)
                if active_cat: used[active_cat]=min(float(caps.get(active_cat,0)),float(used.get(active_cat,0))+dt)
                lim = min(EMG_MAX_OPEN_SEC, max(60, int(self.D.get('DailyOpenLimitSec') or EMG_MAX_OPEN_SEC)))
                self.D['OpenUsedSec'] = min(float(lim), float(self.D.get('OpenUsedSec', 0.0)) + dt)
                pu = list(self.D.get('PeriodUsed') or [0.0, 0.0]); pu[emg_period()] += dt; self.D['PeriodUsed'] = pu
                self.open_log_acc += dt; self.rem30_acc += dt
                if self.open_log_acc >= 60.0: self._flush_open_log()
                if self.rem30_acc >= EMG_REMIND_SEC:
                    self.rem30_acc = 0.0
                    if not is_fullscreen_or_game():
                        play_alert(3); notify_user(self, 'Riwaq', '⏰ عدى نصف ساعة من وقت الفتح!'); show_msg('⏰ عدى نصف ساعة من وقت الفتح — يلا نرجع للمذاكرة!')
                if emg_remaining_open_sec(self.D)[0] <= 0:
                    self._flush_open_log(); self.D['Paused'] = False; emg_set(**self.D); self._apply_enf_state(); play_alert(3)
                    show_msg('⏳ انتهى رصيد الفترة دي! تم تشغيل القفل تلقائياً.')
            if int(self.D.get('CancelStage', 0)) == 1:
                self.D['CancelElapsed'] = float(self.D.get('CancelElapsed', 0.0)) + dt
                target_c = float(self.D.get('CancelTarget') or WAIT_EMG_CANCEL)
                left_c = max(0.0, target_c - self.D['CancelElapsed'])
                m_cnt = int(self.D.get('CancelMistakes', 0))
                m_txt = (' — غلطة %d من %d' % (m_cnt, MAX_CODE_MISTAKES)) if m_cnt > 0 else ''
                self.l_cancel.setText('◆ الأكواد الخمسة بعد %s%s ◆' % (fmt_time(left_c), m_txt)); self.l_link.setText('تراجع عن طلب الإلغاء')
                if left_c <= 0 and not self.in_code:
                    self.in_code = True; ok_all = True; failed_idx = 1
                    for idx_c in range(1, 6):
                        if not show_code_challenge(self, new_secret_code(), 'الكود %d من 5 — 10 ثواني' % idx_c):
                            ok_all = False; failed_idx = idx_c; break
                    self.in_code = False
                    if ok_all: self._end_emergency('✔ تم إلغاء الوضع الطارئ وإرجاع كل الإعدادات.'); return
                    mistakes = m_cnt + 1
                    if mistakes >= MAX_CODE_MISTAKES:
                        self.D.update(CancelStage=1, CancelElapsed=0.0, CancelTarget=float(WAIT_EMG_CANCEL), CancelMistakes=0)
                        emg_set(**self.D)
                        show_msg('❌ غلطت %d مرات (عند كود %d)! رجعت ساعة الانتظار كاملة من الأول.' % (MAX_CODE_MISTAKES, failed_idx), 'warning')
                    else:
                        self.D.update(CancelStage=1, CancelElapsed=target_c, CancelTarget=target_c + PENALTY_WAIT_SEC, CancelMistakes=mistakes)
                        emg_set(**self.D)
                        show_msg('⚠ غلطت أو فاتك كود %d (غلطة %d من %d) — اتضاف 5 دقايق انتظار!' % (failed_idx, mistakes, MAX_CODE_MISTAKES), 'warning')
            else:
                self.l_cancel.setText(''); self.l_link.setText(T('طلب إلغاء طارئ (ساعة + 5 أكواد)'))
            if getattr(self, 'pill', None):
                rem_p, _ = emg_remaining_open_sec(self.D)
                if self.D.get('Prayer'):
                    self.pill.sync('🕌', fmt_time(max(0.0, EMG_PRAYER_SEC - float(self.D.get('PrayerElapsed', 0.0)))), N['Purple'])
                elif self.D.get('Paused'):
                    self.pill.sync('🔓', fmt_time(rem_p), N['Orange'])
                else:
                    self.pill.sync('🚨', fmt_time(rem_p), N['Red'])
            key = _ADHAN_FIRED.get('key')
            if key and key != self._adhan_seen:
                self._adhan_seen = key
                if not self.D.get('Prayer'): self.prayer_click(); play_alert(2)
            self.update_ui()
            self.tick_n += 1
            if self.tick_n % 3 == 0: check_alarms_tick(self); check_adhan_tick(self)
            if self.tick_n % 10 == 0: emg_set(**self.D)
            if self.tick_n % 4 == 0: ensure_watchdog()
        except Exception as e: dbg('emg tick %r' % e)

    def run(self): self.show(); self.fit(); self.timer.start(350); QtWidgets.QApplication.instance().exec(); self.tray.stop(); return self.launch_study

def start_lock(st, resuming):
    apply_qapp_style(); save_state(st)
    if not SAFE: reg_set(RUN_KEY, RUN_NAME, subprocess.list2cmdline(self_cmd('--resume')), winreg.REG_SZ if winreg else None)
    apply_system_restrictions(); ensure_watchdog(); LockWindow(st, resuming).run()

def run_emergency_loop():
    apply_qapp_style()
    if not SAFE: reg_set(RUN_KEY, RUN_NAME, subprocess.list2cmdline(self_cmd('--resume')), winreg.REG_SZ if winreg else None)
    ensure_watchdog()
    while emg_active() and emg_day_info()['started']:
        study_s = EmergencyLockWindow().run()
        if study_s:
            start_lock(study_s, False)
            continue
        break

def fatal(msg): ensure_qapp(); QtWidgets.QMessageBox.critical(None, APP_NAME, msg)

def do_restore():
    ensure_qapp()
    if emg_active() and not ctypes.windll.user32.GetSystemMetrics(67):
        QtWidgets.QMessageBox.warning(None, APP_NAME, 'القفل مايتلغيش من هنا. استخدم طلب الإلغاء جوه البرنامج.'); return
    if psutil:
        for p in psutil.process_iter(['pid', 'cmdline']):
            try:
                if p.pid != os.getpid() and any(SELF.lower() == os.path.abspath(a).lower() for a in (p.info.get('cmdline') or [])[1:2] if a): p.kill()
            except Exception: pass
    emg_set(Active=False); restore_all(); remove_browser_policies(); restore_system_restrictions()
    QtWidgets.QMessageBox.information(None, APP_NAME, 'تم إلغاء القفل وإرجاع كل إعدادات النظام.')

def run_main():
    ensure_qapp(); apply_qapp_style()
    if not START_TRAY:
        try: show_welcome_if_needed(None)
        except Exception: pass
    tray_flag = START_TRAY
    while True:
        apply_qapp_style(); form = MainForm(start_in_tray=tray_flag)
        if not form.valid: break
        result, force_exited = form.run()
        if getattr(form, 'restart', False): tray_flag = False; continue
        if getattr(form, 'launch_emergency', False): run_emergency_loop(); tray_flag = False; continue
        if force_exited or not result: break
        start_lock(result, False); tray_flag = False
def self_cmd(*args):
    if getattr(sys, 'frozen', False):
        return [sys.executable, *args]
    return [sys.executable, os.path.abspath(__file__), *args]

def restore_subjects():
    """لو قائمة المواد فاضية يرجّعها من البلاي ليستات المحفوظة (مرة واحدة بس)."""
    marker = P('subjects-restored.txt')
    if os.path.exists(marker): return
    cfg = load_json(SETTINGS_FILE, {}) or {}
    if cfg.get('Subjects'): return
    known = {'PLP7EJC_SR7tg': 'لغة عربية', 'PLLfLs-nzmsHY': 'لغة انجليزية', 'PLaO3G90YZaY4': 'علوم', 'PLQaaRoBs7Dgk': 'رياضيات', 'PLaKsNDw-Abp0': 'دراسات'}
    ids = []
    for name in ('playlist_cache.json', 'playlist_progress.json'):
        data = load_json(P(name), {}) or {}
        if isinstance(data, dict): ids += [k for k in data if k.startswith('PL') and k not in ids]
    if not ids: return
    cfg['Subjects'] = [dict(Name=known.get(i, 'مادة %d' % (n + 1)), Url='https://www.youtube.com/playlist?list=' + i, Min=50) for n, i in enumerate(ids)]
    if save_json(cfg, SETTINGS_FILE):
        with open(marker, 'w', encoding='utf-8') as f: f.write('ok')

def main():
    global SAFE
    if not IS_WIN: fatal('البرنامج ده بيشتغل على Windows بس.'); return
    if '--restore' in sys.argv: do_restore(); return
    if psutil is None: fatal('لازم تثبّت مكتبة psutil الأول:\n\npip install psutil'); return
    if '--watchdog' in sys.argv: run_watchdog(); return
    if not SAFE and not is_admin() and '--elevated' not in sys.argv:
        cmd = self_cmd(*(sys.argv[1:] + ['--elevated']))
        ctypes.windll.shell32.ShellExecuteW.restype = ctypes.c_void_p
        if (ctypes.windll.shell32.ShellExecuteW(None, 'runas', cmd[0], subprocess.list2cmdline(cmd[1:]), None, 1) or 0) > 32: return
    if not APP_DIR: fatal('مش لاقي مجلد أقدر أحفظ فيه البيانات.'); return
    restore_subjects()
    init_prefs(); ensure_qapp()
    global PHONE_BRIDGE
    if PHONE_BRIDGE is None:
        PHONE_BRIDGE = PhoneBridge(APP_DIR)
        PHONE_BRIDGE.start_saved()
    if not create_mutex(MUTEX_MAIN): return
    state = load_json(STATE_FILE, None, backup=False)
    if state and state.get('Phase'):
        SAFE = SAFE or bool(state.get('Safe')); start_lock(state, True)
        if state.get('InEmergency') and emg_active(): run_emergency_loop()
        return
    if emg_active() and emg_day_info()['started']:
        run_emergency_loop()
        if not emg_active(): run_main()
        return
    if state: restore_all()
    if '--resume' in sys.argv: return
    if os.path.exists(BACKUP_FILE): restore_all()
    run_main()

if __name__ == '__main__':
    main()

            
