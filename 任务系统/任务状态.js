import { TaskBus } from "./任务总线.js";

let idSeq = 0;
function nextId() {
  return "project_" + (++idSeq);
}

const root = {
  id: "root",
  title: "",
  status: "waiting",
  children: [],
};

function findById(node, id) {
  if (node.id === id) return node;
  for (const child of node.children || []) {
    const found = findById(child, id);
    if (found) return found;
  }
  return null;
}

function findParent(node, taskId) {
  for (const child of node.children || []) {
    if (child.id === taskId) return node;
    const found = findParent(child, taskId);
    if (found) return found;
  }
  return null;
}

export const TaskState = {
  root,

  getRoot() {
    return root;
  },

  createTask(title) {
    const id = nextId();
    const task = {
      id,
      title,
      status: "waiting",
      children: [],
      path: "项目库/" + id + "/",
    };
    root.children.push(task);
    TaskBus.emit("task_created", { task, root });
    TaskBus.emit("task_updated", root);
    return task.id;
  },

  addChildTask(parentId, title) {
    const parent = parentId === "root" ? root : findById(root, parentId);
    if (!parent) return null;
    const id = nextId();
    const task = {
      id,
      title,
      status: "waiting",
      children: [],
      path: "项目库/" + id + "/",
    };
    parent.children.push(task);
    TaskBus.emit("task_created", { task, root });
    TaskBus.emit("task_updated", root);
    return task.id;
  },

  addChild(parentId, title) {
    return this.addChildTask(parentId, title);
  },

  removeTask(taskId) {
    if (taskId === "root") return false;
    const parent = findParent(root, taskId);
    if (!parent || !parent.children) return false;
    const idx = parent.children.findIndex((t) => t.id === taskId);
    if (idx === -1) return false;
    parent.children.splice(idx, 1);
    TaskBus.emit("task_removed", { taskId, root });
    TaskBus.emit("task_updated", root);
    return true;
  },

  updateTask(taskId, payload) {
    const task = findById(root, taskId);
    if (!task) return;
    if (payload.title !== undefined) task.title = payload.title;
    if (payload.status !== undefined) task.status = payload.status;
    TaskBus.emit("task_updated", root);
  },

  updateStatus(taskId, status) {
    this.updateTask(taskId, { status });
  },
};
