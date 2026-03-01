# -*- coding: utf-8 -*-
"""
紧急通信管道.py
顶层 Watchdog 强化层：UI → Watchdog 通信结构及发送/接收接口。
不实现 socket、pipe 或真实网络通信。
"""


class UI到Watchdog通信结构:
    """
    UI → Watchdog 通信结构类。
    仅定义结构语义，不实现序列化或传输。
    """

    def __init__(self):
        """预留：指令类型、载荷等。不实现。"""
        pass


class 紧急通信管道:
    """
    紧急通信管道。预留发送紧急停止指令与接收指令接口。
    不实现 socket、pipe 或真实 IO。
    """

    def 发送紧急停止指令(self):
        """
        发送紧急停止指令接口。
        仅方法签名，不实现 socket/pipe。
        """
        pass

    def 接收指令(self):
        """
        接收指令接口。
        仅方法签名，不实现 socket/pipe。
        """
        pass
