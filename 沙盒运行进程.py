# -*- coding: utf-8 -*-
"""
沙盒运行进程.py
Sandbox Runner 进程：持有 Queue 与 Pipe_done 收端；初始化 RuntimeManager、FSM、存档器；串行执行任务，Worker 只 send；成功推进 FSM 并存档，失败回滚。
"""
import os
import sys
import time
import tempfile


def _sandbox_main(state_queue, config):
    root_path = config.get("root_path", "")
    pipe_done_recv = config.get("pipe_done_recv")
    if root_path not in sys.path:
        sys.path.insert(0, root_path)
    sandbox_main(state_queue, pipe_done_recv, root_path)


def sandbox_main(queue, pipe_done_recv, root_path):
    if root_path not in sys.path:
        sys.path.insert(0, root_path)

    class QueueBusAdapter:
        def __init__(self, q):
            self._q = q
        def 获取队列(self):
            return self._q

    from 沙盒.运行时管理器 import 运行时管理器
    from 核心引擎.状态存档器 import 状态存档器
    from 状态机引擎.状态机核心 import 状态机核心
    from 状态机引擎.阶段枚举 import 阶段

    bus = QueueBusAdapter(queue)
    存档器 = 状态存档器()
    运行时 = 运行时管理器.获取实例(bus, 存档器)
    fsm = 状态机核心()

    print("[TEST][Sandbox] 进程已启动，Queue/pipe_done_recv/存档器/运行时/FSM 已就绪")
    # 启动恢复接线：程序初始化完成后在 UI 生效前恢复 FSM、任务树、猴子状态
    def _启动恢复_加载():
        data = 存档器.读取()
        if not data:
            return
        if isinstance(data.get("task_tree"), dict):
            tt = data["task_tree"]
            if tt.get("fsm_stage"):
                try:
                    fsm.当前阶段游标 = 阶段[tt["fsm_stage"]]
                except (KeyError, TypeError):
                    fsm.当前阶段游标 = 阶段.需求阶段
            if tt.get("stage_checkpoint_hash") is not None:
                fsm.阶段校验哈希 = tt["stage_checkpoint_hash"]
        队列 = bus.获取队列()
        队列.put(("restore_task_tree", data.get("task_tree")))
        队列.put(("restore_monkey_state", data.get("monkey_state", "idle")))
    _启动恢复_加载()

    fd, 演示路径 = tempfile.mkstemp(suffix=".txt", prefix="创界Nova_")
    os.close(fd)
    with open(演示路径, "w", encoding="utf-8") as f:
        f.write("demo")

    try:
        运行时.启动([演示路径])
        print("[TEST][Sandbox] 运行时.启动 已调用，Worker 已向 Queue 发送进度/完成")
    except Exception as e:
        print("[TEST][Sandbox] 运行时.启动 异常:", e)
        if os.path.exists(演示路径):
            try:
                os.remove(演示路径)
            except Exception:
                pass
        return

    deadline = time.time() + 60
    done_received = False
    已因回滚退出 = False
    while time.time() < deadline:
        if getattr(运行时, "_回滚请求", False):
            运行时._回滚请求 = False
            已因回滚退出 = True
            print("[TEST][Sandbox] 资源猎犬触发 kill，finalize(False) 回滚")
            fsm.阶段回退(getattr(fsm, "当前阶段游标", 阶段.需求阶段))
            运行时.finalize(False)
            break
        if pipe_done_recv.poll():
            try:
                cmd = pipe_done_recv.recv()
                if cmd == "done":
                    done_received = True
                    运行时.标记完成()
                    print("[TEST][Sandbox] 通过 Pipe 收到 done，已 标记完成")
            except Exception:
                pass
        w = 运行时.获取active_worker()
        if done_received and (w is None or not w.is_alive()):
            cur = getattr(fsm, "当前阶段游标", 阶段.执行阶段)
            阶段列表 = list(阶段)
            try:
                idx = 阶段列表.index(cur)
                nxt = 阶段列表[min(idx + 1, len(阶段列表) - 1)]
            except (ValueError, TypeError):
                nxt = 阶段.完成阶段
            fsm.阶段推进(nxt)
            fsm.当前阶段游标 = nxt
            fsm.阶段校验哈希 = str(hash(str(cur)))
            task_tree_payload = {
                "task_tree": [],
                "fsm_stage": getattr(cur, "name", str(cur)),
                "stage_checkpoint_hash": fsm.阶段校验哈希,
            }
            print("[TEST][Sandbox] 调用 finalize(True)，触发存档")
            运行时.finalize(True, task_tree=task_tree_payload, monkey_state="done")
            print("[TEST][Sandbox] 正常完成，进程即将退出")
            break
        time.sleep(0.2)

    if not done_received and not 已因回滚退出:
        print("[TEST][Sandbox] 超时未收到 done，finalize(False) 回滚")
        fsm.阶段回退(getattr(fsm, "当前阶段游标", 阶段.需求阶段))
        运行时.finalize(False)

    if os.path.exists(演示路径):
        try:
            os.remove(演示路径)
        except Exception:
            pass
