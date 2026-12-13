"""main.py — Web 服务入口（uvicorn）
生成后通常不需要修改。

功能特性：
  - 等待端口可用、自动端口探测、优雅退出
  - 双包结构支持：自动检测扁平 src/app.py 或嵌套 src/<pkg>/app.py
  - 源码路径：资源位于 src/，持久化数据位于项目根目录

来源：fasthtml-skill Web 应用入口模板（浏览器访问本地 HTTP 服务）
"""
import os, uvicorn, socket, signal
from pathlib import Path

RESOURCE_DIR = Path(__file__).resolve().parent
DATA_DIR = RESOURCE_DIR.parent
_src = str(RESOURCE_DIR)


def find_free_port(start: int = 5001, end: int = 6000) -> int:
    """自动探测空闲端口"""
    for port in range(start, end):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("未找到可用端口")


def start() -> None:
    """供 pyproject.toml [project.scripts] 注册的入口函数"""
    PORT = int(os.environ.get("PORT", 0)) or find_free_port()
    print(f"[OK] Web 服务启动：http://127.0.0.1:{PORT}")

    try:
        from app import app
    except ImportError:
        import importlib
        _pkg = None
        for _p in os.listdir(_src):
            _pkg_path = Path(_src) / _p
            if _pkg_path.is_dir() and not _p.startswith("_") and (_pkg_path / "app.py").exists():
                _pkg = _p
                break
        if _pkg:
            app = getattr(importlib.import_module(f"{_pkg}.app"), "app")
        else:
            raise ImportError("未找到 app 模块：检查 src/ 下是否存在 app.py 或 <pkg>/app.py")

    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, reload=False)
    server = uvicorn.Server(config)

    def _cleanup(*args):
        server.should_exit = True
        print("[INFO] 正在退出...")

    signal.signal(signal.SIGINT, _cleanup)
    server.run()


if __name__ == "__main__":
    start()
