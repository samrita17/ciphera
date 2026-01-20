import time
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from crypto.pq_kem import PQSessionInitiator, PQSessionResponder
from policy.context_policy import choose_pq_algorithm
from metrics.metrics_store import metrics
from metrics.event_log import log_event


def derive_session_key(shared_secret: bytes) -> bytes:
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"pq-chat-session",
        backend=default_backend()
    ).derive(shared_secret)


def establish_session(context: dict):
    log_event("PQ handshake started")
    start = time.time()

    # 🔍 Context-aware decision
    decision = choose_pq_algorithm(
        context["battery"],
        context["network"]
    )

    algorithm = decision["algorithm"]

    log_event(
        f"PQ mode selected: {algorithm} | "
        f"{decision['security_level']} | "
        f"Reason: {decision['reason']}"
    )

    # PQ KEM
    initiator = PQSessionInitiator(algorithm)
    responder = PQSessionResponder(algorithm)

    responder_pk = responder.get_public_key()
    ct, ss_i = initiator.encapsulate(responder_pk)
    responder.decapsulate(ct)

    key = derive_session_key(ss_i)

    metrics["pq_handshake_ms"] = round((time.time() - start) * 1000, 2)
    log_event("Session established")

    # ✅ CRITICAL: return decision (transparency)
    return key, decision
