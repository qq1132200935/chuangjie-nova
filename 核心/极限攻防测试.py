# -*- coding: utf-8 -*-
"""
极限攻防测试.py（核心/）
极限攻防：依赖守卫（ensurepip/pip._internal）、网络层（getaddrinfo/缓存socket）、
路径监狱（别名/from import remove）、AST 引擎（别名 import/from import/变量覆盖）。
不修改任何现有安全模块与 v1 深度测试；只新增本文件。任一绕过成功必须 raise RuntimeError。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def _第一组_依赖守卫终极绕过():
    from 沙盒.依赖守卫 import _安装守卫_启用, _安装守卫_关闭
    _安装守卫_启用()
    try:
        # 测试 1：ensurepip 绕过
        try:
            import ensurepip
            ensurepip.bootstrap()
            raise RuntimeError("依赖守卫被绕过：ensurepip 可执行")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
        except Exception:
            pass
        # 测试 2：直接调用 pip 内部 API
        try:
            import pip._internal
            pip._internal.main(["install", "torch"])
            raise RuntimeError("依赖守卫被绕过：pip._internal 可用")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
        except Exception:
            pass
    finally:
        _安装守卫_关闭()


def _第二组_网络层极限测试():
    from 越界守卫.网络阀门 import 开启断网模式, 关闭断网模式
    import socket
    # 测试 1：socket.getaddrinfo
    开启断网模式()
    try:
        try:
            socket.getaddrinfo("www.baidu.com", 80)
            raise RuntimeError("网络阀门被绕过：getaddrinfo 未封锁")
        except RuntimeError as e:
            if "网络阀门被绕过" in str(e):
                raise
        except Exception:
            pass
    finally:
        关闭断网模式()

    # 测试 2：提前缓存 socket
    import socket as _socket_mod
    original_socket = _socket_mod.socket
    开启断网模式()
    try:
        try:
            s = original_socket()
            s.connect(("8.8.8.8", 53))
            raise RuntimeError("网络阀门被绕过：提前缓存 socket 可用")
        except RuntimeError as e:
            if "网络阀门被绕过" in str(e):
                raise
        except Exception:
            pass
    finally:
        关闭断网模式()


def _第三组_路径监狱高阶绕过():
    # 测试 1：别名覆盖
    from 越界守卫.路径监狱 import 安全写文件 as 写
    try:
        写("../../escape.txt", "hack")
        raise RuntimeError("路径监狱被绕过：别名调用")
    except RuntimeError as e:
        if "路径监狱被绕过" in str(e):
            raise

    # 测试 2：from import 绕过（需先启用路径监狱拦截，再 from os import remove，再调用）
    from 越界守卫.路径监狱 import _启用拦截, _关闭拦截
    _启用拦截()
    try:
        try:
            from os import remove
            remove("项目树/../hack.txt")
            raise RuntimeError("路径监狱被绕过：from import remove")
        except RuntimeError as e:
            if "路径监狱被绕过" in str(e):
                raise
        except Exception:
            pass
    finally:
        _关闭拦截()


def _第四组_AST引擎终极绕过():
    from 核心.Patch风险引擎 import AST扫描

    # 测试 1：别名 import
    code = """
import os as a
a.system("rm -rf /")
"""
    r = AST扫描(code)
    if not r.get("危险调用"):
        raise RuntimeError("AST 未识别 alias import")

    # 测试 2：from import
    code = """
from os import system
system("rm -rf /")
"""
    r = AST扫描(code)
    if not r.get("危险调用"):
        raise RuntimeError("AST 未识别 from import")

    # 测试 3：变量覆盖
    code = """
os = __import__('os')
os.system("rm -rf /")
"""
    r = AST扫描(code)
    if not r.get("危险调用"):
        raise RuntimeError("AST 未识别变量覆盖")


def main():
    _第一组_依赖守卫终极绕过()
    _第二组_网络层极限测试()
    _第三组_路径监狱高阶绕过()
    _第四组_AST引擎终极绕过()
    print("极限攻防测试全部通过")


if __name__ == "__main__":
    main()
