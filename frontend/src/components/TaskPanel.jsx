import { useState } from "react";
import { createTask } from "../services/api.js";
import { useStore } from "../store/useStore.js";

export function TaskPanel() {
  const [goal, setGoal] = useState("");
  const [busy, setBusy] = useState(false);
  const upsertTask = useStore((s) => s.upsertTask);

  async function submit(e) {
    e.preventDefault();
    if (!goal.trim()) return;
    setBusy(true);
    try {
      const t = await createTask(goal.trim());
      upsertTask(t);
      setGoal("");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
      <div className="mb-2 text-sm font-semibold text-slate-200">New Task</div>
      <form onSubmit={submit} className="flex gap-2">
        <input
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="Give Omniscient a goal…"
          className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-indigo-500"
        />
        <button
          disabled={busy}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold hover:bg-indigo-500 disabled:opacity-50"
        >
          Run
        </button>
      </form>
    </div>
  );
}

