connections = {}

class Connection:
    def __init__(self, ws, cipher):
        self.ws = ws
        self.cipher = cipher
        self.features = None
        self.threat = None
