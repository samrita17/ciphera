import time

_events = []

def log_event(msg: str):
    entry = {
        "event": msg,
        "time": round(time.time(), 2)
    }
    _events.append(entry)

    # ADD THIS LINE
    print(f"[EVENT] {msg}")

def get_events():
    return _events[-50:]
