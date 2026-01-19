# Configuration du démarrage automatique - HubSpot AutoLogin

## Méthode recommandée : Raccourci dans le dossier Startup

### Option 1 : Utiliser le script automatique (Recommandé)

1. **Exécutez le script `setup_startup.bat`** :
   - Double-cliquez sur `setup_startup.bat`
   - Le script créera automatiquement un raccourci dans le dossier Startup
   - Le raccourci pointe vers `autorun_hidden.vbs` avec le bon répertoire de travail

### Option 2 : Création manuelle du raccourci

1. **Ouvrez le dossier Startup** :
   - Appuyez sur `Win + R`
   - Tapez : `shell:startup`
   - Appuyez sur Entrée

2. **Créez un raccourci** :
   - Clic droit dans le dossier → Nouveau → Raccourci
   - Chemin cible : `[Chemin complet vers votre dossier]\autorun_hidden.vbs`
   - Exemple : `C:\Projects\HubSpotautolog\autorun_hidden.vbs`
   - **Important** : Lors de la création du raccourci, cliquez sur "Propriétés" et définissez :
     - **Démarrer dans** : `[Chemin complet vers votre dossier]`
     - Exemple : `C:\Projects\HubSpotautolog`

## Méthode alternative : Copier tous les fichiers dans Startup

### ⚠️ Attention : Cette méthode fonctionne mais n'est pas recommandée

Si vous voulez mettre tous les fichiers dans le dossier Startup :

1. **Copiez tous les fichiers nécessaires** dans le dossier Startup :
   ```
   %APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
   ```
   
   Fichiers à copier :
   - `autorun_hidden.vbs` (ou `autorun.bat`)
   - `hubspot_tray.py`
   - `hubspot_login.py`
   - `totp_generator.py`
   - `encrypt_secret.py` (si nécessaire)
   - `.env` (fichier de configuration)
   - `totp_secret.enc` (si nécessaire)
   - Tous les autres fichiers Python nécessaires

2. **Les chemins relatifs fonctionneront** car :
   - `autorun.bat` utilise `cd /d "%~dp0"` qui change vers le répertoire du script
   - `autorun_hidden.vbs` utilise `WScript.ScriptFullName` pour obtenir le répertoire
   - Les scripts Python utilisent `Path(__file__).parent` pour obtenir le répertoire

### Pourquoi la méthode avec raccourci est meilleure

✅ **Avantages du raccourci** :
- Les fichiers restent dans leur dossier d'origine
- Plus facile à maintenir et mettre à jour
- Le répertoire de travail est correctement défini
- Pas besoin de copier tous les fichiers

❌ **Inconvénients de copier tous les fichiers** :
- Duplique tous les fichiers dans Startup
- Plus difficile à maintenir (mise à jour dans deux endroits)
- Encombre le dossier Startup
- Risque de désynchronisation entre les fichiers

## Vérification du démarrage automatique

1. **Redémarrez Windows** ou déconnectez-vous/reconnectez-vous
2. **Vérifiez que l'icône HubSpot apparaît dans le systray** (barre des tâches)
3. **Double-cliquez sur l'icône** pour ouvrir le terminal avec les logs

## Désactiver le démarrage automatique

1. Appuyez sur `Win + R`
2. Tapez : `shell:startup`
3. Supprimez le raccourci `HubSpot_AutoLogin.lnk` ou `autorun_hidden.vbs`

## Portabilité entre machines

### ✅ Les scripts sont déjà portables

Les scripts utilisent des chemins relatifs au fichier script lui-même :
- `autorun.bat` : `cd /d "%~dp0"` → Change vers le répertoire du script
- `autorun_hidden.vbs` : `WScript.ScriptFullName` → Obtient le répertoire du script
- `hubspot_tray.py` : `Path(__file__).parent` → Obtient le répertoire du script

### Pour déployer sur une autre machine

1. **Copiez tout le dossier** vers la nouvelle machine (n'importe où)
2. **Exécutez `setup_startup.bat`** sur la nouvelle machine
3. **Configurez les variables d'environnement** ou le fichier `.env`
4. **Installez les dépendances Python** : `pip install -r requirements.txt`

## Mise en place sur une nouvelle machine (Python installé)

Procédure recommandée :

1. Copiez tout le dossier sur la nouvelle machine.
2. Créez un environnement virtuel et installez les dépendances :
   ```
   py -3 -m venv .venv
   .\.venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```
3. (Optionnel) Regénérez le secret TOTP chiffré sur cette machine :
   ```
   python encrypt_secret.py
   ```
4. Lancez l'icône tray sans console :
   ```
   pythonw hubspot_tray.py
   ```
5. Activez le démarrage automatique :
   ```
   setup_startup.bat
   ```

Notes :
- Double-cliquez sur l'icône tray pour ouvrir le terminal de logs.
- Fermer la fenêtre de logs ne stoppe pas le programme (seul "Quitter" dans le tray l'arrête).
- Si vous lancez `python hubspot_tray.py`, fermer la console arrête l'app.

## Installation en un clic

Le script `install.bat` automatise :
- la création du venv,
- l'installation des dépendances,
- la génération optionnelle du secret TOTP,
- l'activation optionnelle du démarrage,
- le lancement optionnel du tray.

```
install.bat
```

Le raccourci créé dans Startup pointera vers le bon emplacement automatiquement, peu importe où le dossier est placé.

