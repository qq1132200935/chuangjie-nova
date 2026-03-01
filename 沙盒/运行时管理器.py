# -*- coding: utf-8 -*-
"""
运行时管理器.py
串行 RuntimeManager：同时仅允许一个 active_worker；finalize(True) 仅在 worker 完成标记+exitcode==0 时执行存档。
资源猎犬通电：启动 worker 后自动启动单点资源监控线程，worker 结束或 finalize 时自动停止。
"""
import os
import shutil
import time
import uuid
import threading
from abc import ABC, abstractmethod
from multiprocessing import Process


def _猎犬循环(获取worker, 监控器, 回滚回调, 停止事件):
    """单点资源猎犬线程：轮询 active_worker，超限 kill 后调用回滚回调，不重复启动，停止事件置位后退出。"""
    while not 停止事件.is_set():
        w = 获取worker()
        if w is None:
            停止事件.wait(1)
            continue
        try:
            r = 监控器.轮询(w)
            if r == "killed":
                回滚回调()
        except Exception:
            pass
        停止事件.wait(1)


def _worker入口(队列, 任务id):
    """Worker 进程入口。Worker 只能发消息；异常时发「错误」再 raise。"""
    def 发送(类型, 载荷):
        队列.put((类型, 载荷))

    try:
        发送("进度", "Worker 启动")
        发送("正在创建文件", {"任务id": 任务id})
        # 可控测试任务：环境变量 创界Nova_测试=1 时缩短等待，模拟快速完成
        import os
        等待秒 = 0.1 if os.environ.get("创界Nova_测试") == "1" else 2
        time.sleep(等待秒)
        发送("进度", "Worker 结束")
        发送("完成", True)
        print("[TEST][Worker] 已发送 完成 -> Queue")
    except Exception as e:
        发送("错误", str(e))
        raise


class 运行时基类(ABC):
    @abstractmethod
    def 启动(self):
        pass

    @abstractmethod
    def 停止(self):
        pass

    @abstractmethod
    def 安装依赖(self):
        pass

    @abstractmethod
    def 执行(self):
        pass


class Python运行时(运行时基类):
    def 启动(self):
        pass

    def 停止(self):
        pass

    def 安装依赖(self):
        pass

    def 执行(self):
        pass


class Node运行时(运行时基类):
    def 启动(self):
        pass

    def 停止(self):
        pass

    def 安装依赖(self):
        pass

    def 执行(self):
        pass


class 运行时管理器:
    """
    串行运行时管理器。finalize(True) 仅当 worker 发出完成、exitcode==0、_worker完成标记==True 时删 .bak 并存档。
    """

    _实例 = None

    def __init__(self, 状态总线实例, 状态存档器实例=None):
        if 运行时管理器._实例 is not None and 运行时管理器._实例 is not self:
            raise RuntimeError("运行时管理器请使用 获取实例(状态总线)")
        运行时管理器._实例 = self
        self._状态总线 = 状态总线实例
        self._状态存档器 = 状态存档器实例
        self.active_worker = None
        # 修正一：Worker 完成确认机制，仅主线程收到 "完成" 后置 True
        self._worker完成标记 = False
        # 修正八：防止双重 finalize
        self._已收口 = False
        # 资源猎犬通电：单点监控线程，不重复启动，finalize 时停止
        self._猎犬监控器 = None
        self._猎犬停止 = None
        self._猎犬线程 = None
        self._回滚请求 = False
        # 第六模块 Runtime 多态：不再直接 subprocess，委托给 runtime
        from 沙盒.Python运行时 import Python运行时
        self.runtime = Python运行时(self._状态总线)

    @classmethod
    def 获取实例(cls, 状态总线实例=None, 状态存档器实例=None):
        if cls._实例 is None:
            if 状态总线实例 is None:
                raise ValueError("首次获取实例必须传入 状态总线实例")
            cls._实例 = cls(状态总线实例, 状态存档器实例)
        return cls._实例

    def 获取active_worker(self):
        return self.active_worker

    def 标记完成(self):
        """修正一：主线程在 ui拉取循环 中检测到 state=="done" 时调用。"""
        self._worker完成标记 = True

    def 启动(self, 目标文件列表, 任务id=None):
        if self.active_worker is not None and self.active_worker.is_alive():
            raise RuntimeError("已存在活跃 Worker，系统同时只允许一个 active_worker")

        for 路径 in 目标文件列表:
            if not os.path.isfile(路径):
                raise FileNotFoundError("目标文件必须存在: %s" % 路径)

        # 修正八：启动时重置收口标记，以便本次任务可 finalize
        self._已收口 = False
        # 修正一：启动 Worker 前重置完成标记
        self._worker完成标记 = False

        任务id = 任务id or str(uuid.uuid4())[:8]
        self._本次目标文件列表 = list(目标文件列表)
        self._本次任务id = 任务id

        队列 = self._状态总线.获取队列()
        self.runtime.mount(目标文件列表, 任务id)
        self.runtime.execute(_worker入口, (队列, 任务id))
        self.active_worker = self.runtime.进程
        self._回滚请求 = False
        # 资源猎犬通电：启动成功后创建单点资源猎犬并启动
        from 进程安全.资源监控器 import 资源监控器
        self._猎犬监控器 = 资源监控器()
        self._猎犬停止 = threading.Event()
        队列_obj = self._状态总线.获取队列()

        def _回滚回调():
            self._回滚请求 = True
            队列_obj.put(("异常等级", "L5"))

        self._猎犬线程 = threading.Thread(
            target=_猎犬循环,
            args=(self.获取active_worker, self._猎犬监控器, _回滚回调, self._猎犬停止),
            daemon=True,
        )
        self._猎犬线程.start()
        return 任务id

    def finalize(self, success, task_tree=None, monkey_state=None):
        """
        成功必须满足：worker 已退出、exitcode==0、_worker完成标记==True；否则一律回滚、不写存档。
        """
        # 修正八：防止双重 finalize；❽ 加日志确认只触发一次
        if getattr(self, "_已收口", False):
            print("DEBUG finalize: 已收口=True，跳过本次调用（finalize 只执行一次）")
            return
        self._已收口 = True
        # 资源猎犬通电：任务结束或异常退出时停止猎犬
        if getattr(self, "_猎犬停止", None) is not None:
            self._猎犬停止.set()
        if getattr(self, "_猎犬线程", None) is not None and self._猎犬线程.is_alive():
            self._猎犬线程.join(timeout=2)
        self._猎犬线程 = None
        self._猎犬监控器 = None
        self._猎犬停止 = None
        if getattr(self, "runtime", None) is not None:
            self.runtime.destroy()

        worker = self.active_worker
        if worker is None:
            return

        # ❸ 不要 kill 正常 worker，否则 exitcode 会变非 0；仅 join 等待，超时后再 kill 并视为失败
        if worker.is_alive():
            worker.join(timeout=5)
        if worker.is_alive():
            success = False
            worker.kill()
            worker.join()

        # ❺ 调试输出
        print("DEBUG finalize: exitcode =", getattr(worker, "exitcode", None))
        print("DEBUG finalize: _worker完成标记 =", getattr(self, "_worker完成标记", False))
        print("DEBUG finalize: success(入参) =", success)

        # 修正六：Worker 必须 exitcode==0 才算成功
        if getattr(worker, "exitcode", None) is not None and worker.exitcode != 0:
            success = False

        # 修正三：成功必须满足 worker 已退出、exitcode==0、_worker完成标记==True
        if success:
            if getattr(worker, "exitcode", None) != 0 or not getattr(self, "_worker完成标记", False):
                success = False

        self.active_worker = None

        if not hasattr(self, "_本次目标文件列表") or not hasattr(self, "_本次任务id"):
            return
        目标文件列表 = getattr(self, "_本次目标文件列表", [])
        任务id = getattr(self, "_本次任务id", "")

        if not success:
            for 路径 in 目标文件列表:
                bak路径 = 路径 + "." + 任务id + ".bak"
                if not os.path.isfile(bak路径):
                    continue
                shutil.copy2(bak路径, 路径)
                # 异常退出不删除 .bak，保留供排查
        else:
            for 路径 in 目标文件列表:
                bak路径 = 路径 + "." + 任务id + ".bak"
                if os.path.isfile(bak路径):
                    try:
                        os.remove(bak路径)
                    except OSError:
                        pass
            if self._状态存档器 is not None:
                print("[TEST][Runtime] 调用 状态存档器.保存 执行存档")
                self._状态存档器.保存(task_tree or {}, 任务id, monkey_state)

        try:
            del self._本次目标文件列表
            del self._本次任务id
        except AttributeError:
            pass
        return
