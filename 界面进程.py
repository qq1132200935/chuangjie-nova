# -*- coding: utf-8 -*-
"""
界面进程.py
UI 进程入口：仅从 StateBus 拉取，QTimer 100ms 非阻塞轮询，驱动猴子/三色灯/状态文本；Kill 通过 Pipe 发 Watchdog。禁止直接碰 Worker。
"""
import sys
import os


def _消息转状态(msg):
    if not msg or len(msg) < 2:
        return None
    类型 = msg[0]
    if 类型 in ("进度", "正在创建文件"):
        return "running"
    if 类型 == "完成":
        return "done"
    if 类型 == "错误":
        return "error"
    if 类型 == "异常等级":
        return "error"
    return None


def _ui_main(state_queue, kill_pipe, config):
    root_path = config.get("root_path", "")
    pipe_done_send = config.get("pipe_done_send")
    if root_path not in sys.path:
        sys.path.insert(0, root_path)
    ui_main(state_queue, kill_pipe, pipe_done_send, root_path)


def ui_main(queue, pipe_kill_send, pipe_done_send, root_path):
    if root_path not in sys.path:
        sys.path.insert(0, root_path)

    class BusAdapter:
        def __init__(self, q):
            self._q = q
        def 拉取(self):
            try:
                return self._q.get_nowait()
            except Exception:
                return None

    from 情绪系统.情绪安全控制器 import 情绪安全控制器
    bus = BusAdapter(queue)
    controller = 情绪安全控制器(bus)

    try:
        from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton
        from PySide6.QtCore import QTimer
        _use_qt = True
    except ImportError:
        _use_qt = False

    if _use_qt:
        app = QApplication(sys.argv)
        win = QWidget()
        win.setWindowTitle("创界Nova UI")
        layout = QVBoxLayout()
        state_label = QLabel("状态: 等待")
        light_label = QLabel("灯: -")
        kill_btn = QPushButton("Kill All")
        print("[TEST][UI] 初始状态: 等待")

        def on_timer():
            msg = bus.拉取()
            if msg:
                if msg[0] == "restore_monkey_state":
                    ps = getattr(controller, "_宠物状态机", None)
                    if ps and hasattr(ps, "进入状态"):
                        ps.进入状态(msg[1])
                state = _消息转状态(msg)
                if state:
                    controller.处理状态(state)
                    if state == "running":
                        state_label.setText("状态: 运行中")
                        light_label.setText("灯: 黄")
                        print("[TEST][UI] 状态变化: 运行中")
                    elif state == "done":
                        state_label.setText("状态: 完成")
                        light_label.setText("灯: 绿")
                        print("[TEST][UI] 状态变化: 完成")
                        if pipe_done_send:
                            try:
                                pipe_done_send.send("done")
                                print("[TEST][UI] 已通过 Pipe 发送 done")
                            except Exception:
                                pass
                    elif state == "error":
                        state_label.setText("状态: 错误")
                        light_label.setText("灯: 红")
                        print("[TEST][UI] 状态变化: 错误")

        def on_kill():
            try:
                pipe_kill_send.send("kill")
            except Exception:
                pass

        timer = QTimer()
        timer.timeout.connect(on_timer)
        timer.start(100)
        kill_btn.clicked.connect(on_kill)
        layout.addWidget(state_label)
        layout.addWidget(light_label)
        layout.addWidget(kill_btn)
        win.setLayout(layout)
        win.show()
        app.exec()
        return
    import time
    print("[TEST][UI] 无 Qt，轮询模式，初始状态: 等待")
    for _ in range(10000):
        msg = bus.拉取()
        if msg:
            if msg[0] == "restore_monkey_state":
                ps = getattr(controller, "_宠物状态机", None)
                if ps and hasattr(ps, "进入状态"):
                    ps.进入状态(msg[1])
            state = _消息转状态(msg)
            if state:
                controller.处理状态(state)
                if state == "running":
                    print("[TEST][UI] 状态变化: 运行中")
                elif state == "done":
                    print("[TEST][UI] 状态变化: 完成")
                    if pipe_done_send:
                        try:
                            pipe_done_send.send("done")
                            print("[TEST][UI] 已通过 Pipe 发送 done")
                        except Exception:
                            pass
                elif state == "error":
                    print("[TEST][UI] 状态变化: 错误")
        time.sleep(0.1)
    return
