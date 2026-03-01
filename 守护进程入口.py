# -*- coding: utf-8 -*-
"""
守护进程入口.py
Watchdog 主循环：创建 StateBus Queue、Pipe，拉起 UI 与 Sandbox 进程，轮询存活与内存，监听 kill 指令，kill_all。
"""
import os
import sys
import time
import tempfile
import shutil
import multiprocessing

try:
    import psutil
except ImportError:
    psutil = None


def kill_all(p_ui, p_sandbox, temp_dir):
    if p_ui and p_ui.is_alive():
        p_ui.kill()
        p_ui.join(timeout=2)
        print("[TEST][Watchdog] UI 已 kill+join")
    if p_sandbox and p_sandbox.is_alive():
        p_sandbox.kill()
        p_sandbox.join(timeout=2)
        print("[TEST][Watchdog] Sandbox 已 kill+join")
    if temp_dir and os.path.isdir(temp_dir):
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:
            pass


def watchdog_main(root_path):
    if root_path not in sys.path:
        sys.path.insert(0, root_path)

    from 界面进程 import _ui_main
    from 沙盒运行进程 import _sandbox_main

    print("[TEST][Watchdog] Queue/Pipe 已创建，即将启动 UI 与 Sandbox")
    queue = multiprocessing.Queue()
    parent_kill, child_kill = multiprocessing.Pipe(duplex=False)
    parent_done, child_done = multiprocessing.Pipe(duplex=False)

    config_ui = {"root_path": root_path, "pipe_done_send": child_done}
    config_sandbox = {"root_path": root_path, "pipe_done_recv": parent_done}

    temp_dir = tempfile.mkdtemp(prefix="创界Nova_watchdog_")
    p_ui = multiprocessing.Process(target=_ui_main, args=(queue, child_kill, config_ui))
    p_sandbox = multiprocessing.Process(target=_sandbox_main, args=(queue, config_sandbox))
    p_ui.start()
    p_sandbox.start()
    print("[TEST][Watchdog] UI 与 Sandbox 已启动")

    try:
        while True:
            time.sleep(1)
            if not p_ui.is_alive() or not p_sandbox.is_alive():
                if not p_ui.is_alive():
                    print("[TEST][Watchdog] UI 进程已退出，循环结束")
                if not p_sandbox.is_alive():
                    print("[TEST][Watchdog] Sandbox 进程已退出，循环结束")
                break
            if parent_kill.poll():
                try:
                    cmd = parent_kill.recv()
                    if cmd == "kill":
                        print("[TEST][Watchdog] 收到 kill 指令，退出循环")
                        break
                except Exception:
                    pass
            if psutil:
                try:
                    p = psutil.Process(os.getpid())
                    rss_mb = p.memory_info().rss / (1024 * 1024)
                    if rss_mb > 500:
                        break
                except Exception:
                    pass
    finally:
        print("[TEST][Watchdog] 进入 finally，执行 kill_all 回收子进程")
        kill_all(p_ui, p_sandbox, temp_dir)
        print("[TEST][Watchdog] kill_all 完成")
