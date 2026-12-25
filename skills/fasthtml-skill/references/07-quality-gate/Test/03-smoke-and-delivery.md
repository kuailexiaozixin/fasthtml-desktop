# 源代码冒烟检查与交付门禁

> 本文件规定 FastHTML 项目的源代码启动验证。本文件不包含 EXE、macOS 应用或 Linux AppImage 的构建与产物检查。

## 启动入口检查

从项目目录双击 `启动.bat`。首次启动应按 `launcher.json` 在项目内创建 `.venv`，依据 `requirements.txt` 安装缺少的依赖，再启动 `src/main.py` 提供本地 HTTP 服务。启动器须保留控制台提示与 `启动诊断.log`。

确认：

- Python 3.11+ 可用，项目虚拟环境与依赖预检完成。
- FastHTML 服务绑定 `127.0.0.1`，健康端点（建议 `/healthz`）返回成功。
- 浏览器能打开服务页面；若应用有后台服务，还要检查其业务健康端点。
- 至少一条主要业务操作能完成，异常输入能给出明确反馈。
- 服务停止后应用进程与伴随服务正常退出，端口释放。

## HTTP 与 UI 检查

仅服务模式可用 `启动.bat server` 启动服务。通过 HTTP 检查健康端点与一条主要业务路径：

```python
import requests

base = "http://127.0.0.1:5001"
response = requests.get(f"{base}/healthz", timeout=10)
assert response.status_code == 200
```

HTML 结构审计使用 `scripts/ui_audit.py`（设计质量）或 `scripts/ui_headless_verify.py`（功能结构）。

## 退出与进程清理

用 `启动.bat` 启动的进程应由 `Ctrl+C` 或服务停止正常结束。若由自动化启动，记录启动器的进程 ID，并在检查结束时终止其子进程；确认本地端口不再监听。

## CI 与发布前门禁

CI 可执行逻辑测试、路由检查、编码/行尾契约、引用检查、HTML 审计与 HTTP 冒烟。交付前检查脚手架与文档一致、依赖声明完整、源码启动成功、主要业务流程正常，并按 `references/08-delivery.md` 的交付清单填写交付记录。

本技能的交付对象是源代码项目及其一键启动器。本技能不构建冻结二进制产物，产物冒烟不在本文档范围。