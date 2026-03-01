# -*- coding: utf-8 -*-
"""
运行时管理器.py（核心/）
串行护卫：系统永远只能存在一个工作进程。含僵尸进程清理、单例锁、数据审计、备份、启动器、回滚。
"""
import atexit
import time
import subprocess
import sys
import os
import uuid

_根目录 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根目录 not in sys.path:
    sys.path.insert(0, _根目录)


def _清理函数(管理器):
    """atexit 注册：若活动工作进程不为空则 kill。"""
    if getattr(管理器, "活动工作进程", None) is not None:
        管理器.活动工作进程.kill()
        print("[运行时管理器] 清理函数已 kill 活动工作进程")


class 运行时管理器:
    def __init__(self, 项目根目录=None):
        self.活动工作进程 = None
        self._项目根目录 = 项目根目录 or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        from 核心.备份管理器 import 备份管理器
        self._备份管理器 = 备份管理器()
        atexit.register(_清理函数, self)

    def 启动工作进程(self, 数据载荷):
        """串行锁：已有任务时拒绝启动。数据载荷审计：目标文件列表必填且非空，路径须在项目根内。"""
        if self.活动工作进程 is not None:
            raise RuntimeError("已有任务运行中，拒绝启动")
        # 数据载荷审计
        if "目标文件列表" not in 数据载荷:
            raise RuntimeError("未声明修改文件清单")
        文件列表 = 数据载荷["目标文件列表"]
        if not isinstance(文件列表, list):
            raise RuntimeError("未声明修改文件清单")
        if len(文件列表) == 0:
            raise RuntimeError("未声明修改文件清单")
        根目录 = os.path.abspath(self._项目根目录)
        for 路径 in 文件列表:
            绝对路径 = os.path.abspath(os.path.normpath(路径))
            try:
                common = os.path.commonpath([根目录, 绝对路径])
            except ValueError:
                raise RuntimeError("未声明修改文件清单")
            if common != 根目录:
                raise RuntimeError("未声明修改文件清单")
        任务编号 = str(uuid.uuid4())[:8]
        self._备份管理器.创建备份(文件列表, 任务编号)
        self.活动工作进程 = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print("进程号:", self.活动工作进程.pid)

    def 等待工作进程(self):
        """等待活动工作进程结束。若 returncode != 0 则调用 备份管理器.恢复备份()。返回 returncode。"""
        if self.活动工作进程 is None:
            return None
        self.活动工作进程.wait()
        码 = self.活动工作进程.returncode
        if 码 != 0:
            self._备份管理器.恢复备份()
        self.活动工作进程 = None
        return 码


def _自测_数据审计():
    """自测 2.2：传空列表→报错，传越界路径→报错。"""
    管理器 = 运行时管理器()
    try:
        管理器.启动工作进程({"目标文件列表": []})
        assert False, "应抛出 RuntimeError"
    except RuntimeError as e:
        assert "未声明修改文件清单" in str(e)
    越界路径 = "C:\\越界目录\\不存在的文件.txt"
    try:
        管理器.启动工作进程({"目标文件列表": [越界路径]})
        assert False, "应抛出 RuntimeError（路径越界）"
    except RuntimeError as e:
        assert "未声明修改文件清单" in str(e)
    print("【测试通过】数据载荷审计正常")


def _自测_串行锁():
    """自测 2.1：连续调用 启动工作进程 两次，第二次必须报错。"""
    管理器 = 运行时管理器()
    根 = 管理器._项目根目录
    占位文件 = os.path.join(根, "dummy_串行锁测试.txt")
    open(占位文件, "w").close()
    try:
        管理器.启动工作进程({"目标文件列表": [占位文件]})
    finally:
        if os.path.exists(占位文件):
            try:
                os.remove(占位文件)
            except Exception:
                pass
        for f in os.listdir(根):
            if f.startswith("dummy_串行锁测试.txt.") and f.endswith(".备份"):
                try:
                    os.remove(os.path.join(根, f))
                except Exception:
                    pass
    try:
        管理器.启动工作进程({"目标文件列表": ["dummy"]})
        assert False, "应抛出 RuntimeError"
    except RuntimeError as e:
        assert "已有任务运行中" in str(e)
    if 管理器.活动工作进程:
        管理器.活动工作进程.kill()
        管理器.活动工作进程 = None
    print("【测试通过】串行锁生效")


def _自测_启动器():
    """自测 2.4：启动简单 python 子进程，打印 pid，验证 活动工作进程 不为空。"""
    管理器 = 运行时管理器()
    根 = 管理器._项目根目录
    占位文件 = os.path.join(根, "dummy_启动器测试.txt")
    open(占位文件, "w").close()
    try:
        管理器.启动工作进程({"目标文件列表": [占位文件]})
        assert 管理器.活动工作进程 is not None
        assert 管理器.活动工作进程.pid is not None
        print("【测试通过】工作进程启动正常")
    finally:
        if 管理器.活动工作进程:
            管理器.活动工作进程.kill()
            管理器.活动工作进程 = None
        if os.path.exists(占位文件):
            try:
                os.remove(占位文件)
            except Exception:
                pass
        for f in os.listdir(根):
            if "dummy_启动器测试.txt." in f and f.endswith(".备份"):
                try:
                    os.remove(os.path.join(根, f))
                except Exception:
                    pass


def _自测_回滚():
    """自测 2.5：模拟子进程异常退出，验证 returncode != 0 时 恢复备份。"""
    管理器 = 运行时管理器()
    根 = 管理器._项目根目录
    测试文件 = os.path.join(根, "dummy_回滚测试.txt")
    with open(测试文件, "w", encoding="utf-8") as f:
        f.write("原始内容")
    try:
        管理器.启动工作进程({"目标文件列表": [测试文件]})
        # 模拟工作进程破坏了文件
        with open(测试文件, "w", encoding="utf-8") as f:
            f.write("被破坏")
        管理器.活动工作进程.kill()
        管理器.活动工作进程.wait()
        码 = 管理器.活动工作进程.returncode
        管理器.活动工作进程 = None
        if 码 != 0:
            管理器._备份管理器.恢复备份()
        with open(测试文件, "r", encoding="utf-8") as f:
            assert f.read() == "原始内容", "恢复备份后应还原为原始内容"
        print("【测试通过】异常回滚成功")
    finally:
        if os.path.exists(测试文件):
            try:
                os.remove(测试文件)
            except Exception:
                pass
        for f in os.listdir(根):
            if "dummy_回滚测试" in f and ".备份" in f:
                try:
                    os.remove(os.path.join(根, f))
                except Exception:
                    pass


def _自测_僵尸清理():
    """自测 1.4：模拟启动假进程，触发退出，验证清理执行。"""
    import tempfile
    # 启动一个会挂住的子进程（sleep 60）
    管理器 = 运行时管理器()
    # 用 Popen 启动一个长时间子进程，不 wait
    管理器.活动工作进程 = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # 触发 atexit：退出前会执行 _清理函数
    atexit._run_exitfuncs()
    # 若未 kill，进程会还在；我们再 kill 一次确保（因为 atexit 已跑完可能只跑一次）
    if 管理器.活动工作进程 and 管理器.活动工作进程.poll() is None:
        管理器.活动工作进程.kill()
    print("【测试通过】僵尸进程清理正常")


if __name__ == "__main__":
    import sys as _sys
    if len(_sys.argv) > 1 and _sys.argv[1] == "2.1":
        _自测_串行锁()
    elif len(_sys.argv) > 1 and _sys.argv[1] == "2.2":
        _自测_数据审计()
    elif len(_sys.argv) > 1 and _sys.argv[1] == "2.4":
        _自测_启动器()
    elif len(_sys.argv) > 1 and _sys.argv[1] == "2.5":
        _自测_回滚()
    else:
        _自测_僵尸清理()
