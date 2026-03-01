# -*- coding: utf-8 -*-
"""
状态存档器.py
强一致性存档：tmp 写入后 os.replace 为 nova_save.json；状态持久化必须晚于 .bak 清理。
"""

import os
import json


class 状态存档器:
    """
    状态存档器。使用 .tmp 重命名法保证强一致性；仅在 .bak 清理之后由 finalize(True) 调用。
    """

    def __init__(self, 存档路径=None):
        self._存档路径 = 存档路径 or os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "运行日志",
            "nova_save.json",
        )
        self._目录 = os.path.dirname(self._存档路径)
        if self._目录 and not os.path.isdir(self._目录):
            os.makedirs(self._目录, exist_ok=True)

    def 保存(self, task_tree, task_id, monkey_state):
        """
        生成 .tmp 文件，写入 JSON（任务树、task_id、猴子状态），成功后 os.replace(tmp, nova_save.json)。
        """
        tmp路径 = self._存档路径 + ".tmp"
        data = {
            "task_tree": task_tree,
            "task_id": task_id,
            "monkey_state": monkey_state,
        }
        print("[TEST][存档] 写入 .tmp:", tmp路径)
        with open(tmp路径, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp路径, self._存档路径)
        print("[TEST][存档] os.replace(.tmp -> 正式文件) 完成:", self._存档路径)

    def 读取(self):
        """若存在 nova_save.json 则返回解析后的 dict，否则返回 None。"""
        if not os.path.isfile(self._存档路径):
            return None
        with open(self._存档路径, "r", encoding="utf-8") as f:
            return json.load(f)
