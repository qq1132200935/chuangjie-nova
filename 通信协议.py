# -*- coding: utf-8 -*-
"""
通信协议.py
UI 与 Watchdog 通信数据结构与指令结构定义。
Worker 单向消息类型（Worker 只发不收）。
"""

# Worker 消息类型（Worker 端 send(类型, 载荷) 使用）
类型_进度 = "进度"
类型_完成 = "完成"
类型_错误 = "错误"
类型_正在创建文件 = "正在创建文件"


class 通信数据结构:
    """
    通信数据结构类。
    用于描述 UI 与守护进程间消息的载体结构。
    """

    def __init__(self):
        pass


class 紧急停止指令结构:
    """
    紧急停止指令结构。
    定义一键终止全部子进程的指令形态。
    """

    def __init__(self):
        pass
