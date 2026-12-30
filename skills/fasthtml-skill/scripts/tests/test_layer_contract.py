"""check_layer_contract.py 的变异自检：证明门禁真能抓到跨层调用。"""
from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check_layer_contract.py"
SPEC = importlib.util.spec_from_file_location("check_layer_contract", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(mod)


class TestLayerContract:
    def test_layer_of(self):
        assert mod.layer_of("web/pages.py") == "view"
        assert mod.layer_of("services/orders.py") == "business"
        assert mod.layer_of("db.py") == "data"
        assert mod.layer_of("app.py") == "assembly"
        assert mod.layer_of("README.md") == "none"

    def test_compliant_project_passes(self, tmp_path):
        (tmp_path / "web").mkdir()
        (tmp_path / "services").mkdir()
        (tmp_path / "app.py").write_text("import web.pages\nimport services.orders\n", encoding="utf-8")
        (tmp_path / "web" / "pages.py").write_text("import services.orders\n", encoding="utf-8")
        (tmp_path / "services" / "orders.py").write_text("import db\n", encoding="utf-8")
        (tmp_path / "db.py").write_text("import sqlite3\n", encoding="utf-8")
        assert mod.scan(tmp_path) == []

    def test_view_importing_db_is_blocked(self, tmp_path):
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "pages.py").write_text("import sqlite3\nfrom db import conn\n", encoding="utf-8")
        bad = mod.scan(tmp_path)
        assert len(bad) == 2
        assert all("view" in x for x in bad)

    def test_view_direct_sql_is_blocked(self, tmp_path):
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "pages.py").write_text(
            'import db\ndef f():\n    db.conn.execute("SELECT * FROM t")\n', encoding="utf-8")
        bad = mod.scan(tmp_path)
        assert len(bad) == 2 and any("SQL" in x for x in bad)

    def test_business_importing_web_is_blocked(self, tmp_path):
        (tmp_path / "services").mkdir()
        (tmp_path / "services" / "orders.py").write_text("import web.pages\n", encoding="utf-8")
        bad = mod.scan(tmp_path)
        assert len(bad) == 1 and "business" in bad[0]

    def test_main_exit_codes(self, tmp_path):
        (tmp_path / "src" / "web").mkdir(parents=True)
        (tmp_path / "src" / "web" / "p.py").write_text("import db\n", encoding="utf-8")
        assert mod.main(["--root", str(tmp_path)]) == 1
        (tmp_path / "src" / "web" / "p.py").write_text("import services.x\n", encoding="utf-8")
        assert mod.main(["--root", str(tmp_path)]) == 0
        assert mod.main(["--root", str(tmp_path), "--src", "missing"]) == 2
