@echo off
REM Build a simple .exe for the startup status UI using PyInstaller.

where py >nul 2>&1
if %errorlevel% neq 0 (
    echo ERREUR: Python est introuvable.
    exit /b 1
)

py -m PyInstaller --onefile --noconsole ^
    --add-data "autorun.bat;." ^
    --add-data "autorun_hidden.vbs;." ^
    --add-data "hubspot_tray.py;." ^
    --add-data "hubspot_login.py;." ^
    --add-data "totp_generator.py;." ^
    --add-data "encrypt_secret.py;." ^
    --add-data ".env;." ^
    --add-data "totp_secret.enc;." ^
    startup_status.py
if %errorlevel% neq 0 (
    echo ERREUR: La compilation a echoue. Verifiez que PyInstaller est installe.
    exit /b 1
)

echo.
echo SUCCES! L'executable est dans le dossier dist\startup_status.exe
