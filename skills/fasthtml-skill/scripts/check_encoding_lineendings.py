#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_encoding_lineendings.py — 交付物编码/行尾契约门禁（fasthtml-skill）

背景：本技能的一键启动器铁律约定了各文件类型的编码与行尾（.bat=GBK+CRLF、
.ps1=UTF-8 with BOM+CRLF、.py/.md/.toml=UTF-8 无 BOM）。这些此前只在“生成时”
被保证（gen_launchers / bootstrap），缺少“校验门禁”——文件被改动后编码被破坏
（GBK 控制台 emoji 乱码、BOM 触发 SyntaxWarning、bat 被写成 UTF-8 致双击失败）
无人拦截。本脚本把该铁律落成可执行门禁：对存在的文件按其类型校验，缺哪类不报哪类。

规则（保守、不误伤跨平台项目与上游快照）——只校验「一键启动」交付物三类，与 SKILL.md ⑤ 编码铁律对齐：
  .bat  不带 UTF-8 BOM；若含 Windows 行尾则不得出现孤立 LF/CR —— cmd.exe 硬要求 CRLF。
        （GBK 内容正确性依赖生成器 gen_launchers 用 GBK 写出，门禁不强判 GBK 可解码以免误报。）
  .ps1  含非 ASCII 时必须 UTF-8 with BOM（EF BB BF 开头）—— PowerShell 5.x 对无 BOM 的 UTF-8
        按 ANSI/GBK 读会乱码；纯 ASCII 的 .ps1 无 BOM 也不误伤。
  .py   必须 UTF-8 无 BOM —— BOM 触发 PEP 3120 的 SyntaxWarning。
  （.json/.md/.toml 等数据与文档文件不在此门禁范围，避免误伤上游快照与同步机制文件。）

退出码：0=全部合规；1=有违规；2=参数/环境错误。仅用 Python 标准库。

用法：
  python check_encoding_lineendings.py --root /path/to/project
  python check_encoding_lineendings.py          # 默认当前目录
"""
import argparse
import os
import sys

BOM = b"\xef\xbb\xbf"

# 交付物扫描默认排除目录（运行时/依赖/缓存 + 上游快照树）。
# examples/ 是 predictivelabsai 上游快照（随 sync_upstream 同步、非自研交付物），
# 本门禁只管「自研一键启动交付物」，不替上游快照背编码/行尾责任。
EXCLUDE_DIRS = {".venv", "venv", "node_modules", "__pycache__", ".git",
                ".pytest_cache", "dist", "build", "data", "output",
                "examples"}

# 扩展名 → 校验策略。缺某类文件即跳过该类，不误报。
#  值：('gbk'|'bom'|'nobom', want_crlf)
RULES = {
    ".bat":  ("gbk", True),
    ".ps1":  ("bom", True),
    ".py":   ("nobom", False),
}


def iter_files(root, excludes=frozenset()):
    skip = EXCLUDE_DIRS | excludes
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for fn in filenames:
            yield os.path.join(dirpath, fn)


def check_one(path):
    """返回该文件的违规描述列表（空=合规）。"""
    ext = os.path.splitext(path)[1].lower()
    rule = RULES.get(ext)
    if rule is None:
        return []
    kind, want_crlf = rule
    with open(path, "rb") as f:
        data = f.read()

    problems = []
    if kind == "gbk":
        # bat：UTF-8 BOM 的 bat 明确是错的（cmd 双击会读入 BOM 残字符）。
        # 是否 GBK 可解码不强判：多数 UTF-8 写的 bat 也能被 GBK 静默解码（变乱码但不崩），
        # 强判会误报；GBK 内容正确性依赖生成器（gen_launchers 用 GBK 写出），门禁只守 BOM/行尾。
        if data.startswith(BOM):
            problems.append(f"{path}: .bat 不应带 UTF-8 BOM（cmd 双击将读入 BOM 残字符）")
    elif kind == "bom":
        if not data.startswith(BOM):
            # 仅当含非 ASCII 才硬报：纯 ASCII 的 .ps1 无 BOM 也能被 PowerShell 正确读，不误伤跨平台脚本。
            if any(b > 0x7f for b in data):
                problems.append(
                    f"{path}: .ps1 含非 ASCII 但缺 UTF-8 BOM（PowerShell 5.x 按 ANSI/GBK 读将乱码）")
    elif kind == "nobom":
        if data.startswith(BOM):
            problems.append(f"{path}: 不应带 BOM（UTF-8 无 BOM，避免 PEP 3120 SyntaxWarning）")

    # 行尾一致性：仅对“应 CRLF”的类型（.bat/.ps1）报孤立 LF/CR 与混合
    if want_crlf:
        crlf = data.count(b"\r\n")
        lone_lf = data.count(b"\n") - crlf
        lone_cr = data.count(b"\r") - crlf
        if lone_lf or lone_cr:
            problems.append(
                f"{path}: 行尾非纯 CRLF（孤立 LF={lone_lf} 孤立 CR={lone_cr}），"
                f"Windows 启动器/脚本应统一 CRLF")
    return problems


def main():
    ap = argparse.ArgumentParser(description="交付物编码/行尾契约门禁")
    ap.add_argument("--root", default=os.getcwd(), help="项目根（默认当前目录）")
    ap.add_argument("--exclude", action="append", default=[],
                    metavar="DIR", help="追加排除目录名（可多次；默认已排除上游快照 examples/ 等）")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"[ERR] --root 不是目录：{root}", file=sys.stderr)
        return 2

    all_problems = []
    checked = 0
    for path in iter_files(root, frozenset(args.exclude)):
        probs = check_one(path)
        if probs:
            all_problems.extend(probs)
        # 只统计“命中了某规则”的文件数
        ext = os.path.splitext(path)[1].lower()
        if ext in RULES:
            checked += 1

    if all_problems:
        print(f"[FAIL] 编码/行尾契约 {len(all_problems)} 处违规：")
        for p in all_problems:
            print(f"  - {p}")
        return 1
    print(f"[OK] 编码/行尾契约通过（校验命中 {checked} 个文件，0 违规）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
