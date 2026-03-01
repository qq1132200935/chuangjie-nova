# -*- coding: utf-8 -*-
"""
异常分级映射.py（流程控制/）
第十一模块：Pro 流程驱动。将异常映射为统一结构：等级(L1-L5)、错误类型、原因、是否可重试。
与模块交互：被 Pro流程控制器 调用；不修改三进程、不访问 UI/Sandbox 内部。
"""
from enum import Enum


class 异常等级(Enum):
    L1 = "L1"  # 语法错误
    L2 = "L2"  # 运行时错误
    L3 = "L3"  # 资源超限
    L4 = "L4"  # 安全拦截
    L5 = "L5"  # 沙盒崩溃


def 映射(异常) -> dict:
    """
    将异常映射为统一结构。
    返回 {"等级": "L1"|"L2"|"L3"|"L4"|"L5", "错误类型": str, "原因": str, "是否可重试": bool}。
    """
    if 异常 is None:
        return {"等级": "L2", "错误类型": "未知", "原因": "", "是否可重试": False}
    err = 异常
    msg = str(getattr(err, "args", (err,))[0]) if hasattr(err, "args") else str(err)
    typ = type(err).__name__

    if isinstance(err, SyntaxError):
        return {"等级": "L1", "错误类型": typ, "原因": msg, "是否可重试": False}
    if "路径越界" in msg or "禁止危险命令" in msg or "禁止 subprocess" in msg or "fork bomb" in msg or "安全拦截" in msg:
        return {"等级": "L4", "错误类型": typ, "原因": msg, "是否可重试": False}
    if "超限" in msg or "token" in msg.lower() or "字节" in msg or "资源" in msg:
        return {"等级": "L3", "错误类型": typ, "原因": msg, "是否可重试": True}
    if "崩溃" in msg or "L5" in msg or "进程" in msg and "终止" in msg:
        return {"等级": "L5", "错误类型": typ, "原因": msg, "是否可重试": False}
    # 默认运行时错误
    return {"等级": "L2", "错误类型": typ, "原因": msg, "是否可重试": True}


def 映射并返回等级(异常) -> str:
    """仅返回映射后的等级字符串，供 Pro流程控制器.异常等级接收接口 使用。"""
    d = 映射(异常)
    return d.get("等级", "L2")


# ========================= 第十一模块自测 =========================
def _自测_异常分级映射():
    d = 映射(SyntaxError("invalid syntax"))
    if d["等级"] != "L1" or not d["错误类型"] or d["是否可重试"] is not False:
        raise RuntimeError("L1 语法错误映射失败")

    d2 = 映射(RuntimeError("路径越界"))
    if d2["等级"] != "L4":
        raise RuntimeError("L4 安全拦截映射失败")

    d3 = 映射(RuntimeError("输出字节超限"))
    if d3["等级"] != "L3" or d3["是否可重试"] is not True:
        raise RuntimeError("L3 资源超限映射失败")

    d4 = 映射(RuntimeError("沙盒崩溃"))
    if d4["等级"] != "L5":
        raise RuntimeError("L5 映射失败")

    d5 = 映射(ValueError("xxx"))
    if d5["等级"] != "L2":
        raise RuntimeError("L2 运行时映射失败")

    if 映射并返回等级(SyntaxError("x")) != "L1":
        raise RuntimeError("映射并返回等级失败")
    print("异常分级映射测试通过")


if __name__ == "__main__":
    _自测_异常分级映射()
