# -*- coding: utf-8 -*-
"""
子进程执行器.py（执行隔离层/）
主进程调用接口：安全执行(代码, 允许联网, 超时) -> dict。通过子环境 Python 运行 沙盒启动器.py，不直接执行 AI 代码。
"""
import os
import sys
import subprocess
import json

_隔离层根 = os.path.dirname(os.path.abspath(__file__))
_项目根 = os.path.dirname(_隔离层根)
_沙盒启动器路径 = os.path.join(_隔离层根, "沙盒启动器.py")

# 协议键
_KEY_成功 = "成功"
_KEY_输出 = "输出"
_KEY_错误 = "错误"


def 安全执行(
    代码: str,
    允许联网: bool = False,
    超时: int = 10,
) -> dict:
    """
    在子进程子环境中执行代码，不污染主进程。
    返回 {"成功": bool, "输出": str, "错误": str}。
    """
    from 执行隔离层.虚拟环境管理 import 获取解释器路径
    解释器 = 获取解释器路径()
    payload = {
        "代码": 代码,
        "允许联网": 允许联网,
        "超时": 超时,
    }
    args_json = json.dumps(payload, ensure_ascii=False)
    cmd = [解释器, _沙盒启动器路径, args_json]
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=_项目根,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        try:
            out, err = proc.communicate(timeout=超时)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            return {"成功": False, "输出": "", "错误": "执行超时"}
        # 子进程约定：最后一行 stdout 为 JSON，之前可能为代码产生的 stdout（如 os.system 输出）
        raw = (out or "").strip()
        lines = raw.split("\n")
        last = lines[-1] if lines else "{}"
        prev_out = "\n".join(lines[:-1]) if len(lines) > 1 else ""
        try:
            result = json.loads(last)
        except json.JSONDecodeError:
            result = {"成功": False, "输出": raw, "错误": err or ""}
        输出 = (prev_out + "\n" + result.get("输出", "")).strip() if prev_out else result.get("输出", "")
        错误 = (err or "").strip() + (result.get("错误", "") and ("\n" + result.get("错误", "")) or "")
        return {
            "成功": result.get("成功", False),
            "输出": 输出,
            "错误": 错误.strip(),
        }
    except Exception as e:
        return {"成功": False, "输出": "", "错误": str(e)}
