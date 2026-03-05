"""Code Generator：读取 plan.md → 生成 main.py"""
import os

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def generate_from_plan(project_id: str) -> str:
    """
    读取 项目库/project_id/plan.md，生成 项目库/project_id/main.py
    返回 main.py 的绝对路径
    """
    proj_dir = os.path.join(_PROJECT_ROOT, "项目库", project_id)
    plan_path = os.path.join(proj_dir, "plan.md")
    main_path = os.path.join(proj_dir, "main.py")
    if not os.path.isfile(plan_path):
        return main_path
    with open(plan_path, "r", encoding="utf-8") as f:
        plan_content = f.read()
    # 简单生成：根据 plan 写入占位 main.py
    with open(main_path, "w", encoding="utf-8") as f:
        f.write('""" Generated from plan.md """\n')
        f.write('print("NOVA AI Project Running")\n')
        f.write("# Plan:\n# " + plan_content.replace("\n", "\n# "))
    return main_path
