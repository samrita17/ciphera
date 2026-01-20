import socket
from session.session_manager import establish_session
from crypto.symmetric import SymmetricCipher

HOST = "127.0.0.1"
PORT = 9000

def run_server():
    print("\n[Server] Starting server...")
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(1)

    conn, addr = server.accept()
    print(f"[Server] Client connected from {addr}")

    context = {"battery": 90, "network": "good"}

    print("[Server] Establishing post-quantum session...")
    key_a, _ = establish_session(context)

    # DEMO-SAFE: share key
    conn.sendall(key_a)
    cipher = SymmetricCipher(key_a)

    print("[Server] Secure session established. Waiting for messages...\n")

    while True:
        data = conn.recv(4096)
        if not data:
            break

        decrypted = cipher.decrypt(data)
        print(f"[Server] Decrypted message: {decrypted.decode()}")

    print("\n[Server] Client disconnected.")
    conn.close()
    server.close()

if __name__ == "__main__":
    run_server()
