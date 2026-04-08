const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || "ws://localhost:8000";

export function apiUrl(path) {
  return `${API_BASE_URL}${path}`;
}

export async function createTask(goal) {
  const res = await fetch(apiUrl("/task"), {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ goal }),
  });
  if (!res.ok) throw new Error(`createTask failed: ${res.status}`);
  return await res.json();
}

export async function getTask(taskId) {
  const res = await fetch(apiUrl(`/task/${taskId}`));
  if (!res.ok) throw new Error(`getTask failed: ${res.status}`);
  return await res.json();
}

export async function listMemory(limit = 100) {
  const res = await fetch(apiUrl(`/memory?limit=${limit}`));
  if (!res.ok) throw new Error(`listMemory failed: ${res.status}`);
  return await res.json();
}

export function wsUrl(path) {
  return `${WS_BASE_URL}${path}`;
}

