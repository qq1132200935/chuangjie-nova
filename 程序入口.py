import sys
import os
import threading
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtCore import QUrl, Qt, QCoreApplication, QTimer, pyqtSignal


class NovaDesktop(QMainWindow):
    log_requested = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.log_requested.connect(self.append_log)

        self.setWindowTitle("创界 NOVA 核心控制台")
        self.setMinimumSize(800, 600)
        self.resize(1280, 800)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.CustomizeWindowHint
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        self.browser = QWebEngineView()
        layout.addWidget(self.browser)

        self.setCentralWidget(container)

        curr_dir = os.path.dirname(os.path.abspath(__file__))
        html_path = os.path.join(curr_dir, "控制台页面.html")
        self.browser.setUrl(QUrl.fromLocalFile(html_path))
        self.browser.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.browser.loadFinished.connect(self._on_loaded)

    def _on_loaded(self, ok):
        if ok:
            from 核心.模拟AI行为 import run_ai
            run_ai(self.browser)

    def append_log(self, text):
        try:
            import json
            payload = json.dumps(str(text))
            js = f"window.appendLog && window.appendLog({payload});"
            self.browser.page().runJavaScript(js)
        except Exception as e:
            print("append_log error:", e)

    def start_fake_ai_flow(self):
        import time

        def worker():
            steps = [
                "正在分析需求...",
                "正在生成函数...",
                "正在构建模块...",
                "正在生成 Patch...",
                "DIFF_READY",
            ]

            for step in steps:
                self.log_requested.emit(step)
                time.sleep(0.8)

        t = threading.Thread(target=worker, daemon=True)
        t.start()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NovaDesktop()
    window.show()
    sys.exit(app.exec())
