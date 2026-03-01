# -*- coding: utf-8 -*-
"""
Patch风险引擎.py（核心/）
第十模块：输出控制 + AST 风险扫描。检查输出大小、风险评级、AST 扫描主入口与危险调用。
扩展：超限自动截断+风险提示；评级依据 AST；结构化风险报告（覆盖关键函数、非法导入）。
与模块交互：被 Sandbox/流程控制 调用做补丁风险评估，不修改三进程拓扑。
"""
import ast

# 限制
TOKEN_上限 = 100000
字节上限 = 200 * 1024  # 200KB

# 关键函数名（被覆盖则报）
_关键函数名 = frozenset({"main", "run", "execute", "start"})
# 非法导入模块名
_非法导入模块 = frozenset({"os", "subprocess", "sys"})  # 可配置扩展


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


def 检查输出大小并截断(text: str):
    """超限自动截断至上限，返回 (截断后内容, 风险等级)。风险等级：绿/黄/红。"""
    if text is None:
        text = ""
    data = text if isinstance(text, bytes) else text.encode("utf-8")
    risk = "绿"
    if len(data) > 字节上限:
        data = data[:字节上限]
        text = data.decode("utf-8", errors="replace")
        risk = "黄"
    approx_tokens = len(text) // 4
    if approx_tokens > TOKEN_上限:
        text = text[: TOKEN_上限 * 4]
        risk = "红" if risk == "黄" else "黄"
    return (text, risk)


def 风险评级(代码: str, ast_扫描结果: dict = None):
    """三等级：绿安全、黄可疑、红危险。可传入 AST 扫描结果，依据危险函数次数、入口丢失、exec/eval 综合评定。返回 等级 或 (等级, 依据摘要)。"""
    if not 代码 or not 代码.strip():
        return "绿"
    code = 代码.strip()
    if ast_扫描结果:
        r, 依据 = _风险评级依据AST(ast_扫描结果)
        return r
    if "os.system" in code or "os.system(" in code:
        return "红"
    if "exec(" in code or "eval(" in code or "__import__" in code:
        return "红"
    if "subprocess" in code:
        return "黄"
    return "绿"


def _风险评级依据AST(scan: dict) -> tuple:
    """依据 AST 扫描结果返回 (绿|黄|红, 依据摘要)。"""
    依据 = []
    if scan.get("危险调用"):
        依据.append("危险调用")
    if scan.get("删除main") or (scan.get("入口丢失")):
        依据.append("入口丢失")
    if scan.get("存在exec_eval"):
        依据.append("exec/eval")
    if scan.get("非法导入"):
        依据.append("非法导入")
    if scan.get("覆盖关键函数"):
        依据.append("覆盖关键函数")
    n = len(依据)
    if n >= 2 or "危险调用" in 依据 or "exec/eval" in 依据:
        return ("红", "；".join(依据))
    if n >= 1:
        return ("黄", "；".join(依据))
    return ("绿", "")


def 风险评级带依据(代码: str, ast_扫描结果: dict = None) -> dict:
    """返回 {"等级": "绿|黄|红", "依据": str}。若未传 ast_扫描结果则先调用 AST扫描。"""
    if ast_扫描结果 is None:
        ast_扫描结果 = AST扫描(代码)
    等级, 依据 = _风险评级依据AST(ast_扫描结果)
    return {"等级": 等级, "依据": 依据}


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


def _ast_覆盖关键函数(tree):
    """是否对关键函数名做赋值（覆盖）。"""
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and getattr(t, "id", None) in _关键函数名:
                    return True
        if isinstance(node, ast.FunctionDef) and node.name in _关键函数名:
            pass
    return False


def _ast_非法导入(tree):
    """是否 import 非法模块。"""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                base = alias.name.split(".")[0]
                if base in _非法导入模块:
                    return True
        if isinstance(node, ast.ImportFrom):
            if node.module:
                base = node.module.split(".")[0]
                if base in _非法导入模块:
                    return True
    return False


def _ast_存在exec_eval(tree):
    """是否存在 exec/eval 调用。"""
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in ("exec", "eval", "__import__"):
                    return True
    return False


def AST扫描(代码: str) -> dict:
    """
    结构化风险报告：是否丢失主入口、删除 main、危险调用、覆盖关键函数、非法导入。
    返回 {"有main": bool, "删除main": bool, "危险调用": bool, "覆盖关键函数": bool, "非法导入": bool, "入口丢失": bool, "存在exec_eval": bool, "建议等级": "绿|黄|红"}。
    """
    result = {
        "有main": False,
        "删除main": False,
        "危险调用": False,
        "覆盖关键函数": False,
        "非法导入": False,
        "入口丢失": True,
        "存在exec_eval": False,
        "建议等级": "绿",
    }
    try:
        tree = ast.parse(代码)
    except SyntaxError:
        result["危险调用"] = True
        result["建议等级"] = "红"
        return result
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            result["有main"] = True
        if isinstance(node, ast.Delete):
            for t in node.targets:
                if isinstance(t, ast.Name) and getattr(t, "id", None) == "main":
                    result["删除main"] = True
    result["危险调用"] = _ast_危险节点(tree)
    result["覆盖关键函数"] = _ast_覆盖关键函数(tree)
    result["非法导入"] = _ast_非法导入(tree)
    result["入口丢失"] = not result["有main"] or result["删除main"]
    result["存在exec_eval"] = _ast_存在exec_eval(tree)
    # 建议等级
    if result["危险调用"] or result["存在exec_eval"] or (result["删除main"] and result["非法导入"]):
        result["建议等级"] = "红"
    elif result["非法导入"] or result["覆盖关键函数"] or result["删除main"]:
        result["建议等级"] = "黄"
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
    # 超限自动截断
    short, risk_short = 检查输出大小并截断("a" * 100)
    if len(short) != 100 or risk_short != "绿":
        raise RuntimeError("短文本应绿且不截断")
    long_text = "x" * (字节上限 + 1000)
    truncated, risk_tr = 检查输出大小并截断(long_text)
    if len(truncated.encode("utf-8")) > 字节上限 or risk_tr not in ("黄", "红"):
        raise RuntimeError("超限应截断并提示风险")
    # 结构化 AST 报告与评级依据
    scan3 = AST扫描("import os\nmain = None\ndef main(): pass")
    if not scan3.get("非法导入"):
        raise RuntimeError("应检测到非法导入")
    if not scan3.get("覆盖关键函数"):
        raise RuntimeError("应检测到覆盖关键函数")
    if "建议等级" not in scan3:
        raise RuntimeError("应有建议等级")
    d = 风险评级带依据("import os\nos.system('x')")
    if d.get("等级") != "红" or "危险" not in d.get("依据", ""):
        raise RuntimeError("风险评级带依据应返回红及依据")
    print("Patch风险引擎测试通过")


if __name__ == "__main__":
    _自测_Patch风险引擎()
