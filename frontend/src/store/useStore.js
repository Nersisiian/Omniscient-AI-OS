import { create } from "zustand";

export const useStore = create((set) => ({
  wsStatus: "disconnected",
  events: [],
  tasks: {},
  memory: [],
  setWsStatus: (wsStatus) => set({ wsStatus }),
  pushEvent: (evt) =>
    set((s) => ({
      events: [evt, ...s.events].slice(0, 500),
    })),
  upsertTask: (task) =>
    set((s) => ({
      tasks: { ...s.tasks, [task.id]: task },
    })),
  setMemory: (memory) => set({ memory }),
}));

