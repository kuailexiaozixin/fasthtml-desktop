#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_layer_contract.py —— 三层分层铁律静态契约（AST，纯标准库，只读）。

把 SKILL.md ② 的「表示层 → 业务层 → 数据层，单向自上而下」与 ⑤ 的
「禁止跨层调用」变成可执行红线：
  - 视图层（web/、views/、ui/）禁止直连 sqlite3 / db / database / models，
    禁止在视图层直接 execute SQL 字面；
  - 业务层（services/、domain/、business/、core/、logic/）与数据层禁止
    反向 import web / views / ui；
  - 组装入口 app.py 负责装配各层，豁免方向判定。

用法：
  python scripts/check_layer_contract.py             # 扫描当前目录 src/
  python scripts/check_layer_contract.py --root <项目根> [--src src]

退出码：0 = 全过；1 = 存在跨层违例；2 = 用法/环境错误。
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

VIEW_DIRS = {"web", "views", "ui"}
BUSINESS_DIRS = {"services", "domain", "business", "core", "logic"}
DATA_MODULES = {"db", "database", "models"}
FORBIDDEN_IN_VIEW = {"sqlite3", *DATA_MODULES}
FORBIDDEN_IN_LOWER = VIEW_DIRS
_SQL_PREFIX = ("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "CREATE ", "DROP ", "ALTER ")


def layer_of(rel: str) -> str:
    """按相对 src 的路径判定层次：view / business / data / assembly / none。"""
    p = Path(rel.replace("\\", "/"))
    parts = p.parts
    if not parts:
        return "none"
    if p.name == "app.py" and len(parts) == 1:
        return "assembly"
    if parts[0] in VIEW_DIRS:
        return "view"
    if p.stem in DATA_MODULES:
        return "data"
    if parts[0] in BUSINESS_DIRS:
        return "business"
    return "none"


def _import_roots(tree: ast.AST) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out.append((a.name.split(".")[0], node.lineno))
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            out.append((node.module.split(".")[0], node.lineno))
    return out


def _direct_sql(tree: ast.AST) -> list[int]:
    lines: list[int] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and node.func.attr in ("execute", "executemany"):
            for arg in node.args[:1]:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if arg.value.strip().upper().startswith(_SQL_PREFIX):
                        lines.append(node.lineno)
    return lines


def check_file(rel: str, source: str) -> list[str]:
    """返回该文件的跨层违例文本列表（纯函数，便于变异自检）。"""
    layer = layer_of(rel)
    if layer in ("none", "assembly"):
        return []
    try:
        tree = ast.parse(source, filename=rel)
    except SyntaxError as exc:
        return [f"{rel}:{exc.lineno or 0} 语法不可解析：{exc.msg}"]
    bad: list[str] = []
    forbidden = FORBIDDEN_IN_VIEW if layer == "view" else FORBIDDEN_IN_LOWER
    for root, line in _import_roots(tree):
        if root in forbidden:
            bad.append(f"{rel}:{line} {layer} 层禁止导入 {root}（单向自上而下，禁止跨层调用）")
    if layer == "view":
        for line in _direct_sql(tree):
            bad.append(f"{rel}:{line} 视图层禁止直接 execute SQL 字面（须经业务层/数据层）")
    return bad


def scan(src_dir: Path) -> list[str]:
    if not src_dir.is_dir():
        return []
    bad: list[str] = []
    for p in sorted(src_dir.rglob("*.py")):
        if ".venv" in p.parts or "__pycache__" in p.parts:
            continue
        try:
            source = p.read_text(encoding="utf-8-sig")
        except OSError:
            continue
        bad.extend(check_file(p.relative_to(src_dir).as_posix(), source))
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="三层分层铁律静态契约")
    ap.add_argument("--root", default=".", help="项目根目录")
    ap.add_argument("--src", default="src", help="源码目录（相对 --root 或绝对路径）")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    src = Path(args.src)
    src_dir = src if src.is_absolute() else (root / src)
    if not src_dir.is_dir():
        print(f"[FAIL] 源码目录不存在：{src_dir}", file=sys.stderr)
        return 2
    bad = scan(src_dir)
    if bad:
        for line in bad:
            print("[FAIL] " + line)
        print(f"[FAIL] 跨层违例 {len(bad)} 处")
        return 1
    print(f"[PASS] 三层分层契约通过：{src_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
