import { TaskBus } from "./任务总线.js";
import { TaskState } from "./任务状态.js";

function statusToRowClass(status) {
  if (status === "done") return "success";
  if (status === "waiting" || status === "running" || status === "error") return status;
  return "waiting";
}

function findTaskById(taskId) {
  const root = TaskState.getRoot();
  for (const t of root.children || []) {
    if (t.id === taskId) return t;
  }
  return null;
}

/**
 * 点击任务模块：弹出确认框，确认后调用 window.startAITask(task_id)
 */
function onTaskModuleClick(task_id) {
  const task = findTaskById(task_id);
  const title = task ? task.title : task_id;
  const msg = `当前任务模块：【${title}】\n\n是否开始执行？`;
  if (confirm(msg)) {
    if (typeof window.startAITask === "function") {
      window.startAITask(task_id);
    } else {
      console.log("START AI TASK:", task_id);
    }
  }
}

/**
 * 确保 task-row 内存在 .task-module-btn，仅 done 时显示
 */
function ensureTaskModuleBtn(row, task, index) {
  let btn = row.querySelector(".task-module-btn");
  const isDone = task && task.status === "done";
  if (!btn && isDone && task) {
    btn = document.createElement("div");
    btn.className = "task-module-btn";
    btn.textContent = task.title;
    btn.onclick = (e) => {
      e.stopPropagation();
      onTaskModuleClick(task.id);
    };
    row.appendChild(btn);
  }
  if (btn) {
    btn.textContent = task ? task.title : "";
    btn.style.display = isDone ? "flex" : "none";
  }
}

function updateTaskSVG() {
  const root = TaskState.getRoot();
  const children = root.children || [];
  for (let i = 0; i < 4; i++) {
    const row = document.querySelector(`[data-task="${i}"]`);
    if (!row) continue;
    const task = children[i];
    const status = task ? statusToRowClass(task.status) : "waiting";
    row.className = "task-row " + status;
    ensureTaskModuleBtn(row, task, i);
  }
}

export function initTaskTreeModule() {
  TaskBus.on("task_created", updateTaskSVG);
  TaskBus.on("task_updated", updateTaskSVG);
  updateTaskSVG();
}
