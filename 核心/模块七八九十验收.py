# -*- coding: utf-8 -*-
"""
模块七八九十验收.py（核心/）
第七～十模块总验收：依赖守卫、白名单、网络阀门、路径监狱、Patch风险引擎。失败 raise RuntimeError，成功打印五项。
"""
import sys
import os

_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _根 not in sys.path:
    sys.path.insert(0, _根)


def main():
    from 沙盒.依赖守卫 import _自测_白名单, _自测_依赖守卫
    _自测_白名单()
    _自测_依赖守卫()

    from 越界守卫.网络阀门 import _自测_网络阀门
    _自测_网络阀门()

    from 越界守卫.路径监狱 import _自测_路径监狱
    _自测_路径监狱()

    from 核心.Patch风险引擎 import _自测_Patch风险引擎
    _自测_Patch风险引擎()

    print("---------------------------")
    print("模块七八九十总验收：全部通过")
    print("---------------------------")


if __name__ == "__main__":
    main()
