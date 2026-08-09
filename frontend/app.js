const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

const pageMeta = {
  overview: ["Complaint overview", "A clear view of reports, assignments and resolution progress."],
  report: ["Report a complaint", "Submit a structured campus issue for tracking and resolution."],
  browse: ["Browse complaints", "Filter reported issues by status, category and priority."],
  mine: ["My complaints", "Track complaints using the reporter email address."],
  admin: ["Resolution admin", "Assign staff, update status and record progress notes."],
};

function showToast(message, isError = false) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.className = `toast show${isError ? " error" : ""}`;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => { toast.className = "toast"; }, 3000);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    } catch (_) {}
    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

function dateText(value) {
  return new Date(value).toLocaleString();
}

function complaintCard(c, admin = false) {
  const updates = (c.updates || []).map(u => `
    <div class="timeline-item"><strong>${escapeHtml(u.updated_by)}</strong> · ${dateText(u.created_at)}<br>${escapeHtml(u.message)}</div>
  `).join("");

  return `
    <article class="complaint-card" data-id="${c.id}">
      <div class="card-top">
        <div>
          <h3>${escapeHtml(c.title)}</h3>
          <p>${escapeHtml(c.description)}</p>
        </div>
        <span class="pill status">${escapeHtml(c.status)}</span>
      </div>
      <div class="meta">
        <span class="pill">${escapeHtml(c.category)}</span>
        <span class="pill priority-${escapeHtml(c.priority)}">${escapeHtml(c.priority)}</span>
        <span class="pill">${escapeHtml(c.reported_by)}</span>
        ${c.assigned_to ? `<span class="pill">Assigned: ${escapeHtml(c.assigned_to)}</span>` : ""}
      </div>
      <div class="details">Reported ${dateText(c.created_at)} · ${escapeHtml(c.reporter_email)}</div>
      ${updates ? `<div class="timeline">${updates}</div>` : ""}
      ${admin ? adminControls(c) : ""}
    </article>
  `;
}

function adminControls(c) {
  return `
    <div class="admin-actions">
      <input class="assign-input" placeholder="Assign to staff" value="${escapeAttr(c.assigned_to || "")}" />
      <select class="status-select">
        ${["Open", "Assigned", "In Progress", "Resolved", "Reopened", "Closed"].map(s => `<option ${s === c.status ? "selected" : ""}>${s}</option>`).join("")}
      </select>
      <button class="secondary save-admin">Save</button>
    </div>
    <div class="admin-update">
      <input class="update-message" placeholder="Progress note" />
      <input class="update-by" placeholder="Updated by" />
      <button class="secondary add-update">Add update</button>
    </div>
    <div style="margin-top:8px;text-align:right"><button class="danger-btn delete-complaint">Delete</button></div>
  `;
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>'"]/g, (char) => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[char]));
}
function escapeAttr(value) { return escapeHtml(value); }

async function loadAll() {
  return api("/api/complaints");
}

async function loadOverview() {
  const complaints = await loadAll();
  $("#metricTotal").textContent = complaints.length;
  $("#metricOpen").textContent = complaints.filter(c => c.status === "Open").length;
  $("#metricProgress").textContent = complaints.filter(c => ["Assigned", "In Progress"].includes(c.status)).length;
  $("#metricResolved").textContent = complaints.filter(c => ["Resolved", "Closed"].includes(c.status)).length;

  const recent = complaints.slice(0, 5);
  $("#recentComplaints").className = "stack";
  $("#recentComplaints").innerHTML = recent.length ? recent.map(c => complaintCard(c)).join("") : '<div class="empty-state">No complaints yet.</div>';
}

async function loadBrowse() {
  const params = new URLSearchParams();
  if ($("#filterStatus").value) params.set("status", $("#filterStatus").value);
  if ($("#filterCategory").value) params.set("category", $("#filterCategory").value);
  if ($("#filterPriority").value) params.set("priority", $("#filterPriority").value);
  const complaints = await api(`/api/complaints?${params.toString()}`);
  $("#browseList").className = "complaint-list";
  $("#browseList").innerHTML = complaints.length ? complaints.map(c => complaintCard(c)).join("") : '<div class="empty-state">No complaints found.</div>';
}

async function loadMine() {
  const email = $("#mineEmail").value.trim();
  if (!email) return showToast("Enter your reporter email.", true);
  const params = new URLSearchParams({ reporter_email: email });
  const complaints = await api(`/api/complaints?${params.toString()}`);
  $("#mineList").className = "complaint-list";
  $("#mineList").innerHTML = complaints.length ? complaints.map(c => complaintCard(c)).join("") : '<div class="empty-state">No complaints found for this email.</div>';
}

async function loadAdmin() {
  const complaints = await loadAll();
  $("#adminList").className = "complaint-list";
  $("#adminList").innerHTML = complaints.length ? complaints.map(c => complaintCard(c, true)).join("") : '<div class="empty-state">No complaints available.</div>';
}

$$('.nav-item').forEach(button => {
  button.addEventListener('click', async () => {
    const view = button.dataset.view;
    $$('.nav-item').forEach(x => x.classList.toggle('active', x === button));
    $$('.view').forEach(x => x.classList.toggle('active', x.id === `view-${view}`));
    $("#pageTitle").textContent = pageMeta[view][0];
    $("#pageSubtitle").textContent = pageMeta[view][1];
    try {
      if (view === 'overview') await loadOverview();
      if (view === 'browse') await loadBrowse();
      if (view === 'admin') await loadAdmin();
    } catch (error) { showToast(error.message, true); }
  });
});

$("#complaintForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const formElement = event.currentTarget;
  const form = new FormData(formElement);
  const payload = {
    title: form.get("title"),
    description: form.get("description"),
    category: form.get("category"),
    priority: form.get("priority"),
    reported_by: form.get("reported_by"),
    reporter_email: form.get("reporter_email"),
  };
  try {
    await api("/api/complaints", { method: "POST", body: JSON.stringify(payload) });
    formElement.reset();
    showToast("Complaint submitted successfully.");
    await loadOverview();
  } catch (error) { showToast(error.message, true); }
});

$("#refreshBrowse").addEventListener("click", () => loadBrowse().catch(e => showToast(e.message, true)));
$("#filterStatus").addEventListener("change", () => loadBrowse().catch(e => showToast(e.message, true)));
$("#filterCategory").addEventListener("change", () => loadBrowse().catch(e => showToast(e.message, true)));
$("#filterPriority").addEventListener("change", () => loadBrowse().catch(e => showToast(e.message, true)));
$("#loadMine").addEventListener("click", () => loadMine().catch(e => showToast(e.message, true)));
$("#refreshAdmin").addEventListener("click", () => loadAdmin().catch(e => showToast(e.message, true)));

$("#adminList").addEventListener("click", async (event) => {
  const card = event.target.closest(".complaint-card");
  if (!card) return;
  const id = card.dataset.id;
  try {
    if (event.target.classList.contains("save-admin")) {
      const assignedTo = card.querySelector(".assign-input").value.trim();
      const nextStatus = card.querySelector(".status-select").value;
      if (assignedTo) {
        await api(`/api/complaints/${id}/assign`, { method: "PATCH", body: JSON.stringify({ assigned_to: assignedTo }) });
      }
      await api(`/api/complaints/${id}/status`, { method: "PATCH", body: JSON.stringify({ status: nextStatus }) });
      showToast("Complaint updated.");
      await loadAdmin();
      await loadOverview();
    }
    if (event.target.classList.contains("add-update")) {
      const message = card.querySelector(".update-message").value.trim();
      const updatedBy = card.querySelector(".update-by").value.trim();
      if (!message || !updatedBy) return showToast("Enter progress note and updated-by name.", true);
      await api(`/api/complaints/${id}/updates`, { method: "POST", body: JSON.stringify({ message, updated_by: updatedBy }) });
      showToast("Progress update added.");
      await loadAdmin();
    }
    if (event.target.classList.contains("delete-complaint")) {
      if (!confirm("Delete this complaint?")) return;
      await api(`/api/complaints/${id}`, { method: "DELETE" });
      showToast("Complaint deleted.");
      await loadAdmin();
      await loadOverview();
    }
  } catch (error) { showToast(error.message, true); }
});

loadOverview().catch(error => showToast(error.message, true));
