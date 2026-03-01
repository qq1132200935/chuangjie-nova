# -*- coding: utf-8 -*-
"""
资源监控器.py
单点硬监控：轮询 active_worker，判定内存与时长，超限则强制 kill；不在此文件做回滚。
"""

try:
    import psutil
except ImportError:
    psutil = None

import time


class 资源监控器:
    """
    资源监控器。唯一监控线程轮询 active_worker；超限仅 kill，返回 "killed"；不做回滚。
    """

    def __init__(self):
        self.CPU阈值 = 95
        self.内存阈值MB = 500
        self.运行时间阈值秒 = 30

    def 轮询(self, active_worker):
        """
        若 active_worker 为 None 则 return。
        使用 psutil 获取内存（RSS）与运行时长；超过 500MB 或 30 秒则 kill，返回 "killed"，否则返回 None。
        不得在此文件中做回滚逻辑。
        """
        if psutil is None:
            return None
        if active_worker is None:
            return None
        if not getattr(active_worker, "is_alive", lambda: False)():
            return None

        try:
            p = psutil.Process(active_worker.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None

        try:
            内存MB = p.memory_info().rss / (1024 * 1024)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None

        try:
            创建时间 = p.create_time()
            运行秒 = time.time() - 创建时间
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            运行秒 = 0

        if 内存MB > self.内存阈值MB or 运行秒 > self.运行时间阈值秒:
            try:
                active_worker.kill()
            except Exception:
                pass
            return "killed"
        return None

    def CPU监控接口(self):
        pass

    def 内存监控接口(self):
        pass
