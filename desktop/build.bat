@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Riwaq desktop + phone bridge ===
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
  if errorlevel 1 goto fail
)
call .venv\Scripts\activate.bat
python -c "import PySide6, psutil, PyInstaller, websocket, qrcode" >nul 2>&1
if errorlevel 1 (
  python -m pip install -r requirements.txt
  if errorlevel 1 goto fail
)
pyinstaller --noconfirm --windowed --onedir --contents-directory _internal --name "Riwaq" --icon "riwaq.ico" --add-data "ui-background.png;." --add-data "riwaq.ico;." --hidden-import PySide6.QtMultimedia --hidden-import phone_bridge --collect-all qrcode riwaq.py
if errorlevel 1 goto fail
echo Build output: dist\Riwaq\Riwaq.exe plus dist\Riwaq\_internal\
if "%CI%"=="" pause
exit /b 0
:fail
echo Build failed. Existing .venv and installed packages were not deleted.
if "%CI%"=="" pause
exit /b 1
