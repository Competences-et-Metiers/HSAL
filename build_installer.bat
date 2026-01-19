@echo off
setlocal
REM Build the startup_status.exe and the Inno Setup installer.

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
    echo ERREUR: La compilation de startup_status.exe a echoue.
    exit /b 1
)

set "ISCC_EXE="
where iscc >nul 2>&1
if %errorlevel% equ 0 (
    for /f "delims=" %%I in ('where iscc 2^>nul') do (
        set "ISCC_EXE=%%I"
        goto :found_iscc
    )
)

if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC_EXE=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC_EXE=C:\Program Files\Inno Setup 6\ISCC.exe"
)

:found_iscc

if "%ISCC_EXE%"=="" (
    echo ERREUR: Inno Setup est introuvable.
    echo Installez Inno Setup, puis relancez ce script.
    exit /b 1
)

"%ISCC_EXE%" installer\HubSpotAutoLogin.iss
if %errorlevel% neq 0 (
    echo ERREUR: La compilation du setup.exe a echoue.
    exit /b 1
)

echo.
echo SUCCES! L'installer est dans dist_installer\HubSpotAutoLogin_Setup.exe
