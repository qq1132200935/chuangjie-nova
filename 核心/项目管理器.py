"""项目树 → 文件系统：createAITask 时同步创建 项目库/project_x/"""
import os
import json

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS_DIR = os.path.join(_PROJECT_ROOT, "项目库")


def create_project_folder(project_id: str, title: str) -> str:
    """
    创建 项目库/project_id/ 并写入 plan.md, main.py, status.json
    返回 项目库/project_id/
    """
    proj_dir = os.path.join(_PROJECT_ROOT, "项目库", project_id)
    os.makedirs(proj_dir, exist_ok=True)

    plan_path = os.path.join(proj_dir, "plan.md")
    with open(plan_path, "w", encoding="utf-8") as f:
        f.write("# 项目计划\n")
        f.write(f"任务标题: {title}\n")

    main_path = os.path.join(proj_dir, "main.py")
    with open(main_path, "w", encoding="utf-8") as f:
        f.write('print("NOVA AI Project Running")\n')

    status_path = os.path.join(proj_dir, "status.json")
    with open(status_path, "w", encoding="utf-8") as f:
        json.dump({"status": "waiting"}, f, ensure_ascii=False, indent=2)

    return "项目库/" + project_id + "/"
