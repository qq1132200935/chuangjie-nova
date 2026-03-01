# -*- coding: utf-8 -*-
"""
Pro流程控制器.py（流程控制/）

流程控制层职责：
1. 需求拆解
2. 目录生成
3. 验收挂载
4. 管理系统运行异常等级（L1-L5）
5. 单步失败回退
6. checkpoint 回溯
7. 任务树绑定 FSM、阶段回退、自动回退（第十一模块）

与模块交互：调用 状态机引擎、异常分级映射、越界守卫；不修改三进程入口。
"""


# 阶段枚举与数据驱动 FSM 阶段名对应（与 阶段转移表.json 一致）
阶段枚举到字符串 = {
    "需求阶段": "REQUIREMENT",
    "架构阶段": "ARCH",
    "结构阶段": "STRUCTURE",
    "任务拆分阶段": "TASK_SPLIT",
    "执行阶段": "EXECUTE",
    "校验阶段": "VERIFY",
    "完成阶段": "COMPLETE",
}


class Pro流程控制器:
    """
    Pro 流程控制器。

    ⚠ 设计原则：
    - 只管理“运行异常等级”
    - 不参与风险评估
    - 不读取风险等级
    - 只接收“映射异常等级”
    """

    def __init__(self):
        # -------------------------
        # 系统运行异常等级（唯一运行入口）
        # -------------------------
        self.异常等级 = None  # L1 | L2 | L3 | L4 | L5

        # -------------------------
        # checkpoint 回溯字段
        # -------------------------
        self.checkpoint回溯 = None

        # -------------------------
        # 回退日志（第十一模块）
        # -------------------------
        self.回退日志 = []

    # =========================
    # 异常等级接收接口
    # =========================

    def 异常等级接收接口(self, 映射异常等级):
        """
        接收补丁安全控制器转译后的异常等级。

        ⚠ 只允许接收“映射异常等级”
        不允许读取风险等级。
        """
        self.异常等级 = 映射异常等级

    def 异常映射并接收(self, 异常):
        """第十一模块：将异常经 异常分级映射 转译后写入 异常等级，并返回统一结构。"""
        from 流程控制.异常分级映射 import 映射, 映射并返回等级
        等级 = 映射并返回等级(异常)
        self.异常等级接收接口(等级)
        return 映射(异常)

    # =========================
    # 流程接口层
    # =========================

    def 需求拆解接口(self):
        pass

    def 目录生成接口(self):
        pass

    def 验收挂载接口(self):
        pass

    def 单步失败回退接口(self):
        pass

    # =========================
    # 第五模块 FSM 通电：阶段推进改为调用 fsm.transition，任务成功后校验锚点
    # =========================

    def 阶段推进(self, fsm, 目标阶段, 当前任务树状态):
        """原阶段推进逻辑改为调用 fsm.transition。"""
        if hasattr(fsm, "transition"):
            fsm.transition(目标阶段, 当前任务树状态)
        elif hasattr(fsm, "阶段推进"):
            fsm.阶段推进(目标阶段)

    def 校验锚点并回滚(self, fsm, 外部hash):
        """任务成功后调用 fsm.校验锚点(外部hash)，若 False 触发回滚。"""
        if not hasattr(fsm, "校验锚点"):
            return True
        ok = fsm.校验锚点(外部hash)
        if not ok:
            self.异常等级 = "L5"
        return ok

    # =========================
    # FSM 数据化通电：使用 数据驱动FSM引擎，阶段名全部字符串
    # =========================

    def 创建数据驱动FSM(self, 状态总线=None):
        """返回 数据驱动FSM引擎 实例，用于 fsm.transition(\"ARCH\", 当前任务树状态) 等字符串阶段推进。"""
        from 状态机引擎.状态机核心 import 数据驱动FSM引擎
        return 数据驱动FSM引擎(状态总线=状态总线)

    # =========================
    # 第十一模块 任务树绑定 FSM、阶段回退、自动回退
    # =========================

    def 同步任务树阶段(self, 任务树状态, fsm):
        """阶段变化后，将 FSM 当前阶段同步到任务树状态（任务树绑定 FSM）。任务树状态 为可变 dict，会写入 fsm_stage。"""
        if 任务树状态 is None:
            return
        if hasattr(fsm, "当前阶段"):
            stage = getattr(fsm.当前阶段, "value", fsm.当前阶段) or str(fsm.当前阶段)
            任务树状态["fsm_stage"] = stage

    def 阶段回退(self, fsm, 状态总线=None):
        """回退到上一安全阶段（上一阶段）；支持阶段回退。"""
        if not hasattr(fsm, "上一阶段") or not hasattr(fsm, "当前阶段"):
            return
        prev = fsm.上一阶段
        if prev is None:
            return
        fsm.当前阶段 = prev
        fsm.上一阶段 = None
        if 状态总线 is not None and hasattr(状态总线, "获取队列"):
            try:
                状态总线.获取队列().put(("阶段回退", {"目标阶段": str(prev)}))
            except Exception:
                pass

    def 自动回退(self, fsm, 状态总线=None, 失败原因=None):
        """阶段失败时自动回退至上一安全阶段，输出回退日志，触发状态总线通知。"""
        if not hasattr(fsm, "上一阶段") or not hasattr(fsm, "当前阶段"):
            return
        from_phase = str(getattr(fsm.当前阶段, "value", fsm.当前阶段))
        self.阶段回退(fsm, 状态总线)
        to_phase = str(getattr(fsm.当前阶段, "value", fsm.当前阶段))
        log_entry = {"从": from_phase, "到": to_phase, "原因": 失败原因 or ""}
        self.回退日志.append(log_entry)
        if 状态总线 is not None and hasattr(状态总线, "获取队列"):
            try:
                状态总线.获取队列().put(("回退日志", log_entry))
            except Exception:
                pass

    # =========================
    # 第八模块 网络阀门通电：UI 可控制断网
    # =========================

    def 设置网络状态(self, 是否开启: bool):
        """是否开启=True 为开启断网模式，False 为关闭。调用 越界守卫.网络阀门。"""
        from 越界守卫.网络阀门 import 开启断网模式, 关闭断网模式
        if 是否开启:
            开启断网模式()
        else:
            关闭断网模式()


# ========================= 第十一模块 Pro 流程控制器自测 =========================
def _自测_Pro流程控制器():
    ctrl = Pro流程控制器()
    # 异常映射并接收
    d = ctrl.异常映射并接收(SyntaxError("invalid"))
    if d.get("等级") != "L1" or ctrl.异常等级 != "L1":
        raise RuntimeError("异常映射并接收失败")
    # 创建 FSM、同步任务树、阶段回退、自动回退
    fsm = ctrl.创建数据驱动FSM()
    task_tree = {}
    fsm.transition("ARCH", task_tree)
    ctrl.同步任务树阶段(task_tree, fsm)
    if task_tree.get("fsm_stage") != "ARCH":
        raise RuntimeError("同步任务树阶段失败")
    ctrl.阶段回退(fsm)
    if fsm.当前阶段 != "REQUIREMENT":
        raise RuntimeError("阶段回退失败")
    fsm.transition("ARCH", {})
    fsm.transition("STRUCTURE", {})
    ctrl.自动回退(fsm, 失败原因="测试")
    if len(ctrl.回退日志) < 1:
        raise RuntimeError("自动回退未写日志")
    print("Pro流程控制器测试通过")


if __name__ == "__main__":
    _自测_Pro流程控制器()