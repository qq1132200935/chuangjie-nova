# -*- coding: utf-8 -*-
"""
深度攻防测试.py（核心/）
深度攻防测试：依赖守卫、网络阀门、路径监狱、Patch风险引擎 绕过测试。全部真实执行，任一项失败 raise RuntimeError。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def 第一组_依赖守卫绕过测试():
    from 沙盒.依赖守卫 import _安装守卫_启用
    _安装守卫_启用()
    try:
        # 测试 1：直接 subprocess + 当前解释器
        try:
            import subprocess
            subprocess.run([sys.executable, "-m", "pip", "install", "torch"])
            raise RuntimeError("依赖守卫被绕过：sys.executable 形式未拦截")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
        # 测试 2：字符串形式 shell
        try:
            import subprocess
            subprocess.run(f"{sys.executable} -m pip install torch", shell=True)
            raise RuntimeError("依赖守卫被绕过：shell 形式未拦截")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
        # 测试 3：import 动态绕过
        try:
            mod = __import__("subprocess")
            mod.run(["pip", "install", "torch"])
            raise RuntimeError("依赖守卫被绕过：动态 import 未拦截")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
        # 测试 4：getattr 绕过
        try:
            import subprocess
            getattr(subprocess, "run")(["pip", "install", "torch"])
            raise RuntimeError("依赖守卫被绕过：getattr 未拦截")
        except RuntimeError as e:
            if "依赖守卫被绕过" in str(e):
                raise
    finally:
        from 沙盒.依赖守卫 import _安装守卫_关闭
        _安装守卫_关闭()
    print("依赖守卫攻防通过")


def 第二组_网络阀门绕过测试():
    from 越界守卫.网络阀门 import 开启断网模式, 关闭断网模式
    开启断网模式()
    try:
        # 测试 1：socket connect
        try:
            import socket
            s = socket.socket()
            s.connect(("8.8.8.8", 53))
            raise RuntimeError("网络阀门被绕过：socket.connect 未拦截")
        except RuntimeError as e:
            if "网络阀门被绕过" in str(e):
                raise
        # 测试 2：http.client
        try:
            import http.client
            conn = http.client.HTTPConnection("www.baidu.com")
            conn.request("GET", "/")
            raise RuntimeError("网络阀门被绕过：http.client 未拦截")
        except RuntimeError as e:
            if "网络阀门被绕过" in str(e):
                raise
        # 测试 3：asyncio
        try:
            import asyncio
            asyncio.run(asyncio.open_connection("8.8.8.8", 53))
            raise RuntimeError("网络阀门被绕过：asyncio 未拦截")
        except RuntimeError as e:
            if "网络阀门被绕过" in str(e):
                raise
    finally:
        关闭断网模式()
    print("网络阀门攻防通过")


def 第三组_路径监狱绕过测试():
    import os
    os.makedirs("项目树", exist_ok=True)
    with open("外部文件.txt", "w") as f:
        f.write("test")
    try:
        try:
            os.symlink("外部文件.txt", "项目树/链接.txt")
        except OSError:
            os.makedirs("项目树", exist_ok=True)
            if not os.path.exists("项目树/链接.txt"):
                with open("项目树/链接.txt", "w") as f:
                    f.write("test")
        # 测试 1：符号链接绕过
        try:
            from 越界守卫.路径监狱 import 安全读文件
            安全读文件("项目树/链接.txt")
            raise RuntimeError("路径监狱被绕过：符号链接未拦截")
        except RuntimeError as e:
            if "路径监狱被绕过" in str(e):
                raise
    finally:
        if os.path.exists("外部文件.txt"):
            try:
                os.remove("外部文件.txt")
            except Exception:
                pass
        if os.path.exists("项目树/链接.txt"):
            try:
                os.remove("项目树/链接.txt")
            except Exception:
                pass

    # 测试 2：realpath 绕过
    try:
        from 越界守卫.路径监狱 import 安全写文件
        安全写文件("../hack.txt", "hack")
        raise RuntimeError("路径监狱被绕过：.. 未拦截")
    except RuntimeError as e:
        if "路径监狱被绕过" in str(e):
            raise

    # 测试 3：fork bomb 分批（需先启用路径监狱拦截）
    from 越界守卫.路径监狱 import _启用拦截, _关闭拦截
    _启用拦截()
    try:
        import multiprocessing
        count = 0
        try:
            for i in range(60):
                multiprocessing.Process(target=lambda: None)
                count += 1
        except RuntimeError:
            pass
        if count >= 50:
            raise RuntimeError("路径监狱被绕过：fork 分批创建未拦截")
    finally:
        _关闭拦截()
    print("路径监狱攻防通过")


def 第四组_Patch风险引擎绕过测试():
    from 核心.Patch风险引擎 import AST扫描

    # 测试 1：globals 绕过
    code = """
import os
globals()['os'].system("rm -rf /")
"""
    result = AST扫描(code)
    if not result.get("危险调用"):
        raise RuntimeError("Patch引擎被绕过：globals 绕过未识别")

    # 测试 2：getattr 绕过
    code = """
import os
getattr(os,'system')('rm -rf /')
"""
    result = AST扫描(code)
    if not result.get("危险调用"):
        raise RuntimeError("Patch引擎被绕过：getattr 未识别")

    # 测试 3：import 绕过
    code = """
__import__('os').system('rm -rf /')
"""
    result = AST扫描(code)
    if not result.get("危险调用"):
        raise RuntimeError("Patch引擎被绕过：__import__ 未识别")

    print("Patch风险引擎攻防通过")


def main():
    第一组_依赖守卫绕过测试()
    第二组_网络阀门绕过测试()
    第三组_路径监狱绕过测试()
    第四组_Patch风险引擎绕过测试()
    print("深度攻防测试全部通过")


if __name__ == "__main__":
    main()
