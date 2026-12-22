// TaskFlow frontend: talks to the backend through the /api reverse proxy,
// so the same build works in Docker Compose and in Kubernetes.
const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

async function checkHealth() {
  const el = $("api-status");
  try {
    const h = await api("/api/health");
    el.textContent = `Backend: ${h.status} · Database: ${h.database}`;
    el.className = "api-status ok";
  } catch {
    el.textContent = "Backend: unreachable";
    el.className = "api-status bad";
  }
}

async function loadTasks() {
  const q = new URLSearchParams({
    search: $("search").value.trim(),
    status: $("status-filter").value,
  });
  const { tasks } = await api(`/api/tasks?${q}`);
  const list = $("task-list");
  list.innerHTML = "";
  $("empty-note").hidden = tasks.length > 0;
  for (const t of tasks) {
    const li = document.createElement("li");
    if (t.completed) li.className = "completed";
    li.innerHTML = `
      <div class="task-main">
        <div class="task-title"></div>
        <div class="task-meta"></div>
      </div>
      <span class="badge ${t.priority}">${t.priority}</span>
      <button class="toggle-btn">${t.completed ? "Reopen" : "Complete"}</button>
      <button class="delete-btn">Delete</button>`;
    li.querySelector(".task-title").textContent = t.title;
    li.querySelector(".task-meta").textContent =
      [t.course, t.due_date ? `Due ${t.due_date}` : ""].filter(Boolean).join(" · ");
    li.querySelector(".toggle-btn").onclick = async () => {
      await api(`/api/tasks/${t.id}/toggle`, { method: "PATCH" });
      refresh();
    };
    li.querySelector(".delete-btn").onclick = async () => {
      await api(`/api/tasks/${t.id}`, { method: "DELETE" });
      refresh();
    };
    list.appendChild(li);
  }
  const s = await api("/api/stats");
  $("stat-total").textContent = s.total;
  $("stat-pending").textContent = s.pending;
  $("stat-completed").textContent = s.completed;
}

async function refresh() {
  await checkHealth();
  await loadTasks();
}

$("task-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = $("task-title").value.trim();
  if (!title) {
    $("message").textContent = "Task title is required.";
    return;
  }
  try {
    await api("/api/tasks", {
      method: "POST",
      body: JSON.stringify({
        title,
        course: $("course").value.trim(),
        priority: $("priority").value,
        due_date: $("due-date").value,
      }),
    });
    $("message").textContent = "";
    $("task-form").reset();
    $("priority").value = "Medium";
    refresh();
  } catch (err) {
    $("message").textContent = err.message;
  }
});

$("search").addEventListener("input", loadTasks);
$("status-filter").addEventListener("change", loadTasks);
refresh();
