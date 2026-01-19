@echo off
REM Script batch pour exécuter hubspot_tray.py au démarrage de Windows
REM Ce script lance hubspot_login.py avec une icône systray permettant d'ouvrir le terminal/log

REM Changer vers le répertoire du script
cd /d "%~dp0"

REM Activer un environnement virtuel si vous en avez un (optionnel)
REM call venv\Scripts\activate.bat

REM Exécuter le script Python avec icône systray (pythonw.exe pour masquer la console)
REM Double-cliquez sur l'icône dans le systray pour ouvrir le terminal/log
pythonw hubspot_tray.py

REM Si pythonw ne fonctionne pas, essayer avec python normal
if errorlevel 1 (
    python hubspot_tray.py
)

REM Si python ne fonctionne pas non plus, essayer py
if errorlevel 1 (
    py hubspot_tray.py
)

REM Note: La fenêtre se fermera automatiquement car pythonw n'affiche pas de console
REM Double-cliquez sur l'icône HubSpot dans le systray pour ouvrir le terminal avec les logs
