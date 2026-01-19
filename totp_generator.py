# totp_generator.py
import base64
import os
import getpass
import pyotp
import time
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend

IN_FILE = "totp_secret.enc"

def derive_key(password: bytes, salt: bytes, iterations: int = 390000) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations,
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(password))

def load_and_decrypt(filename: str, password: bytes) -> str:
    with open(filename, "rb") as fh:
        content = fh.read()
    try:
        salt_b64, ciphertext_b64 = content.split(b":", 1)
    except ValueError:
        raise ValueError("Encrypted file format invalid.")
    salt = base64.b64decode(salt_b64)
    ciphertext = base64.b64decode(ciphertext_b64)
    key = derive_key(password, salt)
    f = Fernet(key)
    secret = f.decrypt(ciphertext)
    return secret.decode("utf-8")

def get_totp_code(password: bytes = None) -> str:
    """
    Déchiffre le secret TOTP et retourne le code actuel.
    
    Args:
        password: Mot de passe pour déchiffrer le secret. Si None, lit depuis TOTP_PASSWORD env var.
    
    Returns:
        Le code TOTP actuel (string de 6 chiffres).
    """
    if password is None:
        password_str = os.environ.get("TOTP_PASSWORD")
        if not password_str:
            raise ValueError("TOTP_PASSWORD environment variable not set and no password provided.")
        password = password_str.encode("utf-8")
    
    secret = load_and_decrypt(IN_FILE, password)
    totp = pyotp.TOTP(secret)
    return totp.now()

def main():
    print("=== TOTP Code Generator ===")
    # Essayer d'abord depuis les variables d'environnement
    password_str = os.environ.get("TOTP_PASSWORD")
    if password_str:
        password = password_str.encode("utf-8")
        print("Using password from TOTP_PASSWORD environment variable.")
    else:
        password = getpass.getpass("Enter password to unlock TOTP secret: ").encode("utf-8")

    try:
        secret = load_and_decrypt(IN_FILE, password)
    except Exception as e:
        print("Failed to decrypt secret:", str(e))
        return

    # secret expected to be Base32 (no spaces)
    # create TOTP and show the code and time-left
    totp = pyotp.TOTP(secret)
    code = totp.now()
    remaining = totp.interval - (time.time() % totp.interval)
    print("Current TOTP code:", code)
    print(f"Expires in ~{int(remaining)} seconds")

if __name__ == "__main__":
    main()
