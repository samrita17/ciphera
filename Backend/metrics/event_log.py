import time

EVENTS = []

def log_event(event: str):
    EVENTS.append({
        "event": event,
        "time": round(time.time(), 2)
    })

def get_events():
    return EVENTS[-50:]
