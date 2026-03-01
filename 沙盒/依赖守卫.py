# -*- coding: utf-8 -*-
"""
依赖守卫.py
依赖白名单管理及校验接口预留。
不实现真实依赖拦截或包管理逻辑。
第七模块：禁止全局 pip、白名单检查、subprocess/os.system 拦截。
"""
import os
import sys
import json
import subprocess as _subprocess_module
import builtins

# 第七模块：白名单路径与 monkeypatch 备份
_白名单路径 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "allowed_packages.json")
_原subprocess_run = None
_原subprocess_Popen = None
_原os_system = None
_安装守卫已启用 = False


def 检查白名单(包名: str) -> bool:
    """不在白名单则 raise RuntimeError(\"依赖不在白名单\")。"""
    try:
        with open(_白名单路径, "r", encoding="utf-8") as f:
            allowed = json.load(f)
    except Exception:
        allowed = []
    if 包名.strip() not in allowed:
        raise RuntimeError("依赖不在白名单")
    return True


def _内部_仅白名单安装(包名: str):
    """内部私有函数：仅 安全安装 调用，使用原始 subprocess，不暴露。"""
    检查白名单(包名)
    exe = sys.executable
    runner = _原subprocess_run if _原subprocess_run is not None else _subprocess_module.run
    runner(
        [exe, "-m", "pip", "install", 包名],
        check=False,
        capture_output=True,
        timeout=120,
    )


def 安全安装(包名: str):
    """唯一允许安装路径：仅白名单，通过内部私有函数执行。"""
    _内部_仅白名单安装(包名)


def _命令含禁止pip(args, kwargs):
    """只要命令中包含 pip install 一律拦截：列表、字符串、shell、getattr、import 统一。"""
    def norm(s):
        return (s or "").strip().lower().replace("  ", " ")
    cmd = ""
    if args:
        a0 = args[0]
        if isinstance(a0, (list, tuple)):
            cmd = " ".join(str(x) for x in a0)
        else:
            cmd = str(a0)
    if kwargs.get("shell") and args:
        cmd = str(args[0]) if args else ""
    cmd = norm(cmd)
    if "pip install" in cmd:
        return True
    return False


def _安装守卫_启用():
    """Monkeypatch subprocess.run, subprocess.Popen, os.system 拦截 pip install。"""
    global _原subprocess_run, _原subprocess_Popen, _原os_system, _安装守卫已启用
    if _安装守卫已启用:
        return
    _原subprocess_run = _subprocess_module.run
    _原subprocess_Popen = _subprocess_module.Popen
    _原os_system = os.system

    def _run(*args, **kwargs):
        if _命令含禁止pip(args, kwargs):
            raise RuntimeError("禁止通过 subprocess 调用 pip")
        return _原subprocess_run(*args, **kwargs)

    def _Popen(*args, **kwargs):
        if _命令含禁止pip(args, kwargs):
            raise RuntimeError("禁止通过 subprocess 调用 pip")
        return _原subprocess_Popen(*args, **kwargs)

    def _system(cmd):
        if cmd and "pip install" in str(cmd).lower():
            raise RuntimeError("禁止通过 subprocess 调用 pip")
        return _原os_system(cmd)

    _subprocess_module.run = _run
    _subprocess_module.Popen = _Popen
    os.system = _system
    _安装守卫已启用 = True


def _安装守卫_关闭():
    """恢复原始 subprocess / os.system。"""
    global _安装守卫已启用
    if not _安装守卫已启用:
        return
    if _原subprocess_run is not None:
        _subprocess_module.run = _原subprocess_run
    if _原subprocess_Popen is not None:
        _subprocess_module.Popen = _原subprocess_Popen
    if _原os_system is not None:
        os.system = _原os_system
    _安装守卫已启用 = False


class 依赖守卫:
    """
    依赖白名单管理类。
    预留依赖校验接口，不实现真实拦截或 pip/包解析。
    """

    def __init__(self):
        """预留：初始化白名单存储。不实现具体数据结构。"""
        pass

    def 加入白名单(self, name):
        """
        将依赖名称加入白名单。
        仅方法签名，不实现真实校验或存储逻辑。
        :param name: 依赖名称（预留参数语义）
        """
        pass

    def 移出白名单(self, name):
        """
        从白名单移除依赖名称。
        仅方法签名，不实现。
        :param name: 依赖名称（预留参数语义）
        """
        pass

    def 校验(self, name):
        """
        校验依赖是否在白名单内。
        预留接口，不实现真实拦截或解析。
        :param name: 待校验依赖名称
        :return: 预留返回值语义（如 bool），不实现逻辑
        """
        pass


# ========================= 第七模块自测 =========================
def _自测_依赖守卫():
    _安装守卫_启用()
    try:
        try:
            _subprocess_module.run(["pip", "install", "x"], capture_output=True, timeout=1)
            raise RuntimeError("subprocess pip 应被拦截")
        except RuntimeError as e:
            if "禁止" not in str(e):
                raise
        try:
            os.system("pip install x")
            raise RuntimeError("os.system pip 应被拦截")
        except RuntimeError as e:
            if "禁止" not in str(e):
                raise
        安全安装("json")
    finally:
        _安装守卫_关闭()
    print("依赖守卫测试通过")


def _自测_白名单():
    try:
        检查白名单("numpy")
    except RuntimeError:
        raise RuntimeError("numpy 应在白名单")
    try:
        检查白名单("torch")
        raise RuntimeError("torch 应不在白名单")
    except RuntimeError as e:
        if "依赖不在白名单" not in str(e):
            raise
    print("白名单机制测试通过")


if __name__ == "__main__":
    _自测_白名单()
    _自测_依赖守卫()
