# FastHTML 与 pywebview 源代码运行模式

> 本文说明源代码项目中的 FastHTML 服务、pywebview 窗口与一键启动器如何协同工作。本技能只交付源码运行，不构建冻结产物。

## 1. FastHTML 的超媒体范式

FastHTML 使用服务端渲染：uvicorn 按请求生成 HTML，HTMX 请求通常返回页面片段。pywebview 窗口承载指向本地服务的页面，业务页面仍由 FastHTML 路由生成。

## 2. 源代码入口与启动顺序

源代码项目的桌面入口位于 `src/main.py`。先启动 uvicorn，再等本地 HTTP 服务就绪，最后创建 pywebview 窗口。绑定地址统一使用 `127.0.0.1`。

```python
import os
import threading
import time
from pathlib import Path

import requests
import uvicorn
import webview

PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
PORT = int(os.environ.get("PORT", "5001"))

from app import app


def wait_for_server(url: str, timeout: int = 30) -> bool:
    for _ in range(timeout):
        try:
            requests.get(url, timeout=1)
            return True
        except requests.RequestException:
            time.sleep(1)
    return False


def run_server() -> None:
    uvicorn.run(app, host="127.0.0.1", port=PORT, reload=False)


if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    if not wait_for_server(f"http://127.0.0.1:{PORT}/healthz"):
        raise RuntimeError("FastHTML 服务未能及时启动")
    webview.create_window("我的应用", f"http://127.0.0.1:{PORT}")
    webview.start(debug=True)
```

`webview.start()` 阻塞主线程；源服务运行在 daemon 线程中，窗口关闭后进程可以退出。若使用 pywebview 的启动回调，先确认服务线程的退出行为符合项目要求。

## 3. 端口与服务就绪

固定端口可能被占用。可通过 `launcher.json` 或环境变量配置端口，或使用 `socket` 检查可用端口。选择端口后，应把同一个值传给 uvicorn 与 `create_window()`。端口探测与绑定之间仍可能发生竞争，因此捕获并记录绑定错误。

窗口创建前请求 `/healthz`，确认应用层服务已经就绪；不要只等待固定秒数。健康检查端点应轻量并避免依赖耗时的外部操作。

## 4. 项目路径与数据

入口位于 `src/main.py` 时，项目根目录可按下式定位：

```python
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SRC_DIR.parent
DATA_DIR = PROJECT_DIR / "data"
```

源代码资源通过 `SRC_DIR` 或明确的子目录读取；数据库、下载与日志等可写数据放到 `DATA_DIR` 或项目明示的用户数据目录。保持资源与可写数据分开，并确保目标目录存在。

## 5. 开发入口与热重载

用户一键启动使用 `启动.bat` → `launcher.py` → `src/main.py`，依赖安装在项目 `.venv`。开发者可使用 `src/dev_main.py` 在浏览器中运行热重载服务；仅该开发入口启用 `reload=True`。

```bash
python src/dev_main.py
```

## 6. 退出与伴随服务

关闭窗口后，daemon uvicorn 线程随主进程退出。若应用启动了外部业务服务，应由 `launcher.json` 的 `side_processes` 管理，声明工作目录与就绪端口，并在退出时终止这些子进程。不要只检查主 HTTP 服务；还要检查关键后台服务的业务健康端点。

## 7. 控制台与日志

源代码启动器保留控制台实时输出并写入 `启动诊断.log`。应用自己的日志应使用 `logging`，写入项目配置的数据目录；不要用全量重定向隐藏依赖安装或启动过程中的输出。

## 8. 静态资源

源代码运行时，静态资源来自项目文件系统。把资源放在 `src/` 下的稳定目录，并使用明确的项目路径配置 FastHTML 静态路由。离线资源可放在 `src/static/vendor/`；联网应用可按设计使用 CDN。源代码应用不需要冻结目录检测或 `--add-data` 配置。

## 9. 常见联调问题

| 现象 | 常见原因 | 检查方式 |
|---|---|---|
| 窗口白屏，HTTP 不通 | 服务未启动、端口被占用或入口导入失败 | 查看启动器日志并请求 `/healthz` |
| 浏览器能访问但窗口白屏 | 创建窗口早于服务就绪、WebView2 缺失或 URL 配置错误 | 检查健康等待、`127.0.0.1` 地址与 WebView2 Runtime |
| 关闭窗口后进程仍在 | 服务或伴随进程使用非 daemon 线程且未清理 | 检查线程、`side_processes` 退出清理 |
| 页面链接返回 404 | 前端 URL 与显式注册的后端路由不一致 | 运行路由链路检查并修正路径 |
| 静态资源 404 | 路由映射与源项目目录不一致 | 从 `SRC_DIR` 检查目标文件与静态路由配置 |

带业务后端交互的模态框必须使用已注册路由；所有 `hx_get`、`href` 与 `action` 都应通过路由链路检查。

本技能不支持 EXE、macOS 应用或 Linux AppImage 构建，相关需求不在本技能范围内。