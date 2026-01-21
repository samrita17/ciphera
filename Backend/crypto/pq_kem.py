import oqs

class PQSessionInitiator:
    def __init__(self, algorithm: str):
        self.kem = oqs.KeyEncapsulation(algorithm)

    def get_public_key(self):
        return self.kem.generate_keypair()

    def encapsulate(self, peer_public_key):
        return self.kem.encap_secret(peer_public_key)


class PQSessionResponder:
    def __init__(self, algorithm: str):
        self.kem = oqs.KeyEncapsulation(algorithm)

    def get_public_key(self):
        return self.kem.generate_keypair()

    def decapsulate(self, ciphertext):
        return self.kem.decap_secret(ciphertext)
