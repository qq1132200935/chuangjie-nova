# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt
import sys
import random
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QPushButton,
)
from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont


class 创界Nova窗口(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("创界Nova - AI桌面助手")
        self.resize(600, 500)

        self.layout = QVBoxLayout()

        # 猴子显示区
        self.猴子表情 = QLabel("🐒")
        self.猴子表情.setFont(QFont("Arial", 80))
        self.猴子表情.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.猴子表情)

        # 情绪状态文字
        self.状态文字 = QLabel("当前状态：待机")
        self.状态文字.setFont(QFont("Arial", 16))
        self.layout.addWidget(self.状态文字)

        # 手动触发按钮
        self.按钮 = QPushButton("让猴子动起来")
        self.按钮.clicked.connect(self.切换情绪)
        self.layout.addWidget(self.按钮)

        self.setLayout(self.layout)

        # 自动情绪变换定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.随机情绪)
        self.timer.start(3000)  # 每3秒变一次

    def 切换情绪(self):
        self.随机情绪()

    def 随机情绪(self):
        情绪列表 = [
            ("🐒", "待机"),
            ("🙉", "思考中"),
            ("🙈", "害羞"),
            ("😎", "自信"),
            ("🔥", "高能运行"),
            ("💤", "休眠"),
        ]
        表情, 状态 = random.choice(情绪列表)
        self.猴子表情.setText(表情)
        self.状态文字.setText(f"当前状态：{状态}")


def main():
    app = QApplication(sys.argv)
    window = 创界Nova窗口()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()