# hubspot_tray.py
# Script avec icône systray pour lancer hubspot_login.py et permettre d'ouvrir le terminal/log
import os
import sys
import subprocess
import threading
import time
from pathlib import Path

try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError:
    print("pystray et PIL sont requis. Installez-les avec: pip install pystray pillow")
    sys.exit(1)

# Chemins des fichiers
SCRIPT_DIR = Path(__file__).parent
LOG_FILE = SCRIPT_DIR / "hubspot_log.txt"
HUBSPOT_SCRIPT = SCRIPT_DIR / "hubspot_login.py"

# Processus Python en cours
python_process = None

def create_image():
    """Crée une icône simple pour le systray"""
    # Créer une image 64x64 avec un fond transparent
    image = Image.new('RGB', (64, 64), color='white')
    draw = ImageDraw.Draw(image)
    
    # Dessiner un simple cercle bleu pour représenter HubSpot
    draw.ellipse([16, 16, 48, 48], fill='#FF7A59', outline='#FF7A59', width=2)
    draw.text((20, 20), "HS", fill='white')
    
    return image

def open_log_file():
    """Ouvre le fichier log dans Notepad"""
    if LOG_FILE.exists():
        try:
            # Ouvrir avec Notepad
            os.startfile(str(LOG_FILE))
        except Exception as e:
            print(f"Erreur lors de l'ouverture du log: {e}")

def open_terminal():
    """Ouvre un terminal avec le log en lecture en temps réel"""
    try:
        # Log de débogage
        try:
            debug_file = SCRIPT_DIR / "tray_debug.txt"
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"open_terminal appelé: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        except:
            pass
        
        # Créer le fichier s'il n'existe pas
        if not LOG_FILE.exists():
            LOG_FILE.touch()
        
        log_path = str(LOG_FILE.absolute())
        
        # Méthode la plus simple et fiable : créer un script batch temporaire
        try:
            temp_bat = SCRIPT_DIR / "open_log_temp.bat"
            # Créer un script batch qui ouvre PowerShell avec le log
            # Échapper les apostrophes dans le chemin pour PowerShell
            log_path_ps = log_path.replace("'", "''")
            bat_content = f'''@echo off
title HubSpot Logs
cd /d "{SCRIPT_DIR}"
powershell -NoExit -Command "$content = Get-Content -Path '{log_path_ps}' -Tail 50 -ErrorAction SilentlyContinue; Write-Host $content; Write-Host ''; Write-Host '--- Logs en temps réel (Ctrl+C pour quitter) ---'; Get-Content -Path '{log_path_ps}' -Wait -Tail 50 -ErrorAction SilentlyContinue"
'''
            with open(temp_bat, 'w', encoding='utf-8') as f:
                f.write(bat_content)
            
            # Lancer le script batch dans une nouvelle console
            subprocess.Popen(
                [str(temp_bat)],
                creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0,
                cwd=str(SCRIPT_DIR)
            )
            
            # Nettoyer le fichier temporaire après un délai
            def cleanup():
                time.sleep(2)
                try:
                    if temp_bat.exists():
                        temp_bat.unlink()
                except:
                    pass
            
            threading.Thread(target=cleanup, daemon=True).start()
            return
            
        except Exception as e1:
            pass
        
        # Méthode alternative : utiliser start avec cmd
        try:
            log_path_escaped = log_path.replace('"', '""')
            cmd = f'start "HubSpot Logs" cmd /k "powershell -NoExit -Command \\"Get-Content -Path \\\\\\\"{log_path_escaped}\\\\\\\" -Wait -Tail 50\\""'
            subprocess.Popen(cmd, shell=True)
            return
        except Exception as e2:
            pass
        
        # Méthode de secours : ouvrir cmd simple
        try:
            subprocess.Popen(
                ['cmd', '/k', f'type "{log_path}"'],
                creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
            )
            return
        except Exception as e3:
            pass
        
        # Dernier recours : ouvrir avec Notepad
        open_log_file()
        
    except Exception as e:
        # Dernier recours : ouvrir avec Notepad
        try:
            open_log_file()
        except Exception as e2:
            # Écrire l'erreur dans un fichier de débogage si possible
            try:
                debug_file = SCRIPT_DIR / "tray_debug.txt"
                with open(debug_file, 'a', encoding='utf-8') as f:
                    import traceback
                    f.write(f"Erreur open_terminal: {e}\n{traceback.format_exc()}\n")
            except:
                pass

def run_hubspot_script():
    """Lance le script hubspot_login.py en arrière-plan"""
    global python_process
    
    # Créer le fichier log s'il n'existe pas
    if not LOG_FILE.exists():
        LOG_FILE.touch()
    
    # Écrire un message initial dans le log
    try:
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write(f"=== HubSpot AutoLogin démarré à {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            f.write(f"Lancement de {HUBSPOT_SCRIPT}...\n\n")
    except Exception as e:
        pass
    
    # Utiliser une méthode plus fiable pour rediriger la sortie avec pythonw
    # Problème: pythonw n'a pas de console, donc stdout/stderr doivent être redirigés explicitement
    try:
        log_path = str(LOG_FILE.absolute())
        
        # Lancer le script Python avec pythonw pour éviter la console
        pythonw_exe = sys.executable.replace('python.exe', 'pythonw.exe')
        if not os.path.exists(pythonw_exe):
            pythonw_exe = 'pythonw'
        
        # Méthode 1: Utiliser shell=True avec redirection explicite (plus fiable avec pythonw)
        try:
            # Sur Windows, utiliser cmd pour rediriger correctement
            # Utiliser -u pour unbuffered output (plus fiable avec pythonw)
            if sys.platform == 'win32':
                cmd = f'"{pythonw_exe}" -u "{HUBSPOT_SCRIPT}" >> "{log_path}" 2>&1'
                python_process = subprocess.Popen(
                    cmd,
                    shell=True,
                    cwd=str(SCRIPT_DIR),
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            else:
                # Sur Linux/Mac
                python_process = subprocess.Popen(
                    [pythonw_exe, '-u', str(HUBSPOT_SCRIPT)],
                    stdout=open(LOG_FILE, 'a', encoding='utf-8', buffering=1),
                    stderr=subprocess.STDOUT,
                    cwd=str(SCRIPT_DIR)
                )
            return
        except Exception as e1:
            pass
        
        # Méthode 2: Utiliser un fichier ouvert directement (si pythonw n'est pas disponible)
        # Utiliser -u pour unbuffered output
        try:
            log_file_handle = open(LOG_FILE, 'a', encoding='utf-8', buffering=1)  # Line buffering
            
            python_process = subprocess.Popen(
                [pythonw_exe, '-u', str(HUBSPOT_SCRIPT)],
                stdout=log_file_handle,
                stderr=subprocess.STDOUT,
                cwd=str(SCRIPT_DIR),
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            # Le fichier reste ouvert tant que le processus est actif
            return
        except Exception as e2:
            pass
        
        # Méthode 3: Essayer avec python normal (fallback)
        # Utiliser -u pour unbuffered output
        try:
            log_file_handle = open(LOG_FILE, 'a', encoding='utf-8', buffering=1)
            python_process = subprocess.Popen(
                [sys.executable, '-u', str(HUBSPOT_SCRIPT)],
                stdout=log_file_handle,
                stderr=subprocess.STDOUT,
                cwd=str(SCRIPT_DIR),
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            return
        except Exception as e3:
            # En cas d'erreur, écrire dans le log
            try:
                with open(LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"Erreur lors du lancement du script: {e3}\n")
                    import traceback
                    f.write(traceback.format_exc() + "\n")
            except:
                pass
        
    except Exception as e:
        # Dernier recours
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(f"Erreur générale lors du lancement: {e}\n")
                import traceback
                f.write(traceback.format_exc() + "\n")
        except:
            pass

def on_activate(icon, item):
    """Gère le clic sur l'icône"""
    try:
        # Log de débogage
        debug_file = SCRIPT_DIR / "tray_debug.txt"
        with open(debug_file, 'a', encoding='utf-8') as f:
            f.write(f"on_activate appelé: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        open_terminal()
    except Exception as e:
        try:
            debug_file = SCRIPT_DIR / "tray_debug.txt"
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"Erreur dans on_activate: {e}\n")
        except:
            pass

def setup_tray(icon):
    """Configure le menu de l'icône systray"""
    # L'item avec default=True est exécuté lors du double-clic sur l'icône
    menu = pystray.Menu(
        pystray.MenuItem("Ouvrir le terminal", open_terminal, default=True),
        pystray.MenuItem("Ouvrir le log", open_log_file),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quitter", lambda: icon.stop())
    )
    icon.menu = menu
    # Configurer le handler pour le double-clic/activation (sur certains systèmes)
    # Note: Sur Windows, le double-clic déclenche l'item default du menu
    # Mais on peut aussi essayer de définir on_activate directement
    try:
        icon.on_activate = on_activate
    except:
        # Si on_activate n'est pas supporté, on utilise uniquement le menu default
        pass

def main():
    """Fonction principale"""
    # Lancer le script HubSpot dans un thread séparé
    hubspot_thread = threading.Thread(target=run_hubspot_script, daemon=True)
    hubspot_thread.start()
    
    # Créer et afficher l'icône systray
    icon = pystray.Icon("HubSpot AutoLogin", create_image(), "HubSpot AutoLogin")
    setup_tray(icon)
    
    # Démarrer l'icône (bloquant)
    icon.run()

if __name__ == "__main__":
    main()

