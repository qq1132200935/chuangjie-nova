# -*- coding: utf-8 -*-
"""
启动入口.py
仅负责拉起 Watchdog 进程，然后等待其结束。不启动 UI/Sandbox，不碰 StateBus。
"""
import sys
import os
import multiprocessing

_根目录 = os.path.dirname(os.path.abspath(__file__))
if _根目录 not in sys.path:
    sys.path.insert(0, _根目录)


def main():
    # 自动触发一次完整执行流程：可控测试任务（Worker 短等待）、完整测试日志
    os.environ["创界Nova_测试"] = "1"
    print("[TEST] ========== 创界Nova 全链路测试开始 ==========")
    print("[TEST] 环境 创界Nova_测试=1 已设置（Worker 快速完成）")
    from 守护进程入口 import watchdog_main
    p = multiprocessing.Process(target=watchdog_main, args=(_根目录,))
    p.start()
    p.join()
    print("[TEST] ========== Watchdog 已退出，全链路测试结束 ==========")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
