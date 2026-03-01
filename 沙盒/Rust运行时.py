# -*- coding: utf-8 -*-
"""
Rust运行时.py（沙盒/）
第六模块：扩展接口预留。
"""

from .运行时基类 import 运行时基类


class Rust运行时(运行时基类):
    def mount(self):
        pass

    def execute(self):
        raise NotImplementedError

    def destroy(self):
        pass
