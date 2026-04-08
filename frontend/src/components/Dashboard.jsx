import { useEffect } from "react";
import { wsUrl } from "../services/api.js";
import { useStore } from "../store/useStore.js";
import { TaskPanel } from "./TaskPanel.jsx";
import { AgentLogs } from "./AgentLogs.jsx";
import { MemoryViewer } from "./MemoryViewer.jsx";

export function Dashboard() {
  const wsStatus = useStore((s) => s.wsStatus);
  const setWsStatus = useStore((s) => s.setWsStatus);
  const pushEvent = useStore((s) => s.pushEvent);

  useEffect(() => {
    const ws = new WebSocket(wsUrl("/ws"));
    setWsStatus("connecting");

    ws.onopen = () => {
      setWsStatus("connected");
      ws.send("hello");
    };
    ws.onclose = () => setWsStatus("disconnected");
    ws.onerror = () => setWsStatus("error");
    ws.onmessage = (msg) => {
      try {
        const evt = JSON.parse(msg.data);
        pushEvent(evt);
      } catch {
        // ignore
      }
    };

    const keepalive = setInterval(() => {
      try {
        ws.send("ping");
      } catch {
        // ignore
      }
    }, 5000);

    return () => {
      clearInterval(keepalive);
      ws.close();
    };
  }, []);

  return (
    <div className="mx-auto max-w-6xl p-6 space-y-4">
      <div className="flex items-end justify-between gap-4">
        <div>
          <div className="text-2xl font-bold tracking-tight">Omniscient AI OS</div>
          <div className="text-sm text-slate-400">Multi-agent autonomy · RAG memory · Real-time stream</div>
        </div>
        <div className="text-xs text-slate-400">
          WS: <span className="text-slate-200">{wsStatus}</span>
        </div>
      </div>

      <TaskPanel />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <AgentLogs />
        <MemoryViewer />
      </div>
    </div>
  );
}

