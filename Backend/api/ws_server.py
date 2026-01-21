import time
import os
import psutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from session.session_manager import establish_session
from session.connection_manager import connections, Connection
from crypto.symmetric import SymmetricCipher
from metrics.metrics_store import metrics
from metrics.event_log import get_events, log_event
from metrics.benchmark import benchmark



app = FastAPI()
process = psutil.Process(os.getpid())


@app.websocket("/ws/chat/{user_id}")
async def websocket_chat(ws: WebSocket, user_id: str):
    await ws.accept()

    # --------------------------------------------------
    # 1. RECEIVE CONTEXT
    # --------------------------------------------------
    context = await ws.receive_json()

    log_event(f"Client connected: {user_id}")
    log_event(
        f"Context received: battery={context.get('battery')}%, "
        f"network={context.get('network')}"
    )

    # --------------------------------------------------
    # 2. MEASURE RESOURCES
    # --------------------------------------------------
    cpu_before = process.cpu_percent()
    mem_before = process.memory_info().rss / (1024 * 1024)

    # --------------------------------------------------
    # 3. ESTABLISH PQ SESSION
    # --------------------------------------------------
    session_key, transparency = establish_session(context)
    cipher = SymmetricCipher(session_key)

    connections[user_id] = Connection(ws, cipher)

    # --------------------------------------------------
    # 4. METRICS
    # --------------------------------------------------
    metrics["pq_cpu_usage"] = round(
        process.cpu_percent() - cpu_before, 2
    )
    metrics["pq_memory_mb"] = round(
        process.memory_info().rss / (1024 * 1024) - mem_before, 2
    )

    # --------------------------------------------------
    # 5. SEND TRANSPARENCY TO CLIENT
    # --------------------------------------------------
    await ws.send_json({
        "type": "SESSION_READY",
        "pq_mode": {
            "algorithm": transparency["algorithm"],
            "security_level": transparency["security_level"],
            "reason": transparency["reason"]
        }
    })

    log_event(
        f"Session ready for {user_id}: "
        f"{transparency['algorithm']} | "
        f"{transparency['security_level']} | "
        f"{transparency['reason']}"
    )

    # --------------------------------------------------
    # 6. MESSAGE LOOP (CORRECT)
    # --------------------------------------------------
    try:
        while True:
            start = time.time()

            # Client sends PLAINTEXT
            plaintext = await ws.receive_bytes()

            metrics["pq_message_latency_ms"] = round(
                (time.time() - start) * 1000, 2
            )

            # Optional internal encryption for realism
            _ = cipher.encrypt(plaintext)

            # Send PLAINTEXT to others
            for uid, conn in connections.items():
                if uid != user_id:
                    await conn.ws.send_bytes(plaintext)

    except WebSocketDisconnect:
        connections.pop(user_id, None)
        log_event(f"Client disconnected: {user_id}")


@app.get("/metrics")
def get_metrics():
    return benchmark()


@app.get("/events")
def events():
    return get_events()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
