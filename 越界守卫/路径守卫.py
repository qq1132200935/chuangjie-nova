# -*- coding: utf-8 -*-
"""
路径守卫.py
越界守卫（Jailhouse）：安全读写接口与 commonpath 校验预留。
不实现真实 IO。
"""


class 路径守卫:
    """
    路径守卫。预留安全读取、安全写入接口及 commonpath 校验语义。
    不实现真实文件 IO。
    """

    def __init__(self):
        """预留 commonpath 校验相关字段。不实现真实校验。"""
        self.根路径 = None  # 仅预留，用于 commonpath 语义

    def 安全读取(self, 路径):
        """
        安全读取接口。
        仅方法签名，预留 commonpath 校验，不实现真实 IO。
        :param 路径: 预留参数。
        """
        pass

    def 安全写入(self, 路径, 内容):
        """
        安全写入接口。
        仅方法签名，预留 commonpath 校验，不实现真实 IO。
        :param 路径: 预留参数。
        :param 内容: 预留参数。
        """
        pass
