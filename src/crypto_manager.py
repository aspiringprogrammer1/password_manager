import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class CryptoManager:
    def __init__(self):
        self.salt_file = 'data/salt.key'
        self.key = None

    def generate_key(self, master_password):
        """Generates a key from the master password using a salt."""
        password = master_password.encode()
        
        # Load or create salt
        if os.path.exists(self.salt_file):
            with open(self.salt_file, 'rb') as f:
                salt = f.read()
        else:
            salt = os.urandom(16)
            os.makedirs('data', exist_ok=True)
            with open(self.salt_file, 'wb') as f:
                f.write(salt)

        # Derive key using PBKDF2 (Standard for password hashing)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        self.key = base64.urlsafe_b64encode(kdf.derive(password))
        return self.key

    def encrypt_data(self, plain_text):
        """Encrypts a string."""
        if not self.key:
            raise ValueError("Key not loaded.")
        f = Fernet(self.key)
        return f.encrypt(plain_text.encode()).decode()

    def decrypt_data(self, encrypted_text):
        """Decrypts a string."""
        if not self.key:
            raise ValueError("Key not loaded.")
        f = Fernet(self.key)
        return f.decrypt(encrypted_text.encode()).decode()