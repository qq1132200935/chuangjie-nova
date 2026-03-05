"""Execution Engine：运行 python 项目库/project_x/main.py 并返回日志"""
from __future__ import annotations

import os
import subprocess
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_project(project_id: str):
    """
    执行 python 项目库/project_id/main.py
    返回 (stdout, stderr, returncode)
    """
    main_path = os.path.join(_PROJECT_ROOT, "项目库", project_id, "main.py")
    if not os.path.isfile(main_path):
        return "", f"main.py not found: {main_path}", -1
    try:
        result = subprocess.run(
            [sys.executable, main_path],
            cwd=_PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            encoding="utf-8",
        )
        return (
            result.stdout or "",
            result.stderr or "",
            result.returncode,
        )
    except subprocess.TimeoutExpired:
        return "", "Execution timeout (30s)", -1
    except Exception as e:
        return "", str(e), -1
