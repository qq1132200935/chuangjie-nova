# -*- coding: utf-8 -*-
"""
运行时基类.py（沙盒/）
第六模块：Runtime 多态基类，mount/execute/destroy。
"""


class 运行时基类:
    def mount(self):
        raise NotImplementedError

    def execute(self):
        raise NotImplementedError

    def destroy(self):
        raise NotImplementedError
