from session.session_manager import establish_session
from crypto.symmetric import SymmetricCipher
from metrics.benchmark import benchmark

if __name__ == "__main__":
    print("\n=== Lightweight Post-Quantum Messaging Demo ===\n")

    context = {
        "battery": 35,
        "network": "poor"
    }
    print("[Context]")
    print(f"    Battery Level: {context['battery']}%")
    print(f"    Network Quality: {context['network']}")

    print("[1] Establishing post-quantum session...")
    key_a, key_b = establish_session(context)
    print("Session keys match:", key_a == key_b)

    print("\n[2] Initializing symmetric encryption...")
    alice_cipher = SymmetricCipher(key_a)
    bob_cipher = SymmetricCipher(key_b)

    message = b"Hello from post-quantum secure messaging!"

    print("\n[3] Encrypting message...")
    encrypted = alice_cipher.encrypt(message)
    print("Encrypted:", encrypted.hex()[:60], "...")

    print("\n[4] Decrypting message...")
    decrypted = bob_cipher.decrypt(encrypted)
    print("Decrypted:", decrypted.decode())

    print("\n[5] Running performance benchmark...")
    benchmark()

    print("\n=== Demo Complete ===\n")
