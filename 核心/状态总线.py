# -*- coding: utf-8 -*-
"""
状态总线.py（核心/）
工作进程只能发送，主进程只能接收。内部封装 multiprocessing.Queue，只对外暴露 发送。
"""
import time
import multiprocessing


class 状态总线:
    def __init__(self):
        self._队列 = multiprocessing.Queue()

    def 发送(self, 消息类型, 数据载荷):
        """工作进程唯一入口：发送消息。不允许获取或读取。"""
        消息 = {
            "类型": 消息类型,
            "数据": 数据载荷,
            "时间戳": time.time(),
        }
        self._队列.put(消息)

    def _获取队列(self):
        """仅主进程内部使用，用于接收消息。工作进程不得调用。"""
        return self._队列


def _自测():
    """自测：创建实例、发送、主进程通过 _获取队列 读取并打印。"""
    总线 = 状态总线()
    总线.发送("运行中", {"进度": 50})
    队列 = 总线._获取队列()
    结果 = 队列.get_nowait()
    print(结果)
    assert 结果.get("类型") == "运行中"
    assert 结果.get("数据") == {"进度": 50}
    assert "时间戳" in 结果
    print("【测试通过】状态总线基础通信正常")


if __name__ == "__main__":
    _自测()
