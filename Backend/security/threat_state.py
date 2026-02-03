class ThreatState:
    def __init__(self):
        self.score = 0.0

    def add(self, value: float):
        self.score += value
        self.score = min(self.score, 10.0)

    def reset(self):
        self.score = 0