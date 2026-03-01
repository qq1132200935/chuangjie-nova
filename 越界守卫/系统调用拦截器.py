# -*- coding: utf-8 -*-
"""
系统调用拦截器.py
越界守卫（Jailhouse）：危险指令检测与 os.system 语义拦截接口。
不实现真实 hook。
"""


class 系统调用拦截器:
    """
    系统调用拦截器。预留危险指令检测与 os.system 语义拦截接口。
    不实现真实 hook 或系统调用拦截。
    """

    def 危险指令检测(self, 指令):
        """
        危险指令检测接口。
        仅方法签名，不实现真实检测逻辑。
        :param 指令: 预留参数，待检测指令语义。
        """
        pass

    def 拦截os_system语义(self):
        """
        拦截 os.system 语义接口。
        仅方法签名，不实现真实 hook。
        """
        pass
