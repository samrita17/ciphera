import socket
from crypto.symmetric import SymmetricCipher

HOST = "127.0.0.1"
PORT = 9000

def run_client():
    print("\n[Client] Connecting to server...")
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    # DEMO-SAFE: receive shared key
    session_key = client.recv(32)
    cipher = SymmetricCipher(session_key)

    print("[Client] Secure session established.")
    print("Type messages. Press Ctrl+C to exit.\n")

    try:
        while True:
            msg = input("You: ").encode()
            encrypted = cipher.encrypt(msg)
            client.sendall(encrypted)
    except KeyboardInterrupt:
        print("\n[Client] Exiting.")

    client.close()

if __name__ == "__main__":
    run_client()
