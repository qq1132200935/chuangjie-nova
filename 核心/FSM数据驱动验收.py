# -*- coding: utf-8 -*-
"""
FSM数据驱动验收.py（核心/）
验证 FSM 纯数据驱动：字符串阶段、非法拦截、Hash 稳定性、动态插入阶段（REVIEW）。失败 raise RuntimeError，只打印验收报告。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def _测_字符串阶段支持():
    from 状态机引擎.状态机核心 import 数据驱动FSM引擎
    fsm = 数据驱动FSM引擎()
    if not isinstance(fsm.当前阶段, str):
        raise RuntimeError("字符串阶段支持失败")
    fsm.transition("ARCH", {})
    if fsm.当前阶段 != "ARCH":
        raise RuntimeError("字符串阶段支持失败")
    if fsm.上一阶段 != "REQUIREMENT":
        raise RuntimeError("字符串阶段支持失败")


def _测_非法阶段拦截():
    from 状态机引擎.状态机核心 import 数据驱动FSM引擎
    fsm = 数据驱动FSM引擎()
    try:
        fsm.transition("COMPLETE", {})
        raise RuntimeError("应抛出 ValueError")
    except ValueError as e:
        if "非法阶段跳转" not in str(e):
            raise RuntimeError("非法阶段拦截失败")


def _测_Hash稳定性():
    from 状态机引擎.状态机核心 import 数据驱动FSM引擎
    fsm = 数据驱动FSM引擎()
    fsm.transition("ARCH", {"a": 1})
    h1 = fsm.stage_hash
    fsm.计算hash({"a": 1})
    if fsm.stage_hash != h1:
        raise RuntimeError("Hash 稳定性失败")
    fsm.计算hash({"a": 2})
    if fsm.stage_hash == h1:
        raise RuntimeError("Hash 稳定性失败")


def _测_动态插入阶段():
    from 状态机引擎.状态机核心 import 数据驱动FSM引擎
    fsm = 数据驱动FSM引擎(初始阶段="EXECUTE")
    if fsm.当前阶段 != "EXECUTE":
        raise RuntimeError("动态插入阶段失败")
    fsm.transition("REVIEW", {})
    if fsm.当前阶段 != "REVIEW":
        raise RuntimeError("动态插入阶段失败")
    fsm.transition("VERIFY", {})
    if fsm.当前阶段 != "VERIFY":
        raise RuntimeError("动态插入阶段失败")


def main():
    _测_字符串阶段支持()
    _测_非法阶段拦截()
    _测_Hash稳定性()
    _测_动态插入阶段()
    print("---------------------------")
    print("FSM 数据化升级验收报告")
    print("---------------------------")
    print("字符串阶段支持：通过")
    print("非法阶段拦截：通过")
    print("Hash 稳定性：通过")
    print("动态插入阶段：通过")
    print("---------------------------")
    print("FSM 已完全数据驱动")
    print("---------------------------")


if __name__ == "__main__":
    main()
