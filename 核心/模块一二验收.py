# -*- coding: utf-8 -*-
"""
模块一二验收.py（核心/）
按顺序执行 1.1～1.4、2.1～2.5 自测，输出完成报告与测试日志。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def main():
    print("================================")
    print("模块一 + 模块二 施工完成报告")
    print("================================")

    # 1.1 状态总线
    from 核心.状态总线 import _自测 as 自测_状态总线
    自测_状态总线()
    print("状态总线 [OK]")

    # 1.2 工作进程限制
    from 核心.工作总线适配器 import _自测 as 自测_适配器
    自测_适配器()
    print("工作进程限制 [OK]")

    # 1.3 监听器
    from 核心.状态监听器 import _自测 as 自测_监听器
    自测_监听器()
    print("监听器 [OK]")

    # 1.4 僵尸清理
    from 核心.运行时管理器 import _自测_僵尸清理
    _自测_僵尸清理()
    print("僵尸清理 [OK]")

    # 2.1 串行锁
    from 核心.运行时管理器 import _自测_串行锁
    _自测_串行锁()
    print("串行锁 [OK]")

    # 2.2 数据审计
    from 核心.运行时管理器 import _自测_数据审计
    _自测_数据审计()
    print("数据审计 [OK]")

    # 2.3 备份机制
    from 核心.备份管理器 import _自测 as 自测_备份
    自测_备份()
    print("备份机制 [OK]")

    # 2.4 启动器
    from 核心.运行时管理器 import _自测_启动器
    _自测_启动器()
    print("启动器 [OK]")

    # 2.5 回滚
    from 核心.运行时管理器 import _自测_回滚
    _自测_回滚()
    print("回滚 [OK]")

    print("================================")
    print("以上为全部测试日志，执行顺序：1.1 -> 1.2 -> 1.3 -> 1.4 -> 2.1 -> 2.2 -> 2.3 -> 2.4 -> 2.5")
    print("================================")
    print("")
    print("模块一 + 模块二 施工完成报告（最终验收）")
    print("状态总线 通过")
    print("工作进程限制 通过")
    print("监听器 通过")
    print("僵尸清理 通过")
    print("串行锁 通过")
    print("数据审计 通过")
    print("备份机制 通过")
    print("启动器 通过")
    print("回滚 通过")


if __name__ == "__main__":
    main()
