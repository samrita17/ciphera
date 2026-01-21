from typing import Dict
from fastapi import WebSocket

class Connection:
    def __init__(self, websocket: WebSocket, cipher):
        self.ws = websocket
        self.cipher = cipher

connections: Dict[str, Connection] = {}
