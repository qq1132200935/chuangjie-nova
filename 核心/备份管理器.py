# -*- coding: utf-8 -*-
"""
备份管理器.py（核心/）
创建备份：原文件名 + "." + 任务编号 + ".备份"，shutil.copy2，记录映射。恢复备份根据映射还原。
"""
import os
import shutil


class 备份管理器:
    def __init__(self):
        self._映射 = []  # [(原路径, 备份路径), ...]

    def 创建备份(self, 文件列表, 任务编号):
        """为每个文件创建备份，文件名：原文件名.任务编号.备份"""
        self._映射 = []
        for 路径 in 文件列表:
            备份路径 = 路径 + "." + 任务编号 + ".备份"
            shutil.copy2(路径, 备份路径)
            self._映射.append((路径, 备份路径))

    def 恢复备份(self):
        """按映射将备份复制回原路径，并删除备份文件。"""
        for 原路径, 备份路径 in self._映射:
            if os.path.isfile(备份路径):
                shutil.copy2(备份路径, 原路径)
                try:
                    os.remove(备份路径)
                except OSError:
                    pass
        self._映射 = []


def _自测():
    """自测：创建测试文件，生成备份，删除原文件，恢复备份，验证恢复成功。"""
    import tempfile
    fd, 测试文件 = tempfile.mkstemp(suffix=".txt", prefix="创界Nova_备份测试_")
    os.close(fd)
    with open(测试文件, "w", encoding="utf-8") as f:
        f.write("备份测试内容")
    管理器 = 备份管理器()
    管理器.创建备份([测试文件], "任务001")
    assert os.path.isfile(测试文件 + ".任务001.备份")
    os.remove(测试文件)
    assert not os.path.isfile(测试文件)
    管理器.恢复备份()
    assert os.path.isfile(测试文件)
    with open(测试文件, "r", encoding="utf-8") as f:
        assert f.read() == "备份测试内容"
    os.remove(测试文件)
    print("【测试通过】备份恢复正常")


if __name__ == "__main__":
    _自测()
