# -*- coding: utf-8 -*-
"""纯逻辑层：全局状态与并发控制，不依赖 PyQt 组件。"""

from enum import Enum
from typing import Set


class SystemState(Enum):
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    WAIT_DECISION = "WAIT_DECISION"


class SystemStateManager:
    MAX_PARALLEL = 2

    def __init__(self):
        self.current_state: SystemState = SystemState.IDLE
        self.running_tasks: Set[str] = set()

    def can_start(self, task_id: str) -> bool:
        return len(self.running_tasks) < self.MAX_PARALLEL

    def start(self, task_id: str) -> bool:
        if not self.can_start(task_id):
            return False
        self.running_tasks.add(task_id)
        self.current_state = SystemState.RUNNING
        return True

    def finish(self, task_id: str) -> None:
        self.running_tasks.discard(task_id)
        if not self.running_tasks:
            self.current_state = SystemState.IDLE

    def enter_diff(self) -> None:
        self.current_state = SystemState.WAIT_DECISION

    def accept(self, task_id: str) -> None:
        self.finish(task_id)

    def reject(self, task_id: str) -> None:
        self.finish(task_id)


# =============================================================================
# 示例：在已有 TaskTreeWidget 中如何调用（仅作参考，不修改现有 UI 类）
# =============================================================================
#
# 1) 在按钮点击时调用 start()
# ------------------------------
# 假设已有 TaskTreeWidget，且某按钮的 clicked 信号已连接到槽。在槽中：
#
#   from system_state_manager import SystemStateManager, SystemState
#
#   # 在 Widget 或 Application 中持有单例或共享实例，例如：
#   # self.state_mgr = SystemStateManager()
#
#   def on_run_task_clicked(self):
#       task_id = self.get_current_task_id()  # 从树/列表取当前任务 id
#       if not task_id:
#           return
#       if not self.state_mgr.can_start(task_id):
#           # 可选：提示“已达最大并行数”
#           return
#       if self.state_mgr.start(task_id):
#           # 启动实际执行逻辑（如跑子进程、发请求等）
#           self._do_run_task(task_id)
#
# 2) 在生成 Diff 后调用 enter_diff()
# ----------------------------------
# 在“生成 Diff”逻辑完成、需要等待用户决策时调用：
#
#   def after_diff_generated(self, task_id: str):
#       # ... 生成 diff、写入临时文件等 ...
#       self.state_mgr.enter_diff()
#       # 之后由用户点击“接受”/“拒绝”时调用 accept(task_id) 或 reject(task_id)
#
#   def on_accept_clicked(self):
#       task_id = self.get_current_task_id()
#       if task_id:
#           self.state_mgr.accept(task_id)
#
#   def on_reject_clicked(self):
#       task_id = self.get_current_task_id()
#       if task_id:
#           self.state_mgr.reject(task_id)
#
# 3) 任务真正结束时调用 finish()
# ------------------------------
# 在任务执行完毕（成功或失败）时调用，以便释放槽位并可能回到 IDLE：
#
#   def on_task_done(self, task_id: str):
#       self.state_mgr.finish(task_id)
#
