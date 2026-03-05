from PyQt6.QtCore import QTimer


def run_ai(view):
    """
    AI 任务模拟器：启动 2 秒后依次创建 4 个任务，
    每个任务 waiting -> running -> done，左侧 SVG 灰 -> 蓝 -> 绿。
    """
    from 核心.项目管理器 import create_project_folder

    def start_sequence():
        def do_task(title, next_fn):
            js_title = title.replace("\\", "\\\\").replace('"', '\\"')

            def on_created(project_id):
                pid = str(project_id).strip() if project_id else ""
                if not pid or not pid.startswith("project_"):
                    if next_fn:
                        QTimer.singleShot(1000, next_fn)
                    return
                create_project_folder(pid, title)

                def set_running():
                    view.page().runJavaScript(
                        'TaskState.updateStatus("%s","running")' % pid
                    )

                def set_done():
                    view.page().runJavaScript(
                        'TaskState.updateStatus("%s","done")' % pid
                    )
                    if next_fn:
                        QTimer.singleShot(1500, next_fn)

                QTimer.singleShot(1000, set_running)
                QTimer.singleShot(3000, set_done)

            view.page().runJavaScript(
                'window.createAITask("%s")' % js_title,
                on_created
            )

        def step2():
            do_task("加载模块", step3)

        def step3():
            do_task("生成代码", step4)

        def step4():
            do_task("执行项目", None)

        do_task("初始化系统", step2)

    def wait_ready(attempt):
        if attempt >= 20:
            QTimer.singleShot(2000, start_sequence)
            return
        view.page().runJavaScript(
            """(function(){
                if(window.NOVA_READY && typeof window.createAITask === "function")
                    return "READY";
                return "WAIT";
            })();""",
            lambda r: (QTimer.singleShot(2000, start_sequence) if r == "READY" else QTimer.singleShot(500, lambda: wait_ready(attempt + 1)))
        )

    wait_ready(0)
