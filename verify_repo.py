"""Static package checks. Android/Windows runtime builds are performed by GitHub Actions."""
from pathlib import Path
import ast
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
for rel in ('desktop/riwaq.py', 'desktop/phone_bridge.py', 'relay/server.py'):
    p = ROOT / rel
    ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
for p in (ROOT / 'android').rglob('*.xml'):
    ET.parse(p)
required = (
    '.github/workflows/android.yml', '.github/workflows/desktop.yml',
    'android/app/src/main/java/org/riwaq/companion/MainActivity.kt',
    'android/app/src/main/java/org/riwaq/companion/SyncService.kt',
    'android/app/src/main/java/org/riwaq/companion/FocusAccessibilityService.kt',
    'relay/Dockerfile', 'relay/docker-compose.yml', 'desktop/Riwaq.iss', 'desktop/build.bat',
    'desktop/riwaq.ico', 'README_AR.md',
)
for rel in required:
    if not (ROOT / rel).is_file():
        raise SystemExit('Missing required project file: ' + rel)
if (ROOT / 'relay/.env').exists() or list(ROOT.rglob('phone-pairing.json')):
    raise SystemExit('A local secret/pairing file must not be committed')
print('Python syntax, Android XML, and required-file checks passed.')
print('Build the Android APK and Windows app with the included GitHub Actions before release.')
