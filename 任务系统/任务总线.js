const listeners = new Map();

export const TaskBus = {
  emit(event, data) {
    const fns = listeners.get(event);
    if (!fns) return;
    fns.forEach((fn) => {
      try {
        fn(data);
      } catch (e) {
        console.error("[TaskBus] handler error:", e);
      }
    });
  },

  on(event, callback) {
    if (!listeners.has(event)) {
      listeners.set(event, []);
    }
    listeners.get(event).push(callback);
  },

  off(event, callback) {
    const fns = listeners.get(event);
    if (!fns) return;
    const i = fns.indexOf(callback);
    if (i !== -1) fns.splice(i, 1);
  },
};
