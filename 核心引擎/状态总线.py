# -*- coding: utf-8 -*-
"""
状态总线.py
职责：全局状态总线，Worker 仅能发送，主进程通过 get_nowait 拉取。使用 multiprocessing.Queue，强制单例。
"""

import multiprocessing


class 状态总线:
    """
    状态总线。Worker 端只提供 send(类型, 载荷)；主进程通过 拉取() 即 get_nowait 拉取。
    强制单例，禁止多实例导致发布与订阅断裂。
    """

    _实例 = None

    def __init__(self):
        """阻止重复实例化；创建 multiprocessing.Queue 供 Worker 与主进程通信。"""
        if 状态总线._实例 is not None and 状态总线._实例 is not self:
            raise RuntimeError("禁止重复实例化，请使用 状态总线.获取实例()")
        状态总线._实例 = self
        self._队列 = multiprocessing.Queue()

    @classmethod
    def 获取实例(cls):
        """获取状态总线唯一实例。"""
        if cls._实例 is None:
            cls._实例 = cls()
        return cls._实例

    def 获取队列(self):
        """返回 multiprocessing.Queue()，供主进程传给 Worker；子进程 put 主进程才能拉取，禁止用 queue.Queue()。"""
        return self._队列

    def 拉取(self):
        """主进程拉取一条消息，非阻塞。有则返回 (类型, 载荷)，无则返回 None。"""
        try:
            return self._队列.get_nowait()
        except multiprocessing.queues.Empty:
            return None

    def 发布(self, 主题, 载荷):
        """主进程发布（预留）。"""
        self._队列.put((主题, 载荷))

    def 订阅(self, 主题, 回调):
        pass

    def 取消订阅(self, 主题, 回调):
        pass

    def 查询(self, 主题):
        pass
