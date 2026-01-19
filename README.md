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
