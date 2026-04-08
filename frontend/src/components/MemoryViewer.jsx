import { useEffect, useState } from "react";
import { listMemory } from "../services/api.js";
import { useStore } from "../store/useStore.js";

export function MemoryViewer() {
  const memory = useStore((s) => s.memory);
  const setMemory = useStore((s) => s.setMemory);
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setBusy(true);
    try {
      const items = await listMemory(100);
      setMemory(items);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
      <div className="mb-2 flex items-center justify-between gap-2">
        <div className="text-sm font-semibold text-slate-200">Memory (RAG)</div>
        <button
          onClick={refresh}
          disabled={busy}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs hover:border-indigo-500 disabled:opacity-50"
        >
          Refresh
        </button>
      </div>
      <div className="max-h-[420px] overflow-auto space-y-2 pr-1">
        {memory.length === 0 ? (
          <div className="text-sm text-slate-400">No memory yet.</div>
        ) : (
          memory.map((m) => (
            <div key={m.id} className="rounded-lg border border-slate-800 bg-slate-950/50 p-3">
              <div className="flex items-center justify-between gap-3">
                <div className="text-xs text-slate-400">
                  <span className="text-slate-200">{m.kind}</span>
                  {m.task_id ? <span className="text-slate-500"> · {m.task_id}</span> : null}
                </div>
                <div className="text-xs text-slate-500">{m.created_at}</div>
              </div>
              <div className="mt-2 text-xs whitespace-pre-wrap break-words text-slate-200">{m.content}</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

