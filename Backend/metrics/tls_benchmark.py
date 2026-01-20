import time
import psutil
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.backends import default_backend


def tls_like_benchmark():
    start = time.time()

    # Classical ECDH (TLS-style)
    private_key = x25519.X25519PrivateKey.generate()
    public_key = private_key.public_key()

    peer_private = x25519.X25519PrivateKey.generate()
    shared_secret = peer_private.exchange(public_key)

    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"tls-session",
        backend=default_backend()
    )
    session_key = hkdf.derive(shared_secret)

    handshake_time = (time.time() - start) * 1000
    cpu = psutil.cpu_percent(interval=0.1)

    return {
        "tls_handshake_ms": round(handshake_time, 2),
        "tls_cpu_usage": cpu
    }
