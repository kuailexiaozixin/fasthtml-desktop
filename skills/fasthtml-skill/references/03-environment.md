# 环境准备

> 对应工作流 ③ 环境准备。为 FastHTML 源代码开发与一键启动准备 Python、uv 和项目虚拟环境。

## Python 与 uv

新项目使用 Python **3.11 或更高版本**，与项目模板的 `requires-python = ">=3.11"` 一致。先运行 `scripts/ensure_uv_env.sh`（或 `.ps1`）安装/检查 uv、配置镜像并准备 Python；不要用零散命令替代环境脚本。

## 项目虚拟环境

FastHTML 项目在项目目录内使用 `.venv`。脚手架生成的 `launcher.json` 将 `use_venv` 设为 `true`；首次双击 `启动.bat` 时，`launcher.py` 会创建 `.venv`、切换到该解释器，并把缺少的依赖安装到项目环境。开发者也可使用 `uv sync` 同步 `pyproject.toml` 中的依赖。

不要把项目依赖装入用户全局 Python。日常开发通过 `uv add <包名>` 更新 `pyproject.toml`，并在需要时运行 `uv sync`。启动器会逐条读取 `requirements.txt` 检查项目运行依赖；该运行时行为是源代码一键启动的一部分。

## 基础运行时依赖

```toml
[project]
requires-python = ">=3.11"
dependencies = [
    "python-fasthtml",
    "pywebview",
    "pythonnet",  # Windows pywebview WinForms/WebView2 运行时依赖
    "uvicorn",
    "requests",
]
```

按业务需要再添加 `pandas`、`openpyxl`、`pydantic` 等依赖。需要锁定项目环境时提交 `uv.lock`。

## pywebview 运行环境

开发环境中可用以下命令查看已安装版本：

```bash
python -c "import webview; print(f'pywebview {webview.__version__}')"
```

Windows 桌面窗口需要 Microsoft Edge WebView2 Runtime。源代码启动器会检查常见安装位置并提示用户安装；不要让启动器在用户不知情时静默安装运行时。官方安装说明：<https://developer.microsoft.com/en-us/microsoft-edge/webview2/>。

## 中国网络环境

安装 Python 包前可配置 uv 镜像：

```bash
uv config set index-url https://mirrors.aliyun.com/pypi/simple/
```

## PowerShell 包装脚本

| PowerShell 脚本 | Git Bash 包装脚本 | 用途 |
|---|---|---|
| `ensure_uv_env.ps1` | `ensure_uv_env.sh` | 安装 uv、配置镜像并准备 Python |
| `bootstrap_project.ps1` | `bootstrap_project.sh` | 生成 `web-desktop-source` 项目骨架 |

Git Bash 下优先使用 `.sh` 包装。包装脚本通过 PowerShell 调用对应的 `.ps1`。

## 命令执行约定

- 环境脚本、`uv add`、`uv sync`、质量检查与源代码应用启动由 Agent 发起；涉及联网安装或写文件时按当前环境授权流程执行。
- 用户没有要求学习命令行时，优先直接完成必要操作，不要把运行命令作为默认答案。
- 本技能不构建 EXE、macOS 应用或 Linux AppImage，环境清单不包含打包工具。