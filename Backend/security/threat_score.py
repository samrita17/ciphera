import time

class ThreatScore:
    def __init__(self):
        self.score = 0.0
        self.last_update = time.time()

    def decay(self, half_life=30):
        """Exponential decay"""
        now = time.time()
        elapsed = now - self.last_update
        decay_factor = 0.5 ** (elapsed / half_life)
        self.score *= decay_factor
        self.last_update = now

    def add(self, value):
        self.decay()
        self.score += value
        self.score = min(self.score, 10)  # cap
