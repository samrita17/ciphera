import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class SymmetricCipher:
    def __init__(self, key: bytes):
        self.aead = AESGCM(key)

    def encrypt(self, plaintext: bytes) -> bytes:
        nonce = os.urandom(12)
        return nonce + self.aead.encrypt(nonce, plaintext, None)

    def decrypt(self, data: bytes) -> bytes:
        return self.aead.decrypt(data[:12], data[12:], None)
