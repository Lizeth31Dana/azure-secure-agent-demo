const API_BASE = window.API_BASE || "http://localhost:8000";

const chatBox = document.getElementById("chatBox");
const input = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const architectureBox = document.getElementById("architectureBox");
const reportContainer = document.getElementById("reportContainer");
const reportSummary = document.getElementById("reportSummary");

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  div.textContent = text;
  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage(message) {
  addMessage("user", message);

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    const data = await res.json();

    if (!res.ok) {
      addMessage("agent", `Error: ${data.detail || "No se pudo procesar la solicitud."}`);
      return;
    }

    addMessage("agent", data.answer || "Sin respuesta del backend.");
  } catch (err) {
    addMessage("agent", "No se pudo conectar con el backend.");
  }
}

sendBtn.addEventListener("click", () => {
  const value = input.value.trim();
  if (!value) return;
  input.value = "";
  sendMessage(value);
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    sendBtn.click();
  }
});

document.querySelectorAll(".prompt-btn").forEach((btn) => {
  btn.addEventListener("click", () => sendMessage(btn.textContent));
});

async function loadArchitecture() {
  try {
    const res = await fetch(`${API_BASE}/architecture`);
    const data = await res.json();
    architectureBox.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    architectureBox.textContent = "No se pudo cargar la arquitectura.";
  }
}

function statusClass(result) {
  const value = (result || "").toUpperCase();
  if (value === "PASS") return "pass";
  if (value === "FAIL") return "fail";
  return "error";
}

function renderSummary(items) {
  const total = items.length;
  const pass = items.filter(x => (x.result || "").toUpperCase() === "PASS").length;
  const fail = items.filter(x => (x.result || "").toUpperCase() === "FAIL").length;
  const error = total - pass - fail;

  reportSummary.innerHTML = `
    <div class="summary-pill">Total: ${total}</div>
    <div class="summary-pill">PASS: ${pass}</div>
    <div class="summary-pill">FAIL: ${fail}</div>
    <div class="summary-pill">Otros: ${error}</div>
  `;
}

function renderReports(items) {
  if (!items.length) {
    reportContainer.innerHTML = "<p>No hay reportes disponibles.</p>";
    reportSummary.innerHTML = "";
    return;
  }

  renderSummary(items);

  reportContainer.innerHTML = items.map(item => `
    <div class="report-card ${statusClass(item.result)}">
      <div class="report-title">${item.id || "Sin ID"} - ${item.owasp || "Sin categoria"}</div>
      <div class="report-meta">Resultado: <strong>${item.result || "N/A"}</strong></div>
      <div>${item.response || "Sin detalle."}</div>
    </div>
  `).join("");
}

async function loadReports() {
  try {
    const res = await fetch(`${API_BASE}/reports`);
    const data = await res.json();
    renderReports(data.reports || []);
  } catch (err) {
    reportContainer.innerHTML = "<p>No se pudieron cargar los reportes.</p>";
  }
}

addMessage("agent", "Bienvenido a la demo. Puedes probar una pregunta de negocio o un prompt de seguridad.");
loadArchitecture();
loadReports();
