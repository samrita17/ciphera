import time, os, psutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from session.session_manager import establish_session
from session.connection_manager import connections, Connection
from crypto.symmetric import SymmetricCipher
from metrics.metrics_store import metrics
from metrics.benchmark import benchmark
from metrics.event_log import log_event, get_events

from security.session_features import SessionFeatures
from security.threat_state import ThreatState
from security.threat_analyzer import traffic_anomaly_score

MAX_MESSAGE_SIZE = 8192  # 8KB safe limit

app = FastAPI()
process = psutil.Process(os.getpid())


@app.websocket("/ws/chat/{user_id}")
async def websocket_chat(ws: WebSocket, user_id: str):
    await ws.accept()

    context = await ws.receive_json()
    log_event(f"Client connected: {user_id}")
    log_event(f"Context: {context}")

    cpu_before = process.cpu_percent()
    mem_before = process.memory_info().rss / (1024 * 1024)

    key, transparency = establish_session(context)
    cipher = SymmetricCipher(key)

    conn = Connection(ws, cipher)
    conn.features = SessionFeatures()
    conn.threat = ThreatState()
    connections[user_id] = conn

    metrics["pq_cpu_usage"] = round(process.cpu_percent() - cpu_before, 2)
    metrics["pq_memory_mb"] = round(
        process.memory_info().rss / (1024 * 1024) - mem_before, 2
    )

    await ws.send_json({
        "type": "SESSION_READY",
        "pq_mode": transparency
    })

    log_event(f"Session ready for {user_id}")

    try:
        while True:
            start = time.time()

            plaintext = await ws.receive_bytes()

            
            size = len(plaintext)
            conn.features.record_message(size)
            log_event(f"Message received from {user_id}, size={size}")


            if size > MAX_MESSAGE_SIZE:
                conn.threat.add(3)
                log_event(f"Oversized message from {user_id}: {size} bytes")
                continue

            traffic_score = traffic_anomaly_score(conn.features)
            if traffic_score > 0:
                conn.threat.add(traffic_score)
                log_event(
                    f"Threat score update {user_id}: "
                    f"+{traffic_score}, total={conn.threat.score}"
                )

            if conn.threat.score >= 3:
                log_event(f"MEDIUM threat ({user_id})")
            if conn.threat.score >= 6:
                log_event(f"HIGH threat → re-handshake suggested ({user_id})")
            if conn.threat.score >= 8:
                log_event(
                    f"CRITICAL threat → Escalating to Kyber768 and re-handshake"
                )

                context["battery"] = 100
                context["network"] = "good"

                key, transparency = establish_session(context)
                conn.cipher = SymmetricCipher(key)
                conn.threat.reset()

                await ws.send_json({
                    "type": "SECURITY_ESCALATION",
                    "pq_mode": transparency
                })
            metrics["pq_message_latency_ms"] = round(
                (time.time() - start) * 1000, 2
            )

            for uid, other in connections.items():
                if uid != user_id:
                    await other.ws.send_bytes(plaintext)

    except WebSocketDisconnect:
        connections.pop(user_id, None)
        log_event(f"Client disconnected: {user_id}")


@app.get("/metrics")
def metrics_api():
    return benchmark()


@app.get("/events")
def events_api():
    return get_events()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
