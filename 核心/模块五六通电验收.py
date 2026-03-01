# -*- coding: utf-8 -*-
"""
模块五六通电验收.py（核心/）
第五模块 FSM 引擎化、第六模块 Runtime 多态化 验收。失败则 raise RuntimeError，仅输出验收报告。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def _静默进程入口():
    import time
    time.sleep(0.05)


def _测_FSM合法跳转():
    from 状态机引擎.状态机核心 import FSM引擎封装
    from 状态机引擎.阶段枚举 import 阶段
    fsm = FSM引擎封装()
    fsm.transition(阶段.架构阶段, {})
    if fsm.当前阶段 != 阶段.架构阶段:
        raise RuntimeError("FSM 合法跳转失败")
    if fsm.上一阶段 != 阶段.需求阶段:
        raise RuntimeError("FSM 合法跳转失败")
    if fsm.stage_hash is None:
        raise RuntimeError("FSM 合法跳转失败")


def _测_FSM非法跳转():
    from 状态机引擎.状态机核心 import FSM引擎封装
    from 状态机引擎.阶段枚举 import 阶段
    fsm = FSM引擎封装()
    try:
        fsm.transition(阶段.完成阶段, {})
        raise RuntimeError("应抛出 ValueError")
    except ValueError as e:
        if "非法阶段跳转" not in str(e):
            raise RuntimeError("FSM 非法拦截失败")


def _测_Hash回滚():
    from 状态机引擎.状态机核心 import FSM引擎封装
    from 状态机引擎.阶段枚举 import 阶段
    fsm = FSM引擎封装()
    fsm.transition(阶段.架构阶段, {"k": 1})
    old_hash = fsm.stage_hash
    ok = fsm.校验锚点(old_hash + "x")
    if ok:
        raise RuntimeError("Hash 回滚机制失败")
    if fsm.当前阶段 != 阶段.需求阶段:
        raise RuntimeError("Hash 回滚机制失败")


def _测_Python运行时():
    import tempfile
    from multiprocessing import Queue
    class Q:
        def __init__(self):
            self._q = Queue()
        def 获取队列(self):
            return self._q
    from 沙盒.Python运行时 import Python运行时
    q = Q()
    rt = Python运行时(q)
    fd, path = tempfile.mkstemp(suffix=".txt", prefix="创界Nova_")
    os.close(fd)
    with open(path, "w") as f:
        f.write("x")
    try:
        rt.mount([path], "tid1")
        rt.execute(_静默进程入口, ())
        if rt.进程 is None or not rt.进程.is_alive():
            raise RuntimeError("Python运行时失败")
        rt.进程.join(timeout=3)
        rt.destroy()
        if rt.进程 is not None:
            raise RuntimeError("Python运行时 destroy 失败")
    finally:
        try:
            os.remove(path)
        except Exception:
            pass
        for ext in [".tid1.bak"]:
            p2 = path + ext
            if os.path.exists(p2):
                try:
                    os.remove(p2)
                except Exception:
                    pass


def _测_Node运行时():
    from 沙盒.Node运行时 import Node运行时
    n = Node运行时()
    try:
        n.execute()
        raise RuntimeError("应抛出 NotImplementedError")
    except NotImplementedError:
        pass


def main():
    _测_FSM合法跳转()
    _测_FSM非法跳转()
    _测_Hash回滚()
    _测_Python运行时()
    _测_Node运行时()
    print("---------------------------")
    print("模块五六通电验收报告")
    print("---------------------------")
    print("FSM 合法跳转：通过")
    print("FSM 非法拦截：通过")
    print("Hash 回滚机制：通过")
    print("Python运行时：通过")
    print("扩展接口预留：通过")
    print("---------------------------")
    print("结构升级完成")
    print("---------------------------")


if __name__ == "__main__":
    main()
