@echo off
REM Script pour configurer le démarrage automatique de HubSpot AutoLogin
REM Ce script crée un raccourci dans le dossier Startup de Windows

echo ========================================
echo Configuration du demarrage automatique
echo ========================================
echo.

REM Obtenir le répertoire du script
set SCRIPT_DIR=%~dp0
set STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup

echo Repertoire du script: %SCRIPT_DIR%
echo Dossier Startup: %STARTUP_DIR%
echo.

REM Vérifier si PowerShell est disponible
where powershell >nul 2>&1
if %errorlevel% neq 0 (
    echo ERREUR: PowerShell n'est pas disponible sur ce systeme.
    echo.
    echo Solution alternative: Copiez manuellement le fichier suivant dans le dossier Startup:
    echo %SCRIPT_DIR%autorun_hidden.vbs
    echo.
    echo Ou utilisez le fichier autorun.bat
    pause
    exit /b 1
)

REM Créer le raccourci avec PowerShell
echo Creation du raccourci dans le dossier Startup...
powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%STARTUP_DIR%\HubSpot_AutoLogin.lnk'); $Shortcut.TargetPath = '%SCRIPT_DIR%autorun_hidden.vbs'; $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; $Shortcut.Description = 'HubSpot AutoLogin au demarrage'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo SUCCES! Le raccourci a ete cree.
    echo ========================================
    echo.
    echo Le script HubSpot AutoLogin sera lance automatiquement au demarrage de Windows.
    echo.
    echo Pour desactiver le demarrage automatique:
    echo 1. Appuyez sur Win+R
    echo 2. Tapez: shell:startup
    echo 3. Supprimez le raccourci "HubSpot_AutoLogin.lnk"
    echo.
) else (
    echo.
    echo ERREUR: Impossible de creer le raccourci.
    echo.
    echo Solution alternative: Copiez manuellement le fichier suivant dans le dossier Startup:
    echo %SCRIPT_DIR%autorun_hidden.vbs
    echo.
)

pause

