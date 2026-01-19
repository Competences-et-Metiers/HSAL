# encrypt_secret.py
import os
import base64
import getpass
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend

OUT_FILE = "totp_secret.enc"  # file that will contain salt + ciphertext

def derive_key(password: bytes, salt: bytes, iterations: int = 390000) -> bytes:
    """Derive a 32-byte key for Fernet from a password and salt."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations,
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(password))

def main():
    print("=== TOTP Secret Encryptor ===")
    # ask for the secret (allow spaces, user may paste the spaced secret)
    secret = input("Enter the TOTP secret (you can paste the spaced Base32 key): ").strip().replace(" ", "")
    if not secret:
        print("No secret provided. Exiting.")
        return

    password = getpass.getpass("Create a password to protect the secret: ").encode("utf-8")
    password_confirm = getpass.getpass("Confirm password: ").encode("utf-8")
    if password != password_confirm:
        print("Passwords do not match. Exiting.")
        return

    salt = os.urandom(16)  # store this with the file
    key = derive_key(password, salt)

    f = Fernet(key)
    ciphertext = f.encrypt(secret.encode("utf-8"))

    # save salt + ciphertext (both base64) to a single file
    with open(OUT_FILE, "wb") as fh:
        fh.write(base64.b64encode(salt) + b":" + base64.b64encode(ciphertext))

    print(f"Encrypted secret written to '{OUT_FILE}'. Keep this file safe.")
    print("You can now use totp_generator.py to get codes (it will ask for the password).")

if __name__ == "__main__":
    main()
