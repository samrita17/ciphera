/***********************************************************
 * GLOBAL STATE
 ***********************************************************/
let socket = null;
let sessionReady = false;
let currentMode = "lightweight";

// User ID from URL (?user=user1)
const params = new URLSearchParams(window.location.search);
const USER_ID = params.get("user") || "user1";

/***********************************************************
 * DOM ELEMENTS
 ***********************************************************/
const messagesContainer = document.getElementById("messagesContainer");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const modeBtn = document.getElementById("modeBtn");
const modeLabel = document.getElementById("modeLabel");
const backendFlow = document.getElementById("backendFlow");
const pqTransparency = document.getElementById("pqTransparency");

/***********************************************************
 * UI HELPERS
 ***********************************************************/
function addTextMessage(text, type) {
    const div = document.createElement("div");
    div.className = `message ${type}`;
    div.innerHTML = `<div class="message-bubble">${escapeHtml(text)}</div>`;
    messagesContainer.appendChild(div);
    scrollBottom();
}

function scrollBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.innerText = text;
    return div.innerHTML;
}

/***********************************************************
 * MODE BUTTON (KYBER 512 / 768)
 ***********************************************************/
function updateModeButton(pq) {
    modeLabel.textContent = pq.algorithm.toUpperCase();

    modeBtn.classList.remove("lightweight", "heavyweight");

    if (pq.algorithm === "Kyber512") {
        modeBtn.classList.add("lightweight");
    } else {
        modeBtn.classList.add("heavyweight");
    }
}

/***********************************************************
 * WEBSOCKET SESSION
 ***********************************************************/
function startSecureSession() {
    if (socket) {
        socket.close();
        socket = null;
    }

    sessionReady = false;
    messagesContainer.innerHTML = "";

    socket = new WebSocket(`ws://localhost:8000/ws/chat/${USER_ID}`);

    socket.onopen = () => {
        const context =
            currentMode === "lightweight"
                ? { battery: 15, network: "poor" }
                : { battery: 90, network: "good" };

        socket.send(JSON.stringify(context));
        console.log("[WS] Context sent:", context);
    };

    socket.onmessage = (event) => {
        // -------- CONTROL / TRANSPARENCY MESSAGE --------
        if (typeof event.data === "string") {
            const msg = JSON.parse(event.data);

            if (msg.type === "SESSION_READY") {
                sessionReady = true;

                const pq = msg.pq_mode;

                // 🔐 Update Kyber button
                updateModeButton(pq);

                // 🔎 Transparency output
                if (pqTransparency) {
                    pqTransparency.innerHTML = `
                        <div><strong>🔐 PQ Algorithm:</strong> ${pq.algorithm}</div>
                        <div><strong>🛡️ Security Level:</strong> ${pq.security_level}</div>
                        <div><strong>📌 Reason:</strong> ${pq.reason}</div>
                    `;
                }

                console.log("[WS] Session ready");
                console.log("PQ Transparency:", pq);

                fetchMetrics();
                fetchEvents();
            }
        }
        // -------- CHAT MESSAGE (PLAINTEXT) --------
        else {
            const reader = new FileReader();
            reader.onload = () => {
                addTextMessage(reader.result, "received");
            };
            reader.readAsText(event.data);
        }
    };

    socket.onclose = () => {
        sessionReady = false;
        console.log("[WS] Connection closed");
    };
}

/***********************************************************
 * SEND MESSAGE
 ***********************************************************/
function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || !sessionReady) return;

    socket.send(new TextEncoder().encode(text));
    addTextMessage(text, "sent");
    messageInput.value = "";
}

/***********************************************************
 * METRICS DASHBOARD
 ***********************************************************/
let handshakeChart = null;
let cpuChart = null;

function fetchMetrics() {
    fetch("http://localhost:8000/metrics")
        .then(res => res.json())
        .then(renderDashboard)
        .catch(console.error);
}

function renderDashboard(data) {
    if (handshakeChart) handshakeChart.destroy();
    if (cpuChart) cpuChart.destroy();

    handshakeChart = new Chart(
        document.getElementById("handshakeChart"),
        {
            type: "bar",
            data: {
                labels: ["Post-Quantum"],
                datasets: [{
                    label: "Handshake Time (ms)",
                    data: [data.pq_handshake_ms],
                }]
            }
        }
    );

    cpuChart = new Chart(
        document.getElementById("cpuChart"),
        {
            type: "bar",
            data: {
                labels: ["CPU %", "Memory (MB)", "Latency (ms)"],
                datasets: [{
                    label: "PQ Metrics",
                    data: [
                        data.pq_cpu_usage,
                        data.pq_memory_mb,
                        data.pq_message_latency_ms
                    ],
                }]
            }
        }
    );
}

/***********************************************************
 * EVENT LOGS
 ***********************************************************/
function fetchEvents() {
    fetch("http://localhost:8000/events")
        .then(res => res.json())
        .then(renderEventFlow)
        .catch(console.error);
}

function renderEventFlow(events) {
    if (!backendFlow) return;

    backendFlow.innerHTML = "";
    events.forEach(e => {
        const line = document.createElement("div");
        line.textContent = `• ${e.event}`;
        backendFlow.appendChild(line);
    });
}

/***********************************************************
 * EVENT LISTENERS
 ***********************************************************/
sendBtn.addEventListener("click", sendMessage);

messageInput.addEventListener("keypress", e => {
    if (e.key === "Enter") sendMessage();
});

modeBtn.addEventListener("click", () => {
    currentMode = currentMode === "lightweight" ? "heavyweight" : "lightweight";
    console.log("[MODE] Switched to", currentMode);

    // Restart session with new context
    startSecureSession();
});

/***********************************************************
 * INITIAL LOAD
 ***********************************************************/
modeBtn.classList.add("lightweight");
startSecureSession();
