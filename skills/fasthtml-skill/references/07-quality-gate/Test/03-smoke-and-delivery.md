# 源代码冒烟检查与交付门禁

> 本文件规定 FastHTML 项目的源代码启动验证。本文件不包含 EXE、macOS 应用或 Linux AppImage 的构建与产物检查。

## 启动入口检查

从项目目录双击 `启动.bat`。首次启动应按 `launcher.json` 在项目内创建 `.venv`，依据 `requirements.txt` 安装缺少的依赖，再启动 `src/main.py` 与 pywebview 窗口。启动器须保留控制台提示与 `启动诊断.log`。

确认：

- Python 3.11+ 可用，项目虚拟环境与依赖预检完成。
- FastHTML 服务绑定 `127.0.0.1`，健康端点（建议 `/healthz`）返回成功。
- pywebview 窗口显示服务页面；若应用有后台服务，还要检查其业务健康端点。
- 至少一条主要业务操作能完成，异常输入能给出明确反馈。
- 关闭窗口后应用进程与伴随服务正常退出，端口释放。

## HTTP 与 UI 检查

无头模式可用 `启动.bat server` 启动服务，不创建桌面窗口。通过 HTTP 检查健康端点与一条主要业务路径：

```python
import requests

base = "http://127.0.0.1:5001"
response = requests.get(f"{base}/healthz", timeout=10)
assert response.status_code == 200
```

无头 UI 结构审计使用 `scripts/ui_audit.py` 或 `scripts/ui_headless_verify.py`。桌面会话中使用 `scripts/ui_window_verify.py` 检查真实 pywebview 渲染，并在交互变化时使用 `scripts/ui_automate.py`。HTML 结构审计通过不代表窗口视觉正常。

## 退出与进程清理

用 `启动.bat` 启动的进程应由窗口关闭或 `Ctrl+C` 正常结束。若由自动化启动，记录启动器的进程 ID，并在检查结束时终止其子进程；确认本地端口不再监听。

## CI 与发布前门禁

无 GUI 的 CI 可执行逻辑测试、路由检查、引用检查、HTML 审计与 HTTP 冒烟；pywebview 视觉检查仅在环境能够创建桌面窗口时执行。交付前检查脚手架与文档一致、依赖声明完整、源码启动成功、主要业务流程正常，并填写 `docs/delivery-checklist.md`。

本技能的交付对象是源代码项目及其一键启动器。本技能不构建冻结二进制产物，产物冒烟不在本文档范围。