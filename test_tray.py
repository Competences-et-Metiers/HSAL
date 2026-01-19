# test_tray.py
# Script de test pour vérifier que le terminal s'ouvre correctement
import sys
from pathlib import Path
from hubspot_tray import open_terminal, LOG_FILE, SCRIPT_DIR

if __name__ == "__main__":
    print("Test de la fonction open_terminal()...")
    print(f"LOG_FILE: {LOG_FILE}")
    print(f"LOG_FILE existe: {LOG_FILE.exists()}")
    
    # Créer un fichier de test si nécessaire
    if not LOG_FILE.exists():
        LOG_FILE.write_text("Test log file\n", encoding='utf-8')
        print("Fichier log créé pour le test")
    
    # Tester la fonction
    try:
        open_terminal()
        print("Fonction open_terminal() appelée avec succès")
        print("Un terminal devrait s'ouvrir. Si ce n'est pas le cas, vérifiez tray_debug.txt")
    except Exception as e:
        print(f"Erreur lors de l'appel de open_terminal(): {e}")
        import traceback
        traceback.print_exc()

