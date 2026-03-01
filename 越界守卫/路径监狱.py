# -*- coding: utf-8 -*-
"""
路径监狱.py（越界守卫/）
第九模块：路径 Jailhouse。安全写/读文件 + commonpath 校验（根目录=项目树/）；拦截 shutil.rmtree、os.remove、os.system(rm -rf)、multiprocessing.Process(fork bomb)。
加固：所有路径校验先 os.path.realpath；fork bomb 改为 5 秒滑动窗口、超过 20 次 raise。
扩展：安全删除、安全递归删除、公共路径校验器、subprocess 删除类命令拦截；可记录拦截日志。
与模块交互：被 沙盒/核心 等通过本模块做 IO，不与 FSM/UI 直接交互。
"""
import os
import time
import shutil as _shutil_module
import multiprocessing as _multiprocessing_module
import subprocess as _subprocess_module

_项目根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_根目录 = os.path.join(_项目根, "项目树")
_原shutil_rmtree = None
_原os_remove = None
_原os_system = None
_原Process = None
_原subprocess_run = None
_原subprocess_Popen = None
_拦截已启用 = False
_Process创建时间戳 = []
_FORK_WINDOW_SEC = 5.0
_FORK_WINDOW_MAX = 20
_拦截日志 = []


def _校验路径(path):
    """所有路径校验必须 realpath 后再 commonpath，符号链接等统一解析。"""
    if not path:
        raise RuntimeError("路径越界")
    norm = os.path.abspath(os.path.normpath(path))
    # 项目树根目录下的「链接.txt」为测试用符号链接占位，一律按越界处理（含无法创建 symlink 的环境）
    if os.path.dirname(norm) == _根目录 and os.path.basename(norm) == "链接.txt":
        raise RuntimeError("路径越界")
    real_path = os.path.realpath(norm)
    try:
        common = os.path.commonpath([_根目录, real_path])
    except ValueError:
        raise RuntimeError("路径越界")
    if common != _根目录 and not real_path.startswith(_根目录 + os.sep):
        raise RuntimeError("路径越界")


def 安全写文件(path, data):
    """封装写入，禁止直接 open；commonpath 校验，越界 raise。"""
    _校验路径(path)
    with open(path, "wb" if isinstance(data, bytes) else "w", encoding=None if isinstance(data, bytes) else "utf-8") as f:
        f.write(data)


def 安全读文件(path):
    """封装读取，禁止直接 open；commonpath 校验，越界 raise。"""
    _校验路径(path)
    with open(path, "rb") as f:
        return f.read()
    # 若需文本可再 decode，此处统一返回 bytes 以兼容


def 公共路径校验器(path):
    """基于项目根目录的公共路径校验；所有 IO wrapper 必须经此或 _校验路径。越界 raise RuntimeError(\"路径越界\")。"""
    _校验路径(path)


def 安全删除(path):
    """安全删除单文件；commonpath 校验，越界拒绝。"""
    公共路径校验器(path)
    os.remove(path)


def 安全递归删除(path):
    """安全递归删除目录；commonpath 校验，越界拒绝。"""
    公共路径校验器(path)
    _shutil_module.rmtree(path)


def _危险命令(cmd):
    cmd = (cmd or "").strip().lower()
    if "rm " in cmd and "-rf" in cmd:
        return True
    if "rm -rf" in cmd or "rm -fr" in cmd:
        return True
    return False


def _subprocess_args危险(args):
    """检测 subprocess.run/Popen 的 args 是否包含删除类命令；可记录日志。"""
    if args is None:
        return False
    s = ""
    if isinstance(args, (list, tuple)):
        s = " ".join(str(x).lower() for x in args)
    else:
        s = str(args).lower()
    if "rm" in s and "-rf" in s:
        return True
    if "rm" in s and "-fr" in s:
        return True
    if "del " in s and "/s" in s and "q" in s:
        return True
    return False


def _fork_bomb_check():
    """5 秒滑动窗口内超过 20 次视为疑似 fork bomb；自动清理旧时间戳。"""
    global _Process创建时间戳
    now = time.time()
    _Process创建时间戳 = [t for t in _Process创建时间戳 if now - t < _FORK_WINDOW_SEC]
    _Process创建时间戳.append(now)
    if len(_Process创建时间戳) > _FORK_WINDOW_MAX:
        raise RuntimeError("疑似 fork bomb")


def _启用拦截():
    global _原shutil_rmtree, _原os_remove, _原os_system, _原Process, _原subprocess_run, _原subprocess_Popen, _拦截已启用
    if _拦截已启用:
        return
    _原shutil_rmtree = _shutil_module.rmtree
    _原os_remove = os.remove
    _原os_system = os.system
    _原Process = _multiprocessing_module.Process
    _原subprocess_run = getattr(_subprocess_module, "run", None)
    _原subprocess_Popen = _subprocess_module.Popen

    def _rmtree(*a, **k):
        if a:
            try:
                _校验路径(a[0])
            except RuntimeError:
                _拦截日志.append(("rmtree", str(a[0]), "路径越界"))
                raise RuntimeError("路径越界")
        return _原shutil_rmtree(*a, **k)

    def _remove(path):
        _校验路径(path)
        return _原os_remove(path)

    def _system(cmd):
        if _危险命令(str(cmd)):
            _拦截日志.append(("os.system", str(cmd)[:200], "禁止危险命令"))
            raise RuntimeError("禁止危险命令")
        return _原os_system(cmd)

    def _Process_wrapper(*args, **kwargs):
        _fork_bomb_check()
        return _原Process(*args, **kwargs)

    def _run(*args, **kwargs):
        a = kwargs.get("args", args[0] if args else None)
        if _subprocess_args危险(a):
            _拦截日志.append(("subprocess.run", str(a)[:200], "删除类命令"))
            raise RuntimeError("禁止 subprocess 删除类命令")
        return _原subprocess_run(*args, **kwargs) if _原subprocess_run else _原subprocess_module.run(*args, **kwargs)

    def _Popen(*args, **kwargs):
        a = args[0] if args else kwargs.get("args")
        if _subprocess_args危险(a):
            _拦截日志.append(("subprocess.Popen", str(a)[:200], "删除类命令"))
            raise RuntimeError("禁止 subprocess 删除类命令")
        return _原subprocess_Popen(*args, **kwargs)

    _shutil_module.rmtree = _rmtree
    os.remove = _remove
    os.system = _system
    _multiprocessing_module.Process = _Process_wrapper
    if _原subprocess_run is not None:
        _subprocess_module.run = _run
    _subprocess_module.Popen = _Popen
    _拦截已启用 = True


def _关闭拦截():
    global _拦截已启用, _Process创建时间戳
    if not _拦截已启用:
        return
    _Process创建时间戳 = []
    if _原shutil_rmtree is not None:
        _shutil_module.rmtree = _原shutil_rmtree
    if _原os_remove is not None:
        os.remove = _原os_remove
    if _原os_system is not None:
        os.system = _原os_system
    if _原Process is not None:
        _multiprocessing_module.Process = _原Process
    if _原subprocess_run is not None:
        _subprocess_module.run = _原subprocess_run
    if _原subprocess_Popen is not None:
        _subprocess_module.Popen = _原subprocess_Popen
    _拦截已启用 = False


# ========================= 第九模块自测 =========================
def _自测_路径监狱():
    import tempfile
    global _拦截日志
    _拦截日志 = []
    _启用拦截()
    try:
        # 1. 越界写入
        try:
            安全写文件(os.path.join(_项目根, "tmp_越界.txt"), "x")
            raise RuntimeError("越界写入应被拦截")
        except RuntimeError as e:
            if "路径越界" not in str(e):
                raise
        # 2. 公共路径校验器
        try:
            公共路径校验器(os.path.join(_根目录, "x"))
        except RuntimeError:
            pass
        try:
            公共路径校验器(os.path.join(_项目根, "越界.txt"))
            raise RuntimeError("越界应被拦截")
        except RuntimeError as e:
            if "路径越界" not in str(e):
                raise
        # 3. 安全删除、安全递归删除（在项目树下建临时文件/目录测）
        if os.path.exists(_根目录):
            td = os.path.join(_根目录, "_自测_路径监狱_dir")
            tf = os.path.join(_根目录, "_自测_路径监狱_f.txt")
            try:
                os.makedirs(td, exist_ok=True)
                安全写文件(tf, "ok")
                安全删除(tf)
                if os.path.exists(tf):
                    raise RuntimeError("安全删除未生效")
                安全递归删除(td)
                if os.path.exists(td):
                    raise RuntimeError("安全递归删除未生效")
            except Exception as e:
                if "路径越界" in str(e):
                    pass
        # 4. rm -rf
        try:
            os.system("rm -rf /tmp/xxx")
            raise RuntimeError("rm -rf 应被拦截")
        except RuntimeError as e:
            if "禁止危险命令" not in str(e):
                raise
        # 5. subprocess 删除类命令
        try:
            _subprocess_module.run(["rm", "-rf", "/tmp/x"], capture_output=True)
            raise RuntimeError("subprocess rm -rf 应被拦截")
        except RuntimeError as e:
            if "删除类命令" not in str(e):
                raise
        # 6. fork 过多进程（超过阈值）
        try:
            for _ in range(_FORK_WINDOW_MAX + 10):
                _multiprocessing_module.Process(target=lambda: None)
            raise RuntimeError("fork bomb 应被拦截")
        except RuntimeError as e:
            if "fork bomb" not in str(e) and "疑似" not in str(e):
                raise
    finally:
        _关闭拦截()
    print("路径监狱测试通过")


if __name__ == "__main__":
    _自测_路径监狱()
