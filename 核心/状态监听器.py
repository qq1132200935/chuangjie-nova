# -*- coding: utf-8 -*-
"""
状态监听器.py（核心/）
主进程使用。内部使用 queue.get_nowait()，捕获 Empty，不阻塞，无消息返回 None，有消息返回字典。
"""
import queue


class 状态监听器:
    def __init__(self, 状态总线实例):
        self._队列 = 状态总线实例._获取队列()

    def 轮询(self):
        """非阻塞轮询。无消息返回 None，有消息返回字典。"""
        try:
            return self._队列.get_nowait()
        except queue.Empty:
            return None


def _自测():
    """自测：连续轮询 20 次不卡死，打印读取结果。"""
    import sys
    import os
    _根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _根 not in sys.path:
        sys.path.insert(0, _根)
    from 核心.状态总线 import 状态总线
    总线 = 状态总线()
    总线.发送("测试", {"k": 1})
    监听器 = 状态监听器(总线)
    读取结果 = []
    for i in range(20):
        msg = 监听器.轮询()
        读取结果.append(msg)
    print(读取结果)
    non_none = [x for x in 读取结果 if x is not None]
    assert len(non_none) == 1 and non_none[0].get("类型") == "测试"
    print("【测试通过】非阻塞监听正常")


if __name__ == "__main__":
    _自测()
