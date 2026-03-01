# -*- coding: utf-8 -*-
"""
Python运行时.py（沙盒/）
第六模块：Runtime 多态，mount 准备工作目录、execute 启动子进程、destroy 清理。
"""
import shutil
from multiprocessing import Process

from .运行时基类 import 运行时基类


class Python运行时(运行时基类):
    def __init__(self, 状态总线):
        self._状态总线 = 状态总线
        self._目标文件列表 = None
        self._任务id = None
        self.进程 = None

    def mount(self, 目标文件列表, 任务id):
        """准备工作目录：创建 .bak 备份。"""
        self._目标文件列表 = list(目标文件列表)
        self._任务id = 任务id
        for 路径 in 目标文件列表:
            bak路径 = 路径 + "." + 任务id + ".bak"
            shutil.copy2(路径, bak路径)

    def execute(self, 进程入口, 进程参数):
        """启动子进程。由运行时管理器传入 进程入口 与 进程参数 避免循环依赖。"""
        队列 = self._状态总线.获取队列()
        proc = Process(target=进程入口, args=进程参数)
        proc.start()
        self.进程 = proc

    def destroy(self):
        """清理。"""
        self.进程 = None
        self._目标文件列表 = None
        self._任务id = None
