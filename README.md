# HubSpot autologin script

## Description
This script allows the sales' dashboard to be launched and shown on a chrome browser
This was made to be added to Windows startup for the browser to be opened automatically upon session sign in.

## Process breakdown & used scripts
The `hubspot_login.py` script will open the browser, enter the email and password of the account while also clicking the necessary buttons/prompts to advance to the authentication process.

It utilizes the `totp_generator.py` script to generate the 2FA code for authentication.
This script also depends on the `totp_secret.enc` file that is generated using the `encrypt_secret.py` script once the user pastes the TOTP key inside the prompt.

## How to run

Before running, an .env file is require to load the credentials required for connection, make sure to set the following variables

```python
HUB_EMAIL
HUB_PASSWORD
TOTP_PASSWORD       #When generating a totp_secret.enc, a password is required.
                    #This value allows you to automate the auth process
                    # of generating the 2FA code
```

The scripts do not have parameters so you can just simply run them via python
```
python hubspot_login.py
python totp_generator.py
python encrypt_secret.py
```

## Portable setup (new machine with Python installed)

Recommended workflow:

1. Copy this entire folder to the new machine.
2. Create a virtual environment and install dependencies:

```
py -3 -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

3. (Optional) regenerate the encrypted TOTP secret on that machine:

```
python encrypt_secret.py
```

4. Start the tray app (no console window):

```
pythonw hubspot_tray.py
```

5. Enable Windows startup (creates a Startup shortcut):

```
setup_startup.bat
```

Notes:
- The tray icon opens a live log terminal on double-click.
- Closing the log terminal does not stop the tray app; only the tray Quit menu exits it.
- If you launch with `python hubspot_tray.py`, closing that console will terminate the tray.

## One-click install

You can run the installer to create the venv, install dependencies, optionally generate the TOTP secret, enable startup, and start the tray app:

```
install.bat
```
