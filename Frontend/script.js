/***********************************************************
 * GLOBAL STATE
 ***********************************************************/
let socket = null;
let sessionReady = false;
let currentMode = "lightweight";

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

// ---- TABLE CELLS ----
const pqHandshakeCell = document.getElementById("pqHandshake");
const pqLatencyCell   = document.getElementById("pqLatency");
const pqCpuCell       = document.getElementById("pqCpu");
const pqMemoryCell    = document.getElementById("pqMemory");

const tlsHandshakeCell = document.getElementById("tlsHandshake");
const tlsLatencyCell   = document.getElementById("tlsLatency");
const tlsCpuCell       = document.getElementById("tlsCpu");
const tlsMemoryCell    = document.getElementById("tlsMemory");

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
 * MODE BUTTON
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
  if (socket) socket.close();

  sessionReady = false;
  messagesContainer.innerHTML = "";

  socket = new WebSocket(`ws://localhost:8000/ws/chat/${USER_ID}`);

  socket.onopen = () => {
    const context =
      currentMode === "lightweight"
        ? { battery: 15, network: "poor" }
        : { battery: 90, network: "good" };

    socket.send(JSON.stringify(context));
  };

  socket.onmessage = (event) => {
    if (typeof event.data === "string") {
      const msg = JSON.parse(event.data);

      if (msg.type === "SESSION_READY") {
        sessionReady = true;
        const pq = msg.pq_mode;

        updateModeButton(pq);

        if (pqTransparency) {
          pqTransparency.innerHTML = `
            <div><strong>PQ Algorithm:</strong> ${pq.algorithm}</div>
            <div><strong>Security Level:</strong> ${pq.security_level}</div>
            <div><strong>Selection Reason:</strong> ${pq.reason}</div>
          `;
        }

        fetchMetrics();
        fetchEvents();
      }
    } else {
      const reader = new FileReader();
      reader.onload = () => addTextMessage(reader.result, "received");
      reader.readAsText(event.data);
    }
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
 * METRICS (LINE + TABLE)
 ***********************************************************/
let handshakeChart = null;
let cpuChart = null;

let timeLabels = [];
let cpuData = [];
let memoryData = [];
let latencyData = [];
let handshakeData = [];

const MAX_POINTS = 20;

function fetchMetrics() {
  fetch("http://localhost:8000/metrics")
    .then(res => res.json())
    .then(updateMetrics)
    .catch(err => console.error("[METRICS]", err));
}

function updateMetrics(data) {
  const now = new Date().toLocaleTimeString();

  // ---- CORRECT BACKEND KEYS ----
  const pqHandshake = data.pq_handshake_ms;
  const pqLatency   = data.pq_message_latency_ms;
  const pqCpu       = data.pq_cpu_usage;
  const pqMemory    = data.pq_memory_mb;

  // ---------------- TLS METRICS ----------------
  const tlsHandshake = data.tls_handshake_ms;
  const tlsLatency   = data.tls_message_latency_ms;
  const tlsCpu       = data.tls_cpu_usage;
  const tlsMemory    = data.tls_memory_mb;

  // ---- TABLE UPDATE ----
  if (pqHandshakeCell) pqHandshakeCell.textContent = pqHandshake?.toFixed(2) ?? "–";
  if (pqLatencyCell)   pqLatencyCell.textContent   = pqLatency?.toFixed(2) ?? "–";
  if (pqCpuCell)       pqCpuCell.textContent       = pqCpu?.toFixed(2) ?? "–";
  if (pqMemoryCell)    pqMemoryCell.textContent    = pqMemory?.toFixed(2) ?? "–";

  tlsHandshakeCell.textContent = tlsHandshake?.toFixed(2) ?? "–";
  tlsLatencyCell.textContent   = tlsLatency?.toFixed(2) ?? "–";
  tlsCpuCell.textContent       = tlsCpu?.toFixed(2) ?? "–";
  tlsMemoryCell.textContent    = tlsMemory?.toFixed(2) ?? "–";

  // ---- CHART BUFFERS ----
  timeLabels.push(now);
  handshakeData.push(pqHandshake);
  cpuData.push(pqCpu);
  memoryData.push(pqMemory);
  latencyData.push(pqLatency);

  if (timeLabels.length > MAX_POINTS) {
    timeLabels.shift();
    handshakeData.shift();
    cpuData.shift();
    memoryData.shift();
    latencyData.shift();
  }

  renderLineCharts();
}

function renderLineCharts() {

  const handshakeCtx = document.getElementById("handshakeChart");
  const cpuCtx = document.getElementById("cpuChart");

  // 🔥 FORCE DESTROY OLD CHARTS (BAR → LINE FIX)
  if (handshakeChart) {
    handshakeChart.destroy();
    handshakeChart = null;
  }

  if (cpuChart) {
    cpuChart.destroy();
    cpuChart = null;
  }

  // ---- CREATE LINE CHARTS ----
  handshakeChart = new Chart(handshakeCtx, {
    type: "line",
    data: {
      labels: timeLabels,
      datasets: [{
        label: "Handshake Time (ms)",
        data: handshakeData,
        tension: 0.3,
        borderWidth: 2,
        fill: false
      }]
    }
  });

  cpuChart = new Chart(cpuCtx, {
    type: "line",
    data: {
      labels: timeLabels,
      datasets: [
        { label: "CPU %", data: cpuData, tension: 0.3, borderWidth: 2, fill: false },
        { label: "Memory (MB)", data: memoryData, tension: 0.3, borderWidth: 2, fill: false },
        { label: "Latency (ms)", data: latencyData, tension: 0.3, borderWidth: 2, fill: false }
      ]
    }
  });
}


/***********************************************************
 * EVENT LOGS
 ***********************************************************/
function fetchEvents() {
  fetch("http://localhost:8000/events")
    .then(res => res.json())
    .then(renderEventFlow);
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
 * EVENTS
 ***********************************************************/
sendBtn.addEventListener("click", sendMessage);
messageInput.addEventListener("keypress", e => {
  if (e.key === "Enter") sendMessage();
});

modeBtn.addEventListener("click", () => {
  currentMode = currentMode === "lightweight" ? "heavyweight" : "lightweight";
  startSecureSession();
});

/***********************************************************
 * DASHBOARD DRAG RESIZE FEATURE
 ***********************************************************/
const dragHandle = document.getElementById("dragHandle");
const dashboardPanel = document.getElementById("dashboardPanel");
const chatWrapper = document.querySelector(".chat-scroll-wrapper");

let isDragging = false;

dragHandle.addEventListener("mousedown", () => {
  isDragging = true;
  document.body.style.cursor = "row-resize";
});

document.addEventListener("mousemove", (e) => {
  if (!isDragging) return;

  // Total window height
  const windowHeight = window.innerHeight;

  // Mouse Y position
  const mouseY = e.clientY;

  // Dashboard height = bottom portion
  const newDashboardHeight = windowHeight - mouseY;

  // Apply limits
  if (newDashboardHeight < 150 || newDashboardHeight > windowHeight * 0.8)
    return;

  dashboardPanel.style.height = `${newDashboardHeight}px`;
});

document.addEventListener("mouseup", () => {
  isDragging = false;
  document.body.style.cursor = "default";
});



/***********************************************************
 * INIT
 ***********************************************************/
modeBtn.classList.add("lightweight");
startSecureSession();
setInterval(fetchMetrics, 3000);