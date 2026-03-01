# -*- coding: utf-8 -*-
"""
虚拟环境管理.py（执行隔离层/）
自动创建/复用独立 venv，路径固定为 执行隔离层/运行环境/。不影响主解释器。
"""
import os
import sys

_隔离层根 = os.path.dirname(os.path.abspath(__file__))
_运行环境目录 = os.path.join(_隔离层根, "运行环境")


def _确保运行环境存在():
    """若不存在则创建 venv，若存在则复用。使用 venv 模块。"""
    if not os.path.isdir(_运行环境目录):
        import venv
        venv.create(_运行环境目录, clear=False, with_pip=True)


def 获取解释器路径() -> str:
    """返回子环境 python.exe 路径（执行隔离层/运行环境/ 下）。"""
    _确保运行环境存在()
    if sys.platform == "win32":
        exe = os.path.join(_运行环境目录, "Scripts", "python.exe")
    else:
        exe = os.path.join(_运行环境目录, "bin", "python")
    if not os.path.isfile(exe):
        raise RuntimeError("子环境解释器不存在: " + exe)
    return exe
