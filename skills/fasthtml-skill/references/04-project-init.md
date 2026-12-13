# 项目初始化（④ 骨架落地）

> 本文只负责「项目骨架如何落地」。**一键启动脚本的全部规则（交付物构成、启动器铁律、场景分叉、`use_venv` 链路、examples 策略指针）已集中到 [`08-delivery.md` §第一形态](08-delivery.md)**，此处不再重复；写启动器、改启动器、排查启动器问题，一律去该文件。

## 骨架落地流程

```bash
# 1. 环境就绪（优先 .sh，无 dash 环境再用 .ps1）
bash ./scripts/ensure_uv_env.sh

# 2. 创建项目并进入
mkdir my-web-app && cd my-web-app
python -m venv .venv

# 3. 运行 bootstrap 生成骨架
bash ../scripts/bootstrap_project.sh -ProjectDir . -AppName "MyApp"

# 4. 补充业务依赖
uv add pandas openpyxl   # 按需
```

## 必遵要点

* **必须跑 bootstrap 脚本**：新建项目必须运行 `./scripts/bootstrap_project.sh`（优先）或 `./scripts/bootstrap_project.ps1` 生成骨架。**禁止从零手写 `pyproject.toml` 或逐级 mkdir**；必须先有骨架再写代码——骨架落地前，禁止开始写任何 `.py` 业务代码。
* **标准交付物**：骨架 + `.gitignore` + `.env.example` + `启动.bat` + `launcher.py` + `launcher.json` + 双用途 `README.md` + `requirements.txt`。这些启动器文件的**完整规则与铁律见 [`08-delivery.md` §第一形态](08-delivery.md)**。
* **骨架用脚本、逐文件 Write，禁单条巨命令**批量造文件。

## 验收标准

骨架由 bootstrap 生成、`uv sync` 成功；可双击 `启动.bat` 的前提条件齐备（启动器本身规则与验收见 [`08-delivery.md` §第一形态](08-delivery.md)）。

> examples（演示语料）的启动器策略与真实项目正好相反，见 `examples/README.md` §启动器策略（examples 专属）；通用铁律见 [`08-delivery.md` §第一形态](08-delivery.md)。
