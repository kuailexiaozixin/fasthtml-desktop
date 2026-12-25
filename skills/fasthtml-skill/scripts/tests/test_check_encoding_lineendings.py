"""check_encoding_lineendings.py 的变异自检。

门禁自身须证明「合规放行、四类违规逐一拦下」——否则它只是一条会静默放行的空契约。
按仓库既有测试风格（importlib 加载被测脚本 + pytest 用例）组织。
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check_encoding_lineendings.py"
SPEC = importlib.util.spec_from_file_location("check_encoding_lineendings", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(mod)

CRLF = b"\r\n"
BOM = b"\xef\xbb\xbf"


def _write(tmp: Path, name: str, data: bytes) -> Path:
    p = tmp / name
    p.write_bytes(data)
    return p


class TestCheckEncodingLineendings:
    def test_compliant_bat_py_ps1_pass(self, tmp_path):
        bat = _write(tmp_path, "启动.bat", "python launcher.py %*\r\n".encode("gbk"))
        py = _write(tmp_path, "app.py", b"# -*- coding: utf-8 -*-\nprint('ok')\n")
        ps1 = _write(tmp_path, "a.ps1", BOM + "Write-Host 'ok'\r\n".encode("utf-8"))
        assert mod.check_one(bat) == []
        assert mod.check_one(py) == []
        assert mod.check_one(ps1) == []

    def test_bat_with_lone_lf_caught(self, tmp_path):
        # 铁律：.bat 须 CRLF。纯 ASCII 但含孤立 LF 的 bat 同样被拦（不因为是 ASCII 而放行）
        p = _write(tmp_path, "start.bat", b"python launcher.py %*\n")
        assert any("CRLF" in x for x in mod.check_one(p))

    def test_bat_mixed_crlf_and_lf_caught(self, tmp_path):
        p = _write(tmp_path, "启动.bat", b"line1\r\nline2\n")
        assert any("CRLF" in x for x in mod.check_one(p))

    def test_utf8_bat_caught_only_for_bom_not_gbk(self, tmp_path):
        # UTF-8 BOM 的 bat 必须报；纯 UTF-8 无 BOM 的 ASCII bat 不报
        # （GBK 内容正确性由生成器 gen_launchers 保证，门禁不强判 GBK，避免误报）
        bom_bat = _write(tmp_path, "bom.bat", BOM + b"echo hi\r\n")
        assert any("BOM" in x for x in mod.check_one(bom_bat))
        plain_bat = _write(tmp_path, "plain.bat", b"echo hi\r\n")
        assert mod.check_one(plain_bat) == []

    def test_ps1_with_cjk_and_no_bom_caught(self, tmp_path):
        p = _write(tmp_path, "env.ps1", "写中文注释\r\n".encode("utf-8"))  # 无 BOM 含非 ASCII
        probs = mod.check_one(p)
        assert any("BOM" in x for x in probs), probs

    def test_ascii_ps1_without_bom_not_caught(self, tmp_path):
        # 纯 ASCII 的 .ps1 无 BOM 也能被 PowerShell 正确读，不误伤跨平台脚本
        p = _write(tmp_path, "pure.ps1", b"Write-Host 'ok'\r\n")
        assert mod.check_one(p) == []

    def test_py_with_bom_caught(self, tmp_path):
        p = _write(tmp_path, "app.py", BOM + b"print('ok')\n")
        assert any("BOM" in x for x in mod.check_one(p))

    def test_unknown_extension_ignored(self, tmp_path):
        p = _write(tmp_path, "data.bin", BOM + b"\x00\xff")
        assert mod.check_one(p) == []

    def test_main_exits_nonzero_on_violation(self, tmp_path):
        _write(tmp_path, "bad.ps1", "中文\r\n".encode("utf-8"))  # 无 BOM 含 CJK
        import sys
        saved = sys.argv
        sys.argv = ["check_encoding_lineendings.py", "--root", str(tmp_path)]
        try:
            rc = mod.main()
        finally:
            sys.argv = saved
        assert rc == 1, f"违规目录应退出 1，实际 {rc}"

    def test_main_exits_zero_on_clean_tree(self, tmp_path):
        _write(tmp_path, "a.py", b"print('ok')\n")
        _write(tmp_path, "启动.bat", "python x\r\n".encode("gbk"))
        import sys
        saved = sys.argv
        sys.argv = ["check_encoding_lineendings.py", "--root", str(tmp_path)]
        try:
            rc = mod.main()
        finally:
            sys.argv = saved
        assert rc == 0, f"干净目录应退出 0，实际 {rc}"
