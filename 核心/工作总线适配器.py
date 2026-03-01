# -*- coding: utf-8 -*-
"""
工作总线适配器.py（核心/）
工作进程只能拿到此适配器，只能 发送，无任何读取能力。不允许传入 Queue。
"""
import sys
import os

# 保证可引用 核心/状态总线
_根目录 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根目录 not in sys.path:
    sys.path.insert(0, _根目录)


class 工作总线适配器:
    def __init__(self, 状态总线实例):
        self._总线 = 状态总线实例

    def 发送(self, 消息类型, 数据载荷):
        """工作进程唯一可调用的方法。无获取队列、无读取。"""
        self._总线.发送(消息类型, 数据载荷)


def _自测():
    """自测：模拟工作进程用 adapter.发送；主进程用总线._获取队列 验证收到。"""
    from 核心.状态总线 import 状态总线
    总线 = 状态总线()
    适配器 = 工作总线适配器(总线)
    适配器.发送("完成", {"结果": "成功"})
    队列 = 总线._获取队列()
    结果 = 队列.get(timeout=2)
    print(结果)
    assert 结果.get("类型") == "完成"
    assert 结果.get("数据") == {"结果": "成功"}
    print("【测试通过】工作进程无读取能力")


if __name__ == "__main__":
    _自测()
