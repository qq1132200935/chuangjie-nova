# -*- coding: utf-8 -*-
"""
状态机核心.py
Pro 模式严格有限状态机核心：阶段游标、校验锚点、推进与回退接口。
基于枚举驱动，不使用 if/else 链，不实现真实哈希与业务逻辑。
第五模块：FSM引擎封装，阶段转移表、transition、stage_hash、校验锚点回滚。
"""
import os
import json
import hashlib

from .阶段枚举 import 阶段


# 阶段枚举到转移表 key 的映射（阶段转移表.json 使用英文 key）
_阶段到key = {
    阶段.需求阶段: "REQUIREMENT",
    阶段.架构阶段: "ARCH",
    阶段.结构阶段: "STRUCTURE",
    阶段.任务拆分阶段: "TASK_SPLIT",
    阶段.执行阶段: "EXECUTE",
    阶段.校验阶段: "VERIFY",
    阶段.完成阶段: "COMPLETE",
}


class FSM引擎封装:
    """可验证引擎：阶段转移表校验、transition、stage_hash、校验锚点回滚。"""
    当前阶段 = None
    上一阶段 = None
    阶段转移表 = None
    stage_hash = None

    def __init__(self, 状态总线=None):
        self.当前阶段 = 阶段.需求阶段
        self.上一阶段 = None
        self.阶段转移表 = None
        self.stage_hash = None
        self._状态总线 = 状态总线
        self._加载转移表()

    def _加载转移表(self):
        _dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(_dir, "阶段转移表.json")
        with open(path, "r", encoding="utf-8") as f:
            self.阶段转移表 = json.load(f)

    def transition(self, 目标阶段, 当前任务树状态):
        """校验转移表是否允许 当前阶段->目标阶段，合法则更新阶段并计算 hash。"""
        cur_key = _阶段到key.get(self.当前阶段)
        if cur_key is None:
            raise ValueError("非法阶段跳转")
        allowed = self.阶段转移表.get(cur_key, [])
        target_key = _阶段到key.get(目标阶段)
        if target_key is None or target_key not in allowed:
            raise ValueError("非法阶段跳转")
        self.上一阶段 = self.当前阶段
        self.当前阶段 = 目标阶段
        self.计算hash(当前任务树状态)

    def 计算hash(self, 任务树状态):
        """序列化 当前阶段+任务树状态，sha256 保存到 stage_hash。"""
        data = (str(self.当前阶段), str(任务树状态))
        self.stage_hash = hashlib.sha256(repr(data).encode()).hexdigest()

    def 校验锚点(self, 外部hash):
        """若与 stage_hash 不一致：回退到上一阶段、推送 L5、返回 False。"""
        if 外部hash != self.stage_hash:
            self.当前阶段 = self.上一阶段
            from .校验锚点 import 推送L5
            推送L5(self._状态总线)
            return False
        return True


class 状态机核心:
    """
    状态机核心类。
    持当前阶段游标与阶段校验哈希字段，提供阶段推进与回退接口。
    不实现真实哈希计算与流程逻辑。
    """

    def __init__(self):
        """当前阶段游标。类型预留：阶段 枚举。"""
        self.当前阶段游标 = 阶段.需求阶段
        """阶段校验锚点字段，用于哈希校验。仅预留，不实现真实哈希。"""
        self.阶段校验哈希 = None

    def 阶段推进(self, 目标阶段):
        """
        将当前阶段推进到目标阶段。
        基于枚举驱动，不写 if/else 链，不实现真实流程逻辑。
        :param 目标阶段: 阶段 枚举成员。
        """
        pass

    def 阶段回退(self, 目标阶段):
        """
        阶段回退接口（仅结构预留）。
        不实现真实回退逻辑。
        :param 目标阶段: 阶段 枚举成员。
        """
        pass


# =========================
# 数据驱动 FSM：纯 JSON 驱动，不依赖 阶段枚举.py，transition 接受字符串阶段名
# =========================


class 数据驱动FSM引擎:
    """纯数据驱动引擎：阶段名全部字符串，仅依赖 阶段转移表.json。"""
    当前阶段 = None
    上一阶段 = None
    转移表 = None
    stage_hash = None

    def __init__(self, 状态总线=None, 初始阶段=None):
        self._状态总线 = 状态总线
        self._加载转移表()
        if 初始阶段 is not None:
            self.当前阶段 = 初始阶段
        else:
            self.当前阶段 = list(self.转移表.keys())[0] if self.转移表 else None
        self.上一阶段 = None
        self.stage_hash = None

    def _加载转移表(self):
        _dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(_dir, "阶段转移表.json")
        with open(path, "r", encoding="utf-8") as f:
            self.转移表 = json.load(f)

    def transition(self, 目标阶段, 当前任务树状态):
        """目标阶段 为字符串。若不在 转移表[当前阶段] 中则 raise ValueError("非法阶段跳转")。"""
        if self.当前阶段 is None or self.转移表 is None:
            raise ValueError("非法阶段跳转")
        allowed = self.转移表.get(self.当前阶段, [])
        if 目标阶段 not in allowed:
            raise ValueError("非法阶段跳转")
        self.上一阶段 = self.当前阶段
        self.当前阶段 = 目标阶段
        self.计算hash(当前任务树状态)

    def 计算hash(self, 任务树状态):
        """json.dumps(..., sort_keys=True) + sha256，保存到 self.stage_hash。"""
        data = {"当前阶段": self.当前阶段, "任务树状态": 任务树状态}
        self.stage_hash = hashlib.sha256(
            json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()

    def 校验锚点(self, 外部hash):
        """若与 stage_hash 不同：当前阶段=上一阶段，推送L5，return False；否则 return True。"""
        if 外部hash != self.stage_hash:
            self.当前阶段 = self.上一阶段
            from .校验锚点 import 推送L5
            推送L5(self._状态总线)
            return False
        return True
