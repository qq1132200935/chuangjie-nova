# -*- coding: utf-8 -*-
"""
Patch风险引擎.py（核心/）
第十模块：输出控制 + AST 风险扫描。检查输出大小、风险评级、AST 扫描主入口与危险调用。
"""
import ast

# 限制
TOKEN_上限 = 100000
字节上限 = 200 * 1024  # 200KB


def 检查输出大小(text: str):
    """超限 raise。token 上限、字节上限（如 200KB）。"""
    if text is None:
        text = ""
    data = text if isinstance(text, bytes) else text.encode("utf-8")
    if len(data) > 字节上限:
        raise RuntimeError("输出字节超限")
    # 简单 token 估算：约 4 字符 1 token
    approx_tokens = len(text) // 4
    if approx_tokens > TOKEN_上限:
        raise RuntimeError("输出 token 超限")


def 风险评级(代码: str) -> str:
    """含 os.system → 红；含 subprocess → 黄；普通逻辑 → 绿。"""
    if not 代码 or not 代码.strip():
        return "绿"
    code = 代码.strip()
    if "os.system" in code or "os.system(" in code:
        return "红"
    if "subprocess" in code:
        return "黄"
    return "绿"


# 危险调用目标：(模块或 None, 属性或内置名)
_危险目标 = {
    ("os", "system"),
    ("subprocess", "run"),
    ("subprocess", "Popen"),
    (None, "eval"),
    (None, "exec"),
    (None, "__import__"),
}


def _解析调用目标(node):
    """将 AST 节点解析为 (模块, 属性) 或 (None, 内置名)。无法解析或非危险返回 None。"""
    if isinstance(node, ast.Name):
        if node.id in ("eval", "exec", "__import__"):
            return (None, node.id)
        if node.id == "os":
            return ("os", None)
        if node.id == "subprocess":
            return ("subprocess", None)
        return None
    if isinstance(node, ast.Attribute):
        base = _解析调用目标(node.value) if hasattr(node, "value") else None
        if base is None:
            # __import__('os').system
            if isinstance(getattr(node, "value", None), ast.Call):
                c = node.value
                if isinstance(c.func, ast.Name) and c.func.id == "__import__":
                    mod = None
                    if c.args and isinstance(c.args[0], (ast.Constant, ast.Str)):
                        mod = getattr(c.args[0], "value", getattr(c.args[0], "s", None))
                    if mod == "os" and node.attr == "system":
                        return ("os", "system")
                    if mod == "subprocess" and node.attr in ("run", "Popen"):
                        return ("subprocess", node.attr)
            # globals()['os'].system
            if isinstance(getattr(node, "value", None), ast.Subscript):
                sub = node.value
                if isinstance(getattr(sub, "value", None), ast.Call):
                    cc = sub.value
                    if isinstance(cc.func, ast.Name) and cc.func.id == "globals":
                        key = None
                        if isinstance(getattr(sub, "slice", None), ast.Constant):
                            key = sub.slice.value
                        if getattr(sub, "slice", None) and hasattr(sub.slice, "value"):
                            key = getattr(sub.slice, "value", None)
                        if key == "os" and node.attr == "system":
                            return ("os", "system")
            return None
        mod, attr = (base if isinstance(base, tuple) else (base, None))
        if mod == "os" and node.attr == "system":
            return ("os", "system")
        if mod == "subprocess" and node.attr in ("run", "Popen"):
            return ("subprocess", node.attr)
        return None
    if isinstance(node, ast.Call):
        # getattr(os,'system') 或 getattr(subprocess,'run')
        if isinstance(node.func, ast.Name) and node.func.id == "getattr":
            if len(node.args) >= 2:
                obj = node.args[0]
                name_arg = node.args[1]
                attr_name = None
                if isinstance(name_arg, ast.Constant):
                    attr_name = name_arg.value
                if hasattr(ast, "Str") and isinstance(name_arg, ast.Str):
                    attr_name = name_arg.s
                base = _解析调用目标(obj)
                if base and attr_name == "system":
                    b = base[0] if isinstance(base, tuple) else base
                    if b == "os":
                        return ("os", "system")
                if base and attr_name in ("run", "Popen"):
                    b = base[0] if isinstance(base, tuple) else base
                    if b == "subprocess":
                        return ("subprocess", attr_name)
        return None
    return None


def _ast_危险节点(node):
    """递归检查：直接/间接危险调用（含 getattr、__import__、globals 链）。"""
    if isinstance(node, ast.Call):
        target = _解析调用目标(node.func)
        if target and target in _危险目标:
            return True
        # 直接 os.system / subprocess.run
        if isinstance(node.func, ast.Attribute):
            name = getattr(node.func.value, "id", None) or getattr(node.func.value, "attr", None)
            attr = node.func.attr
            if name == "os" and attr == "system":
                return True
            if name == "subprocess" and attr in ("run", "Popen"):
                return True
        if isinstance(node.func, ast.Name):
            if node.func.id in ("eval", "exec", "__import__"):
                return True
    if isinstance(node, ast.Delete):
        for t in node.targets:
            if isinstance(t, ast.Name) and getattr(t, "id", None) == "main":
                return True
    for child in ast.iter_child_nodes(node):
        if _ast_危险节点(child):
            return True
    return False


def AST扫描(代码: str) -> dict:
    """
    检查：是否存在 main、是否删除主入口、是否存在危险调用。
    返回 {"有main": bool, "删除main": bool, "危险调用": bool}。
    """
    result = {"有main": False, "删除main": False, "危险调用": False}
    try:
        tree = ast.parse(代码)
    except SyntaxError:
        result["危险调用"] = True
        return result
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            result["有main"] = True
        if isinstance(node, ast.Delete):
            for t in node.targets:
                if isinstance(t, ast.Name) and getattr(t, "id", None) == "main":
                    result["删除main"] = True
    result["危险调用"] = _ast_危险节点(tree)
    return result


# ========================= 第十模块自测 =========================
def _自测_Patch风险引擎():
    # 正常代码
    r = 风险评级("def f(): return 1")
    if r != "绿":
        raise RuntimeError("正常代码应为绿")
    # 删除 main 代码
    scan = AST扫描("main = None\ndel main")
    if not scan.get("删除main"):
        raise RuntimeError("应检测到删除 main")
    # 含 os.system 代码
    r2 = 风险评级("import os\nos.system('ls')")
    if r2 != "红":
        raise RuntimeError("os.system 应为红")
    scan2 = AST扫描("import os\nos.system('x')")
    if not scan2.get("危险调用"):
        raise RuntimeError("应检测到危险调用")
    # 输出大小
    检查输出大小("a" * 100)
    try:
        检查输出大小("a" * (字节上限 + 1))
        raise RuntimeError("应超限")
    except RuntimeError as e:
        if "超限" not in str(e):
            raise
    print("Patch风险引擎测试通过")


if __name__ == "__main__":
    _自测_Patch风险引擎()
