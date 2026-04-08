import { useStore } from "../store/useStore.js";

function badge(type) {
  const base = "text-[11px] px-2 py-0.5 rounded-full border";
  if (type.startsWith("task.step")) return `${base} border-emerald-800 text-emerald-200 bg-emerald-900/20`;
  if (type.includes("critic")) return `${base} border-amber-800 text-amber-200 bg-amber-900/20`;
  if (type.includes("learn")) return `${base} border-fuchsia-800 text-fuchsia-200 bg-fuchsia-900/20`;
  return `${base} border-slate-700 text-slate-200 bg-slate-900/20`;
}

export function AgentLogs() {
  const events = useStore((s) => s.events);
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
      <div className="mb-2 text-sm font-semibold text-slate-200">Live Agent Stream</div>
      <div className="max-h-[420px] overflow-auto space-y-2 pr-1">
        {events.length === 0 ? (
          <div className="text-sm text-slate-400">Waiting for events…</div>
        ) : (
          events.map((e, idx) => (
            <div key={idx} className="rounded-lg border border-slate-800 bg-slate-950/50 p-3">
              <div className="flex items-center justify-between gap-3">
                <div className={badge(e.type)}>{e.type}</div>
                <div className="text-xs text-slate-500">{e.ts}</div>
              </div>
              <pre className="mt-2 whitespace-pre-wrap break-words text-xs text-slate-200">
                {JSON.stringify(e.payload ?? {}, null, 2)}
              </pre>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

