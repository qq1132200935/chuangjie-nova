# AI Planner: user requirement -> task tree
"""输入：用户需求  输出：任务树"""


def plan_from_requirement(requirement):
    """根据用户需求生成任务图。返回 {"title": str, "children": [{"title": str}, ...]}"""
    requirement = (requirement or "").strip()
    if not requirement:
        return {"title": "未命名项目", "children": []}
    if "股票" in requirement or "分析" in requirement:
        return {
            "title": requirement if requirement else "股票分析软件",
            "children": [
                {"title": "数据获取"},
                {"title": "数据分析"},
                {"title": "UI展示"},
            ],
        }
    return {"title": requirement, "children": []}
