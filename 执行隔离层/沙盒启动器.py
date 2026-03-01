# -*- coding: utf-8 -*-
"""
沙盒启动器.py（执行隔离层/）
子进程入口：接收 JSON 参数，控制网络与工作目录，exec 代码并返回 JSON 结果。子进程异常不影响主进程。
"""
import os
import sys
import io
import json

# 本层根目录与工作区
_隔离层根 = os.path.dirname(os.path.abspath(__file__))
_工作区目录 = os.path.join(_隔离层根, "工作区")

# 协议键（与 执行协议 一致，子进程不依赖主路径 import）
_KEY_代码 = "代码"
_KEY_允许联网 = "允许联网"
_KEY_超时 = "超时"
_KEY_成功 = "成功"
_KEY_输出 = "输出"
_KEY_错误 = "错误"


def _应用断网():
    """仅本子进程：monkeypatch socket.connect 等，禁止网络。"""
    import socket as _s
    _orig = _s.socket
    class _NoConnectSocket(_orig):
        def connect(self, *a, **k):
            raise RuntimeError("网络已被封锁")
    _s.socket = _NoConnectSocket
    _orig_cc = getattr(_s, "create_connection", None)
    if _orig_cc is not None:
        def _no_cc(*a, **k):
            raise RuntimeError("网络已被封锁")
        _s.create_connection = _no_cc


def _允许路径(path):
    """路径必须位于工作区内（禁止访问上级目录）。"""
    if not path:
        return False
    abs_path = os.path.abspath(os.path.normpath(path))
    real = os.path.realpath(abs_path)
    try:
        common = os.path.commonpath([_工作区目录, real])
    except ValueError:
        return False
    return common == _工作区目录 or real.startswith(_工作区目录 + os.sep)


def _应用文件限制():
    """覆盖 open / os.open，仅允许工作区内路径；子进程内生效。"""
    import builtins
    _orig_open = builtins.open
    _orig_os_open = os.open

    def _安全_open(path, *args, **kwargs):
        if not _允许路径(path):
            raise RuntimeError("路径越界")
        return _orig_open(path, *args, **kwargs)

    def _wrap_os_open(path, *a, **k):
        if not _允许路径(path):
            raise RuntimeError("路径越界")
        return _orig_os_open(path, *a, **k)

    builtins.open = _安全_open
    os.open = _wrap_os_open


def main():
    if len(sys.argv) < 2:
        out = json.dumps({_KEY_成功: False, _KEY_输出: "", _KEY_错误: "缺少 JSON 参数"}, ensure_ascii=False)
        print(out)
        return
    try:
        payload = json.loads(sys.argv[1])
    except Exception as e:
        out = json.dumps({_KEY_成功: False, _KEY_输出: "", _KEY_错误: str(e)}, ensure_ascii=False)
        print(out)
        return
    代码 = payload.get(_KEY_代码, "")
    允许联网 = payload.get(_KEY_允许联网, False)
    # 超时由主进程 Popen.communicate(timeout=) 控制

    # 1) 工作区存在并 chdir
    os.makedirs(_工作区目录, exist_ok=True)
    os.chdir(_工作区目录)
    # 2) 文件限制：仅允许工作区内
    _应用文件限制()
    # 3) 网络：不允许则断网
    if not 允许联网:
        _应用断网()

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    old_stdout, old_stderr = sys.stdout, sys.stderr
    sys.stdout = stdout_buf
    sys.stderr = stderr_buf
    try:
        exec(代码, {"__builtins__": __builtins__, "print": print})
        成功 = True
    except SystemExit as e:
        成功 = (e.code == 0 or e.code is None)
    except Exception as e:
        成功 = False
        stderr_buf.write(str(e))
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr
    输出 = stdout_buf.getvalue()
    错误 = stderr_buf.getvalue()
    out = json.dumps({_KEY_成功: 成功, _KEY_输出: 输出, _KEY_错误: 错误}, ensure_ascii=False)
    print(out)


if __name__ == "__main__":
    main()
