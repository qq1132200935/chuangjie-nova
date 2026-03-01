    # ===== 原来的 main 内容全部保留在下面，不删 =====
"""
启动器.py
系统唯一入口。finalize(True) 仅在 标记完成+worker 不存活 时调用；kill 或异常只允许 finalize(False)。
"""

import atexit
import sys
import os
import time
import threading

_根目录 = os.path.dirname(os.path.abspath(__file__))
if _根目录 not in sys.path:
    sys.path.insert(0, _根目录)

全局调度器 = None
全局运行时 = None
全局监控器 = None
全局情绪控制器 = None
全局总线 = None
需要回滚 = False


def 启动守护进程():
    pass


def 清理():
    global 全局运行时
    if 全局运行时 is None:
        return
    w = 全局运行时.获取active_worker()
    if w is not None and getattr(w, "is_alive", lambda: False)():
        w.kill()
        try:
            w.join(timeout=5)
        except Exception:
            pass
    全局运行时.finalize(False)


def 监控循环():
    """唯一监控线程；kill 后强制禁止成功（修正四）。"""
    global 全局运行时, 全局监控器, 需要回滚
    while True:
        time.sleep(1)
        if 全局运行时 is None or 全局监控器 is None:
            continue
        active = 全局运行时.获取active_worker()
        result = 全局监控器.轮询(active)
        if result == "killed":
            需要回滚 = True
            # 修正四：kill 后强制禁止成功，清零完成标记
            全局运行时._worker完成标记 = False


def _消息转状态(msg):
    if not msg or len(msg) < 2:
        return None
    类型, 载荷 = msg[0], msg[1]
    if 类型 in ("进度", "正在创建文件"):
        return "running"
    if 类型 == "完成":
        return "done"
    if 类型 == "错误":
        return "error"
    return None


def main():
    print("调试模式：仅初始化，不执行任务")
    return
    global 全局调度器, 全局运行时, 全局监控器, 全局情绪控制器, 全局总线

    from 核心引擎.状态总线 import 状态总线
    from 核心引擎.系统调度器 import 系统调度器
    from 核心引擎.状态存档器 import 状态存档器
    from 沙盒.运行时管理器 import 运行时管理器
    from 进程安全.资源监控器 import 资源监控器

    全局总线 = 状态总线.获取实例()
    存档器 = 状态存档器()
    全局调度器 = 系统调度器(全局总线)
    全局运行时 = 运行时管理器.获取实例(全局总线, 存档器)
    全局监控器 = 资源监控器()
    全局情绪控制器 = 全局调度器.获取情绪控制器()

    atexit.register(清理)

    监控线程 = threading.Thread(target=监控循环, daemon=True)
    监控线程.start()

    数据 = 存档器.读取()
    if 数据:
        全局情绪控制器._宠物状态机.进入状态(数据.get("monkey_state", "idle"))
        全局总线.发布("restore_task_tree", 数据.get("task_tree"))

    # 修正二：主线程检测到 state=="done" 必须调用 标记完成；修正七：轮次上限=None，仅在 标记完成且 worker 不存活 时 finalize(True)
    def ui拉取循环(轮次上限=None):
        global 需要回滚
        轮次 = 0
        while 轮次上限 is None or 轮次 < 轮次上限:
            if 需要回滚:
                需要回滚 = False
                全局运行时.finalize(False)
            msg = 全局总线.拉取()
            if msg:
                state = _消息转状态(msg)
                if state:
                    全局情绪控制器.处理状态(state)
                    # 修正二：检测到 "done" 时调用 标记完成
                    if state == "done":
                        全局运行时.标记完成()
            # 修正七：检测到 _worker完成标记==True 且 worker 不存活 时调用 finalize(True) 并退出循环
            w = 全局运行时.获取active_worker()
            if (
                getattr(全局运行时, "_worker完成标记", False)
                and (w is None or not getattr(w, "is_alive", lambda: False)())
            ):
                任务树数据 = 全局调度器.获取任务树控制器().获取任务树结构() if hasattr(全局调度器.获取任务树控制器(), "获取任务树结构") else {}
                猴子状态 = 全局情绪控制器._宠物状态机.获取当前状态() if hasattr(全局情绪控制器._宠物状态机, "获取当前状态") else "idle"
                全局运行时.finalize(True, task_tree=任务树数据, monkey_state=猴子状态)
                break
            time.sleep(0.1)
            轮次 += 1

    try:
        import tempfile
        fd, 演示文件 = tempfile.mkstemp(suffix=".txt", prefix="创界Nova_")
        os.close(fd)
        with open(演示文件, "w", encoding="utf-8") as f:
            f.write("demo")
        全局运行时.启动([演示文件])
        # ❻ 轮次上限=1000，避免 worker 未发「完成」时 UI 循环永远卡死
        ui拉取循环(轮次上限=1000)
        if os.path.exists(演示文件):
            try:
                os.remove(演示文件)
            except OSError:
                pass
    except Exception:
        # 修正五：异常默认视为失败，except 中只能 finalize(False)，禁止 finalize(True)
        if 全局运行时:
            全局运行时.finalize(False)


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
