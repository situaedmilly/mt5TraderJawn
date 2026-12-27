const byId = (id) => document.getElementById(id);
let apiBase = new URLSearchParams(window.location.search).get("api") || "http://localhost:8000";

function safeText(value, fallback = "—") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}
function setConnection(state, label) {
  const el = byId("connection");
  el.className = "connection " + state;
  el.lastChild.textContent = " " + label;
}
function cell(value) {
  const td = document.createElement("td");
  td.textContent = safeText(value);
  return td;
}
function emptyRow(target, colspan, message) {
  target.replaceChildren();
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = colspan;
  td.className = "empty";
  td.textContent = message;
  tr.append(td);
  target.append(tr);
}
function pill(label, kind = "") {
  const el = document.createElement("span");
  el.className = "pill " + kind;
  el.textContent = safeText(label, "UNKNOWN").toUpperCase();
  return el;
}
async function get(path) {
  const response = await fetch(apiBase.replace(/\/$/, "") + path, { headers: { Accept: "application/json" } });
  if (!response.ok) throw new Error(path + " returned HTTP " + response.status);
  return response.json();
}
async function loadSignals() {
  const rows = await get("/signals?limit=25");
  byId("signal-count").textContent = rows.length;
  byId("signal-status").textContent = rows.length + " records";
  const body = byId("signals");
  if (!rows.length) return emptyRow(body, 5, "No stored signals.");
  body.replaceChildren();
  for (const item of rows) {
    const tr = document.createElement("tr");
    tr.append(
      cell(item.symbol_id),
      cell(item.direction),
      cell([item.entry_zone_low, item.entry_zone_high].filter(v => v != null).join(" – ")),
      cell(item.stop_price),
      cell(item.status)
    );
    body.append(tr);
  }
}
async function loadProposals() {
  const rows = await get("/proposals?limit=25");
  byId("proposal-count").textContent = rows.filter(x => x.proposal_status === "pending").length;
  byId("proposal-status").textContent = rows.length + " records";
  const list = byId("proposals");
  list.replaceChildren();
  if (!rows.length) {
    const p = document.createElement("p"); p.className = "empty"; p.textContent = "No stored proposals."; list.append(p); return;
  }
  for (const item of rows.slice(0, 8)) {
    const row = document.createElement("div"); row.className = "list-row";
    const copy = document.createElement("div");
    const strong = document.createElement("strong"); strong.textContent = safeText(item.order_type, "Proposal") + " · " + safeText(item.proposed_entry);
    const small = document.createElement("small"); small.textContent = "Risk field: " + safeText(item.risk_percent) + "% · Signal " + safeText(item.signal_id, "").slice(0, 8);
    copy.append(strong, small); row.append(copy, pill(item.proposal_status, item.proposal_status === "rejected" ? "bad" : item.proposal_status === "pending" ? "warn" : "")); list.append(row);
  }
}
async function loadHeartbeats() {
  const rows = await get("/heartbeats?limit=25");
  const latest = new Map();
  for (const item of rows) {
    const current = latest.get(item.service_name);
    if (!current || new Date(item.heartbeat_at) > new Date(current.heartbeat_at)) latest.set(item.service_name, item);
  }
  const values = [...latest.values()];
  byId("heartbeat-count").textContent = values.filter(x => String(x.status).toLowerCase() === "healthy").length;
  byId("heartbeat-status").textContent = values.length + " services";
  const list = byId("heartbeats"); list.replaceChildren();
  if (!values.length) {
    const p = document.createElement("p"); p.className = "empty"; p.textContent = "No heartbeat records. Absence of a heartbeat is not proof of service failure."; list.append(p); return;
  }
  for (const item of values) {
    const row = document.createElement("div"); row.className = "list-row";
    const copy = document.createElement("div");
    const strong = document.createElement("strong"); strong.textContent = safeText(item.service_name);
    const small = document.createElement("small"); small.textContent = safeText(item.instance_name) + " · " + safeText(item.heartbeat_at);
    copy.append(strong, small);
    const status = String(item.status || "unknown").toLowerCase();
    row.append(copy, pill(status, status === "healthy" ? "" : "warn")); list.append(row);
  }
}
async function connect() {
  setConnection("pending", "CONNECTING");
  try {
    await get("/health");
    const results = await Promise.allSettled([loadSignals(), loadProposals(), loadHeartbeats()]);
    const failed = results.filter(x => x.status === "rejected");
    if (failed.length) throw failed[0].reason;
    setConnection("online", "API CONNECTED");
  } catch (error) {
    setConnection("offline", "API UNAVAILABLE");
    byId("signal-status").textContent = "Unavailable";
    byId("proposal-status").textContent = "Unavailable";
    byId("heartbeat-status").textContent = "Unavailable";
    console.error("Trading workspace connection failed:", error);
  }
}
byId("api-url").value = apiBase;
byId("api-form").addEventListener("submit", (event) => {
  event.preventDefault();
  apiBase = byId("api-url").value.trim().replace(/\/$/, "");
  connect();
});
function updateClock() {
  const now = new Date();
  byId("clock").textContent = now.toLocaleTimeString();
  byId("date-label").textContent = now.toLocaleDateString(undefined, { weekday: "long", year: "numeric", month: "long", day: "numeric" });
}
updateClock();
setInterval(updateClock, 1000);
connect();
