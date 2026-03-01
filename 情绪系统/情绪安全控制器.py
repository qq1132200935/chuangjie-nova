# -*- coding: utf-8 -*-
"""
情绪安全控制器.py

职责：
- UI 情绪安全总控
- 监听状态总线
- 控制自动保存提示、三色灯、Diff 展示、动作播报、宠物状态机
- 只订阅状态，不主动调用系统核心

仅类结构与接口，不写 UI 样式与具体实现。
"""


class 情绪安全控制器:
    """
    情绪安全总控层。
    负责监听状态总线并驱动 UI 情绪组件。
    """

    def __init__(self, 状态总线实例):
        """
        依赖注入：
        - 状态总线实例
        """
        self._状态总线 = 状态总线实例

        # 子组件
        self._自动保存提示 = 自动保存文本提示()
        self._安全灯 = 三色安全灯()
        self._diff块 = Diff极简块()
        self._动作播报 = AI动作播报()
        self._宠物状态机 = 猴子宠物状态机()

    def 注册监听(self):
        """向状态总线注册订阅。仅接口。"""
        pass

    def 处理状态(self, state):
        """
        UI 只监听状态总线，不直接触碰 Worker；收到消息后调用此方法。
        state == "running" → 猴子黄灯；"done" → 绿灯；"error" → 红灯。
        """
        if state == "running":
            self._安全灯.设为黄色()
            self._宠物状态机.进入状态("running")
        elif state == "done":
            self._安全灯.设为绿色()
            self._宠物状态机.进入状态("done")
        elif state == "error":
            self._安全灯.设为红色()
            self._宠物状态机.进入状态("error")

    def 处理状态变化(self, 主题, 载荷):
        """状态总线回调入口。根据不同主题驱动不同 UI 组件。仅接口。"""
        pass


# =========================
# UI 组件层
# =========================


class 自动保存文本提示:

    def __init__(self):
        pass

    def 显示保存中(self):
        pass

    def 显示已保存(self):
        pass

    def 隐藏提示(self):
        pass


class 三色安全灯:

    def __init__(self):
        pass

    def 设为绿色(self):
        pass

    def 设为黄色(self):
        pass

    def 设为红色(self):
        pass

    def 获取当前颜色(self):
        pass


class Diff极简块:

    def __init__(self):
        pass

    def 设置差异内容(self, 旧内容, 新内容):
        pass

    def 刷新展示(self):
        pass


class AI动作播报:

    def __init__(self):
        pass

    def 播报动作(self, 动作描述):
        pass

    def 清空播报(self):
        pass


class 猴子宠物状态机:

    def __init__(self):
        pass

    def 进入状态(self, 状态名):
        pass

    def 获取当前状态(self):
        pass

    def 触发事件(self, 事件名):
        pass
