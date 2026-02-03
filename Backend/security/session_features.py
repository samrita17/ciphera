import time
from collections import deque

class SessionFeatures:
    def __init__(self):
        self.start_time = time.time()
        self.last_message_time = None

        self.message_count = 0
        self.message_sizes = []
        self.intervals = deque(maxlen=20)

        self.malformed_count = 0
        self.reconnect_count = 0

    def record_message(self, size: int):
        now = time.time()
        self.message_count += 1
        self.message_sizes.append(size)

        if self.last_message_time is not None:
            self.intervals.append(now - self.last_message_time)

        self.last_message_time = now

    def avg_rate(self):
        duration = max(time.time() - self.start_time, 1)
        return self.message_count / duration

    def avg_interval(self):
        if not self.intervals:
            return None
        return sum(self.intervals) / len(self.intervals)

    def max_size(self):
            return max(self.message_sizes) if self.message_sizes else 0