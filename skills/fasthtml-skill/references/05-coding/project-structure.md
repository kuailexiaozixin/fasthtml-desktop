# 项目结构与代码规范

## 标准项目结构（分层模块化）

所有 `fasthtml-skill` 项目统一采用**分层模块化**结构：表示层（视图与路由）→ 业务层（业务域包）→ 数据层（数据访问）。依赖单向自上而下，禁止跨层调用。参照实现：`examples/FastERP/`（内层 `FastERP/FastERP/`：`web/` 表示层 + `fasterp/` 业务域包 + `db.py` 数据层 + `web_app.py` 组装入口）。

### 分层骨架

```text
my-desktop-app/
├── pyproject.toml            ← 项目配置与依赖声明
├── .venv/                    ← 虚拟环境（不提交）
├── .env.example              ← 环境变量模板
├── .gitignore                ← 忽略规则
├── src/
│   ├── __init__.py
│   ├── main.py               ← ★ 应用入口（pywebview + uvicorn，基本不动）
│   ├── app.py                ← ★ 组装入口：fast_app + 模块注册 + 路由转发（不写业务）
│   ├── web/                  ← 表示层：视图与路由（按页面/功能域拆模块）
│   │   ├── __init__.py
│   │   ├── views.py          ← 页面视图（按 ② 页面结构清单实现）
│   │   ├── layout.py         ← 布局框架与设计系统（统一 CSS 变量 + page() 壳）
│   │   ├── landing.py        ← 落地页 / 登录
│   │   └── ...
│   ├── services/             ← 业务层：业务域包（按业务域拆模块，高内聚低耦合）
│   │   ├── __init__.py
│   │   ├── sales.py          ← 业务域：销售（自含业务规则与状态机）
│   │   ├── purchasing.py     ← 业务域：采购
│   │   ├── inventory.py      ← 业务域：库存
│   │   ├── accounting.py     ← 业务域：会计
│   │   ├── config.py         ← 技术横切：配置
│   │   └── errors.py         ← 技术横切：错误
│   ├── db.py                 ← 数据层：单一数据访问面（Repository 模式）
│   ├── migrations/           ← SQL 版本化迁移（可选）
├── data/                     ← 运行时数据（SQLite 数据库等）
│   └── .gitkeep
├── tests/                    ← 测试（对着业务域接口写：test_accounting / test_api / ...）
│   └── __init__.py
└── README.md                 ← 双用途说明（用户说明书 + LLM 克隆说明书）
```

### 模块划分：业务域优先

模块第一维度是**业务域**（sales / purchasing / inventory / accounting / preorders），技术横切（auth / config / errors）为第二维度：

- **表示层 `web/`**：按页面/功能域拆模块（views / layout / landing / seo / api 等），每个模块只渲染自己的页面与交互，只调业务层接口，不直接读写数据库。
- **业务层 `services/`**：按业务域拆包，每个域自含业务规则与状态机；模块间只经显式函数/接口通信，禁止互相 import 内部实现。
- **数据层 `db.py`**：单一数据访问面（Repository 模式），业务层不直接写 SQL。

选择依据：

| 维度 | 分层模块化（默认，全部业务系统） |
|------|----------------|
| 项目复杂度 | 业务系统一律分层；单页脚本不适用本结构 |
| 模块拆分 | ✅ 按业务域拆包，高内聚低耦合 |
| 导入路径 | `from web import views` / `from services.sales import create_order` |
| 源代码启动 | `启动.bat` → `launcher.py` → `src/main.py` |
| 参照实现 | `examples/FastERP/`（内层 `FastERP/FastERP/`：web/ + fasterp/ + db.py + web_app.py） |

### 核心层分工

```mermaid
flowchart LR
    main_py[main.py<br/>入口层] -->|启动 uvicorn| app_py[app.py<br/>组装入口]
    main_py -->|打开窗口| pywebview[pywebview 桌面壳]
    app_py -->|注册路由| web[web/<br/>表示层]
    web -->|调用| svc[services/<br/>业务层]
    svc -->|调用| db_py[db.py<br/>数据层]
```

#### main.py（入口层）

负责：
- 源代码模式下确定 `src/` 资源目录与项目根目录
- 启动 uvicorn（`reload=False`）
- 延迟 1.5 秒打开 pywebview 窗口
- 提供优雅退出逻辑

**此文件生成后基本不需要修改。**

#### app.py（组装层）

负责：
- `fast_app()` 初始化（含 LAYOUT_CSS 注入）
- 挂载子应用（如 `/api`）
- 注册各业务域路由（转发到 `web/` 视图函数）

**只做组装，不写业务逻辑。** 参照 FastERP `web_app.py`：纯组装入口，业务全在 `web/` 与业务域包。

#### web/ 表示层（视图与路由）

负责：
- 定义 FastHTML 路由（`@rt`）
- 编写 FastTags 组件与布局（`layout.py` 设计系统）
- 处理表单、HTMX 交互
- 调用业务层接口（禁止直接写 SQL）

**这是界面实现的主工作区**——界面与业务一体，路由函数即界面出口。

#### services/ 业务层（业务域包）

负责：
- 业务规则、用例编排、校验
- 状态机流转（如订单 Draft→Confirmed→Delivered→Invoiced→Closed）
- 只调数据层接口，不依赖 FastHTML UI 细节

**这是业务逻辑的主工作区。**

#### db.py 数据层

负责：
- 单一数据访问面（Repository 模式）
- SQL 与存储适配（SQLite / PostgreSQL 双引擎可选）
- 业务层不直接写 SQL

---

## 代码规范

### 导入顺序

```python
# 1. 标准库
import sys, os, json
from pathlib import Path

# 2. 第三方库
from fasthtml.common import *
import webview
import uvicorn

# 3. 本地模块
from components.layout import sidebar
from utils.helpers import format_date
```

### FastHTML 组件规范

- 位置参数 = 子元素（children）
- 关键字参数 = HTML 属性
- 保留字用下划线别名：`cls` → `class`，`_for` → `for`
- 所有 CSS/JS 必须内联到 `Style()` / `Script()`，不依赖外部文件

```python
# 正确
Div(H1("标题"), P("正文"), cls="container")

# 错误（关键字参数在位置参数前）
Div(cls="container", H1("标题"))
```

### 源代码路径

`src/main.py` 与 `src/app.py` 保持在源项目中运行。资源从 `src/` 读取，可写数据放在项目根目录的数据目录：

```python
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
BASE_DIR = SRC_DIR.parent
DB_PATH = BASE_DIR / "data" / "app.db"
CONFIG_PATH = BASE_DIR / "config.json"
```

### 日志规范

```python
import logging
from logging.handlers import RotatingFileHandler

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        RotatingFileHandler(LOG_DIR / "app.log", maxBytes=5*1024*1024, backupCount=30),
        logging.StreamHandler(),
    ]
)
logger = logging.getLogger(__name__)
```

### 类型注解

所有函数和方法必须有完整的类型注解：

```python
def process_file(filepath: Path, output_dir: Path) -> dict[str, int]:
    """处理文件并返回统计结果"""
    ...
```

---

## 架构分层与模块化（表示层-业务层-数据层）

所有 `fasthtml-skill` 项目按 **表示层-业务层-数据层** 三层分层，依赖单向自上而下。这是**模块化、关注点分离、高内聚低耦合**的具体落点：

```
表示层（FastHTML 视图 / HTMX 组件 / 路由）
    │  只调业务层接口，不直接写 SQL / 碰数据库
    ▼
业务层（services/ 业务逻辑 / 用例编排 / 校验）
    │  只调数据层 Repository，不依赖 FastHTML UI 细节
    ▼
数据层（db/ repository / SQLite / 存储）
```

- **模块化**：按业务域拆包（如 `sales`、`purchasing`、`inventory`、`accounting`），技术横切（auth / config / errors）为第二维度，每个模块高内聚、接口清晰；`components/` 放可复用 UI，`utils/` 放无状态工具，`services/` 放业务规则，`db/` 放数据访问。
- **关注点分离**：UI（渲染/交互）、业务规则、数据访问、配置读取、日志各自独立成层/模块，禁止把 SQL 写在视图、把业务规则写在路由、把配置硬编码在组件里。
- **高内聚低耦合**：一个模块只做一件事；模块间经显式函数/接口协作，禁止互相 `import` 内部实现；公共逻辑抽到 `components/`、`utils/` 共享，消除 copy-paste；避免循环依赖。
- **数据访问收敛**：统一走 Repository 模式（见 `references/02-architecture/04-data-architecture.md`），业务层不直接写 SQL，便于替换存储与测试。
- 模块拆分与接口契约流程见 `references/02-architecture/module-design.md`；完整架构设计见 `references/02-architecture/INDEX.md`。

## 源代码运行约定

| 约束 | 原因 |
|---|---|
| 静态资源路径来自项目 `src/` | 源代码启动器直接运行项目文件 |
| `src/main.py` 使用 `uvicorn.run(..., reload=False)` | 桌面入口保持单一服务实例 |
| 热重载只放在 `src/dev_main.py` | 浏览器开发入口与桌面入口职责清晰 |
| `启动.bat` 调用 `launcher.py`，配置 `use_venv=true` | 依赖进入项目 `.venv`，不污染全局环境 |
| 数据、日志写入项目数据目录 | 与源码及静态资源分开，便于定位和备份 |
| 使用 `127.0.0.1` 并处理端口占用 | 本地窗口访问地址与服务绑定保持一致 |

验证时检查 `launcher.json`、`requirements.txt`、`src/main.py` 与 `src/dev_main.py`；不要在 FastHTML 源代码模板中加入冻结路径判断或构建钩子。
