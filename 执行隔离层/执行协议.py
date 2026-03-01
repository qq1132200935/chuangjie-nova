# -*- coding: utf-8 -*-
"""
执行协议.py（执行隔离层/）
主进程与子进程通信格式，JSON 序列化。
"""
import json

# 主进程 -> 子进程
KEY_代码 = "代码"
KEY_允许联网 = "允许联网"
KEY_超时 = "超时"

# 子进程 -> 主进程
KEY_成功 = "成功"
KEY_输出 = "输出"
KEY_错误 = "错误"


def 编码请求(代码: str, 允许联网: bool = False, 超时: int = 10) -> str:
    """序列化为 JSON 字符串。"""
    payload = {
        KEY_代码: 代码,
        KEY_允许联网: 允许联网,
        KEY_超时: 超时,
    }
    return json.dumps(payload, ensure_ascii=False)


def 解码请求(s: str) -> dict:
    """从 JSON 解析请求。"""
    return json.loads(s)


def 编码响应(成功: bool, 输出: str = "", 错误: str = "") -> str:
    """序列化子进程返回。"""
    payload = {
        KEY_成功: 成功,
        KEY_输出: 输出 or "",
        KEY_错误: 错误 or "",
    }
    return json.dumps(payload, ensure_ascii=False)


def 解码响应(s: str) -> dict:
    """从 JSON 解析响应。"""
    return json.loads(s)
