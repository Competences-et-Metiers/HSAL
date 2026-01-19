@echo off
setlocal

echo ========================================
echo HubSpot AutoLogin - One Click Install
echo ========================================
echo.

REM Move to script directory
cd /d "%~dp0"

REM Pick Python launcher if available
set "PYTHON_CMD="
where py >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON_CMD=py -3"
) else (
    where python >nul 2>&1
    if %errorlevel% equ 0 (
        set "PYTHON_CMD=python"
    )
)

if "%PYTHON_CMD%"=="" (
    echo ERREUR: Python est introuvable.
    echo Installez Python 3 puis relancez ce script.
    pause
    exit /b 1
)

REM Create venv if needed
if not exist ".venv\Scripts\activate.bat" (
    echo Creation de l'environnement virtuel...
    %PYTHON_CMD% -m venv .venv
    if %errorlevel% neq 0 (
        echo ERREUR: echec de creation du venv.
        pause
        exit /b 1
    )
)

REM Activate venv and install deps
call .venv\Scripts\activate.bat
echo Installation des dependances...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERREUR: echec d'installation des dependances.
    pause
    exit /b 1
)

echo.
set /p RUN_ENCRYPT="Generer le secret TOTP chiffre maintenant ? (o/n): "
if /i "%RUN_ENCRYPT%"=="o" (
    python encrypt_secret.py
)

echo.
set /p ENABLE_STARTUP="Activer le demarrage automatique Windows ? (o/n): "
if /i "%ENABLE_STARTUP%"=="o" (
    call setup_startup.bat
)

echo.
set /p START_TRAY="Lancer l'application tray maintenant ? (o/n): "
if /i "%START_TRAY%"=="o" (
    pythonw hubspot_tray.py
)

echo.
echo Installation terminee.
pause
