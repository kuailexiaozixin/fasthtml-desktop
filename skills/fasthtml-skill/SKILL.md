---
name: fasthtml-skill
description: >
  FastHTML + pywebview 桌面应用的开发技能。覆盖需求澄清、FastHTML Web 开发、
  pywebview 桌面壳、源代码运行与一键启动器（本地 HTTP 服务）。
  当用户提到"fasthtml""pywebview""Web 桌面""HTMX 界面""本地 HTTP 服务"
  或"源码一键启动"时使用本技能。本技能不构建 EXE 或冻结产物。
version: "1.17.22"
author: agent
agent_created: true
platform: multi
license: MIT

metadata:
  openclaw:
    requires:
      bins:
        - python
    homepage: https://github.com/kuailexiaozixin/fasthtml-skill
    emoji: "🖥️"
---


# fasthtml-skill

***

## 0 使用前置：上游同步 + 共享 venv + 一键启动（首次安装必做）

本技能经 GitHub 仓库分发时，`examples/`（predictivelabsai 组织 26 个 FastHTML 应用快照）可能仅保留占位或被裁剪。
**首次使用本技能前（或任一 example 只剩占位/不完整时），先运行：**

    python scripts/sync_upstream.py --ensure

一次自动完成三件事：
1. **同步上游**：先按远端 HEAD 跳过最新项；默认经 compare → trees → raw 做文件级增量，变更过多或增量不可用时改用固定 SHA 的整仓库 tarball 兜底；所有 stage 均校验文件集与 blob SHA 后再替换；
2. **深度清理**：按 `manifest.json` 的 `exclude` 排除无用产物（Playwright `output/`、`docs` 的 PDF/PPT/演示图、`screenshots/` 等），保留源码与可运行数据，省体积；
3. **建共享 venv + 一键启动**：创建 `examples/.venv`（基础解释器见 `manifest.json` 的 `venv.python`），合并各 example 依赖装入、依赖变化自动重装；为缺 `启动-*.bat` 的 example 生成简化启动脚本（已有者保留）。

> 幂等：本地已完整、venv 已建、依赖未变时均跳过。机制与源清单详见 `manifest.json` + `scripts/sync_upstream.py`。

***

## HARD-GATE：写 FastHTML 代码前先读官方文档

**核心地址（必须先拿到）：**

- 本地索引：`references/05-coding/fasthtml/fasthtml-llms.txt`
- pyskills live guide：`import fasthtml.skill; doc(fasthtml.skill)`

**优先地位：`llms.txt` 与 `doc(fasthtml.skill)` 是第一入口，写代码前优先读取；但前者只是索引、后者只是 compact guide，两者都不是完整 API 正文。** 需要具体 API、组件签名或教程细节时，**必须按索引中的链接抓取对应 `.md` 页面**。只读索引/compact guide 就开始编码 = 违规。

相对链接以索引文件头的 `Base URL` 解析；pyskills 的 `doc()` 读取当前安装版本，可能领先或落后本地索引。详细来源与刷新策略见 `references/05-coding/fasthtml/fasthtml-doc-sources.md`。

阅读后聚焦本任务相关的关键结论、API 签名/组件、以及与 FastAPI 的语法差异；否则 API 使用错误、组件属性遗漏、路径映射失败。

**必须按工作流制定任务计划，不得跳过任何步骤，不得漏步骤未执行。** 尤其重视 ⑦ 质量门禁的三个阶段（持续验证→全面验证→预发布门禁），每个阶段中的所有检查项均须执行通过，不可省略。

***

## 排障

> **排障指南（问题沉淀首选）**：`./docs/troubleshooting.md` —— 执行过程中发现的问题（现象、本质）及解决办法，**优先沉淀到此文件**，除非是特别重要的主干内容。SKILL.md 只保留铁律/规则本身，踩坑叙事与排障步骤迁入 troubleshooting.md。

***

## 完整工作流与分步执行详解（= 后续 AI 的唯一执行清单）

> 本流程即后续 AI 的唯一执行清单，按 ①→⑨ 顺序执行，**不可跳过、不可乱序**。每个步骤内联必读参考、复用要点、产出物与验收标准，**铁律直接写在本步骤内**——没有独立的"铁律章节"，读到哪步执行哪步的规则。须读完并执行完本步骤全部内容后再进入下一步，**不得跳过任一字段**。

### 分支：新建项目 / 已有项目

用户说"帮我做个桌面工具"时，先判断是新建项目还是已有项目：

* **新建项目** → 按下方 ①→⑨ 完整流程执行。
* **已有项目** → 跳过 ①-④，执行结构合规检查：
  1. 检查 src/ 下存在 app.py 或 <pkg>/app.py
  2. 检查 src/main.py 是否存在且入口正确
  3. 检查 启动.bat / launcher.json / requirements.txt（或 pyproject.toml）是否存在（依赖装进项目 venv，由 launcher.json 的 use_venv 管理，不污染用户全局环境）
  4. 检查 pyproject.toml 依赖是否完整
  5. 检查界面渲染与交互（图标/重叠/对比度/空白页等）
  合规检查通过后 → 进入 ⑤ 编码（界面与业务一体）；界面观感完善与视觉质检走 ⑥。

### ① 需求澄清

* **任务**：问清楚做什么、输入输出、给谁用；产出需求优先级表。
* **必读**：`references/01-need-discovery.md`（首轮话术、必问问题、可测试验收标准捕获）。
* **复用**：扫 `examples/README.md`，若已有同类业务场景（CRM/ERP/表格/文件管理等）直接复用其业务建模与入口范式，非必要不自造轮子。
* **要点**：同时捕获**可测试验收标准**（输入/输出/边界/异常路径），作为 ⑤ 测试与 ⑨ 验收的依据。
* **产出物**：需求优先级表（MoSCoW 分级）。
* **验收标准**：Must/Should/Could/Won't 已分级，MVP 清单已确认。

### ② 架构设计

* **任务**：定 MVP 边界；**定骨架（几层、哪几个业务域、域间依赖方向，建筑结构图）**；**定域内细节（每域功能清单、接口契约、数据流，房间布置图）**；**数据模型与状态机前置**；**完成界面设计活动（信息架构、布局决策、设计系统选型）**。
* **必读**：`references/02-architecture/INDEX.md`（模块设计 + 18 章导航）。按项目复杂度选读章节：
  * 简单项目：`references/02-architecture/01-system-context.md`（系统上下文与边界）、`references/02-architecture/10-checklist.md`（设计检查清单）、`references/02-architecture/17-mvp-boundary.md`（MVP 边界表）
  * 中等复杂度：另加 `references/02-architecture/03-module-decomposition.md`（模块分解）、`references/02-architecture/05-interface-design.md`（接口设计）、`references/02-architecture/07-scenario-driven.md`（场景驱动的架构类型选择）、`references/02-architecture/04-data-architecture.md`（数据架构）、`references/02-architecture/12-state-machine.md`（状态机）
  * 复杂企业应用：01-18 全部章节（02 核心业务流 `references/02-architecture/02-business-flow.md` / 06 统一架构框架 `references/02-architecture/06-unified-framework.md` / 08 ADR `references/02-architecture/08-adr.md` / 09 常见架构错误 `references/02-architecture/09-common-mistakes.md` / 11 架构模式选型 `references/02-architecture/11-pattern-selection.md` / 13 存储选择 `references/02-architecture/13-storage-selection.md` / 14 技术债 `references/02-architecture/14-tech-debt.md` / 15 错误处理 `references/02-architecture/15-error-handling.md` / 16 非功能设计 `references/02-architecture/16-non-functional.md` / 18 图生成指南 `references/02-architecture/18-diagram-guide.md`）
  * 界面设计活动：`references/05-coding/ui-design.md`（信息架构 / 布局决策 / CSS 框架与设计系统选型）
  * **样式铁律：本技能不使用 Pico CSS**。FastHTML `fast_app()` 默认注入 Pico，本技能一律以 `pico=False` 关闭，外观由自研 `layout.py` 设计系统 + 内联 CSS 决定；仅当用户明确要求 Pico 时例外（详见 `references/05-coding/ui-design.md`）。
* **复用**：先看 `examples/` 同类应用的架构（**分层模块化：`web/` 表示层 + 业务域包 + `db.py` 数据层，参照 `examples/FastERP/`（分层在 `FastERP/FastERP/` 子目录）**；插件化；入口壳（`templates/shared/main.py`）等），直接套用成熟范式，不重新发明。
* **铁律（架构选型：服务端渲染约束，选型前必读）**：FastHTML 是**服务端渲染**框架——HTML 由 uvicorn 按请求实时生成，**磁盘上无静态 HTML 入口文件**。
  * **禁用依赖静态 HTML 入口的工具**（注入式质检、`/live` 热重载、SSR 预渲染等）。
  * **正确路径是「真实渲染引擎」驱动**：用 pywebview 原生窗口质检与自动化（`scripts/ui_window_verify.py`、`scripts/ui_automate.py`），无需第二个浏览器；无 GUI 时用 headless HTML 审计（`scripts/ui_audit.py`）。两者都**非**解析静态 HTML。
  * pywebview 导入/启动、质检脚本用法、DOM 断言检查能力、像素截图等技术要点见 `references/07-quality-gate/Test/04-ui-tools.md`。
* **铁律（架构分层）**：所有项目强制按**表示层（UI/视图）→ 业务层（逻辑）→ 数据层（存储）** 三层分层，依赖方向**单向自上而下**，禁止跨层调用、禁止反向依赖：

  ```
  表示层（FastHTML 视图 / HTMX 组件 / 路由）
          │  只调业务层接口，不直接读写数据库
          ▼
  业务层（业务逻辑 / 用例编排 / 校验）
          │  只调数据层 Repository，不依赖 FastHTML UI 细节
          ▼
  数据层（SQLite / Repository / 存储）
  ```

  * **模块化（业务域优先）**：按**业务域**拆分模块（如 `sales`、`purchasing`、`inventory`、`accounting`，参照 `examples/FastERP/FastERP/fasterp/`），技术横切（auth / config / errors）为第二维度；每个模块高内聚（只做自己的事）、低耦合（模块间只经显式接口通信，禁止互相 import 内部实现）。
  * **关注点分离**：UI（渲染/交互）、业务逻辑、数据访问、配置读取、日志各自独立成层，禁止把 SQL 写在视图里、把业务规则写在路由里。
  * **高内聚低耦合**：一个模块/类只承担单一职责；依赖通过接口或函数注入，不产生循环依赖；公共逻辑抽到 `common/` 或 `utils/` 复用，消除 copy-paste。
  * **数据模型与状态机前置**：对数据管理型项目，架构设计的核心不是抽象分层，而是**表结构与状态流转**——表结构清单 + 状态机定义（如订单 Draft→Confirmed→Delivered→Invoiced→Closed、发票 Unpaid→Partly Paid→Paid→Overdue）列在产出物首位。数据模型定了，界面和业务函数都是它的投影（参照 FastERP：`db.py` 表结构 + 状态流转即价值重心）。
  * **接口契约即测试契约**：每个契约点直接落成 **pytest 骨架文件**——契约、测试、实现三者在编码阶段同步演进（参照 FastERP：`tests/test_accounting.py`、`tests/test_api.py` 对着业务域接口写）。
  * **设计活动内联**：页面结构清单（每页有哪些元素）、布局决策、CSS 框架与设计系统选型在本阶段确定，编码时直接实现，不单独制作原型文件。
* **产出物**：`docs/architecture.md`（MVP 边界表 + **表结构清单 + 状态机定义** + 分层与业务域骨架 + 每域功能清单与接口契约 + 数据流图 + **页面结构清单** + **pytest 接口骨架文件**）。
* **验收标准**：含 MVP 边界表 + 数据模型与状态机 + 模块分解 + 接口契约 + 业务流图 + 页面结构清单 + pytest 接口骨架。

### ③ 环境准备

* **任务**：安装 uv、配置镜像、安装 Python、创建虚拟环境。
* **必读**：`references/03-environment.md`（环境初始化 / 依赖管理 / pywebview 版本验证 / 命令代执行规则）。
* **执行**：先跑 `scripts/ensure_uv_env.sh`（或 `.ps1`），任何新建项目第一步，禁止跳过。
* **铁律**：
  * **环境先行**：任何新建项目前，**必须率先运行** `./scripts/ensure_uv_env.sh`（优先）或 `./scripts/ensure_uv_env.ps1`，**禁止跳过**。> `.sh` 版本只是调用同目录 `.ps1` 的薄包装（自动查找 `powershell.exe`/`pwsh` 并转发参数），AI 默认执行 `.sh` 版本；找不到 PowerShell 时直接在 PowerShell 中运行 `.ps1`，不要在本机另找 `dash`/`tclsh` 绕行。
  * **项目运行必须使用 venv**：`启动.bat` 调用 `launcher.py`，按 `launcher.json` 的 `use_venv=true` 在项目内创建并使用 `.venv`，依赖安装到该环境，不污染用户全局 Python。
  * **依赖管理**：运行时依赖用 `uv add <包名>` 写入 `pyproject.toml`；Windows pywebview 的 **pythonnet 属于运行时依赖**（EdgeChromium/WinForms 需要 `clr`），须保留在运行时清单。应用构建工具不属于本技能的运行时依赖，也不进入项目运行时清单。
  * **中国网络环境**：涉及 uv、Python 与包安装时，默认先设置镜像（`uv config set index-url https://mirrors.aliyun.com/pypi/simple/`）再执行。
* **命令代执行规则**：`uv init`、`uv add`、`uv sync`、`uv run`、`ruff`、`mypy`、`pytest` 默认由 AI 发起；运行命令需要系统授权、联网安装或写文件时 AI 负责发起；除非用户明确要求学习命令行，否则不要把"请你在终端执行以下命令"当成默认答案。本技能不处理冻结产物构建。
* **命令执行与超时**：`run_command` 默认超时 120s；依赖安装、环境同步或完整质量检查可能超过 120s，应显式延长超时或后台运行；**失败即拆步**——超时则拆成更小步骤，每步独立可验证。
* **产出物**：uv + Python + 镜像已配置。
* **验收标准**：`uv --version` 正常输出。

### ④ 项目初始化

* **任务**：生成 web-desktop-source 骨架 → `uv add` 补业务依赖 → `uv sync`。
* **必读**：`references/04-project-init.md`（一键启动器完整规则 + 项目初始化流程）。
* **执行**：跑 `scripts/bootstrap_project.sh`（或 `.ps1`）生成骨架，禁止从零手写 pyproject.toml。
* **铁律**：
  * **必须跑 bootstrap 脚本**：新建项目必须运行 `./scripts/bootstrap_project.sh`（优先）或 `./scripts/bootstrap_project.ps1` 生成骨架。**禁止从零手写 pyproject.toml 或逐级 mkdir**；**必须先有骨架再写代码**——骨架落地前，禁止开始写任何 .py 业务代码。
  * **标准交付物（每个 f-d 项目必备）**：骨架 + `.gitignore` + `.env.example` + **`启动.bat`（一键双击启动器）** + **`launcher.py`（一键启动决策层，双击后端的唯一逻辑源）+ `launcher.json`（启动配置）** + **双用途 `README.md`（用户说明书 + LLM 克隆说明书）** + `requirements.txt`（启动.bat 装依赖用）。
  * **启动器铁律（场景分叉）**：开发工作流（真实项目）与 examples（演示语料）的环境/依赖策略**全部相反**，禁止互相套用启动器。要点：
    * **bat 只派发，Python 做决策**：`启动.bat`（≤8 行，GBK+CRLF）只交权给 `launcher.py`，严禁在 batch 里写决策逻辑。
    * **逐条解析 `requirements.txt` 预检**，禁止写死模块名子集。
    * **禁止降级用户已装包**；**禁止 `os.execv`**（Windows 路径含空格必炸，用 `subprocess.call` + `sys.exit`）。
    * **`启动.bat` 必须 GBK/ANSI + CRLF**。
    * README 双用途：用户说明书 + LLM 克隆说明书。
    * 启动器通过 `launcher.json` 的 `use_venv=true` 在**项目目录内建最小 `.venv`** 并 re-exec 进去（隔离优先、不污染用户全局环境）→ 首次运行预检依赖，缺失则 `pip install` 到该 venv → 启动 main.py 弹桌面窗口；普通用户双击即用，无需终端。**`.py` 双击默认用编辑器打开不会运行**，故用户入口统一是 `启动.bat`，`start.py` 仅作开发者 CLI。
    * `templates/shared/launcher.py` 是配置驱动的参考引擎（`launcher.json` 管差异，`gen_launchers.py` 统一分发），也可按铁律自行编写。examples 策略见 `examples/README.md` §启动器策略。
* **警告**：骨架用 bootstrap 脚本，逐文件 Write，禁单条巨命令。
* **产出物**：可双击 `启动.bat` 的完整骨架。
* **验收标准**：双击 `启动.bat` 自动建项目 venv 并装依赖启动（依赖装进项目内 venv，`use_venv=true`，不污染全局 Python）；`uv sync` 成功。

### ⑤ 编码

* **任务**：按 ② 的分层骨架与接口契约编码，**界面与业务一体实现**——服务端渲染下"界面"即路由函数返回的 HTML 片段（如 `views.order_detail(oid)` 同时是界面与业务出口）；按 ② 的页面结构清单与设计系统实现布局与组件；最小可运行版本先行（先跑通空壳确认技术栈兼容，再加业务）；`src/main.py` 保持为源代码模式的 pywebview + uvicorn 入口。**不制作独立纯界面原型文件**。
* **必读（前置）**：`references/05-coding/fasthtml/fasthtml-llms.txt`（官方 LLM 索引，自动同步；按链接抓取所需页面）；`references/05-coding/fasthtml/fasthtml-doc-sources.md`（文档源与刷新策略）；`references/05-coding/execution-and-env.md`（编码与执行规范：PowerShell 红线 / 编码铁律 / 命令超时 / 修改后验证纪律）；`references/05-coding/ft-handlers-typing.md`（参数绑定规则）；`references/05-coding/integration-patterns.md`（FastHTML 源代码运行与 pywebview 协同）。
* **必读（按需）**：
  * `references/05-coding/ui-design.md`（界面实现：布局模板、CSS 框架选型、交互位置标注、图标处理）
  * `references/05-coding/project-structure.md`（分层模块化标准结构：web/ + 业务域包 + db.py）
  * `references/05-coding/answerui/answerui-reference.md`（可选：AnswerUI 接入、兼容门槛、源代码资产与 pyskills 实时阅读）
  * `references/05-coding/fastlite/fastlite-llms.txt`（数据库操作时）
  * `references/05-coding/fh-pyinstrument/fh-pyinstrument-reference.md`（可选：慢请求/性能瓶颈时的 pyinstrument 诊断）
  * `references/05-coding/pywebview-shell.md`（pywebview 桌面壳：后端矩阵 / 窗口控制 / JS 桥接 / 对话框 / 菜单 / DOM / 拖拽 / 系统托盘）
  * `references/05-coding/fasthtml-fastapi.md`（FastAPI 集成）

* **铁律（编码）**：
  * **桌面源代码入口使用 `reload=False`**：`src/main.py` 通过 `uvicorn.run(app, reload=False)` 启动；热重载仅放在 `src/dev_main.py`
  * **源代码路径约定**：运行入口位于 `src/main.py`；静态资源相对 `src/` 定位，持久化数据写入项目根目录的 `data/`，不要引入冻结运行时路径判断。
  * **FastHTML 组件参数顺序**：位置参数（子元素）必须在关键字参数（HTML 属性）之前。`Div(H1("标题"), cls="box")` ✅；`Div(cls="box", H1("标题"))` ❌
  * **APIRouter 必须显式声明路径**：每个路由用 `@ar("/projects/{pid}")` 显式声明路径，禁止依赖自动路由生成（函数名下划线转连字符，与手写 href 不匹配，导致全站 404）
  * **URL 一律用 127.0.0.1**：`http://127.0.0.1:{PORT}`，禁止使用 `localhost`（某些环境 localhost 解析被拦截，导致页面加载失败或白屏）
  * **uvicorn 线程必须 daemon**：`threading.Thread(target=run_server, daemon=True)`，否则关闭窗口后进程不退出
  * **编码门禁（文件编码）**：`.py` 源码一律 UTF-8 无 BOM（PEP 3120），禁止 PowerShell `Set-Content` 写源码（会乱码）；`.ps1` 一律 UTF-8 with BOM + CRLF；禁止混合 CRLF/LF 行尾（详见 `references/05-coding/execution-and-env.md`）
  * **语法检查门禁（代码发布前必跑）**：写入任何 `.py` 文件后，立即做 `py_compile.compile()` 语法验证，连同模块导入测试 `python -c "from app import app"` 一起执行，**禁止跳过**
  * **Windows 控制台输出禁止 emoji**：源代码启动器使用 Windows 控制台（GBK 编码），emoji 可能显示乱码。用 `[OK]` / `[FAIL]` 替代 ✅ / ❌，用 `[INFO]` / `[WARN]` / `[ERROR]` 替代图标
  * **禁止单条 shell 命令批量造文件**：源码/配置/资源文件**逐文件 Write/Edit**，严禁 `cat <<'EOF' > file` 连写多文件
* **铁律（TDD，测试驱动开发）**：先写测试，再写代码；测试不是「事后验证」，而是「事前设计」。
  * **红-绿-重构循环**：🔴 写一个失败的测试 → 🟢 写最少量的代码让测试通过 → 🔵 优化结构（测试全绿前提下重构）→ 重复循环。
  * **核心原则**：测试先行 / 小步快跑 / 测试即文档 / 回归保障。
  * **落地**：新业务模块必须 test-first（Red-Green-Refactor），**禁止「先实现后补测」**；修 bug 走 **Prove-It**（先写复现测试 → 实现修复 → 测试通过 → 跑全量防回归）；pytest 管「逻辑对不对」，绝不写脆弱的 DOM/渲染单测（那是 `ui_window_verify.py` 的职责）；每次改动后跑全量 `uv run pytest` + HTML 审计，**非零即阻断**。详见 `references/07-quality-gate/Test/01-test-driven-development.md` 与 `references/07-quality-gate/Debug/01-debug-discipline.md`。
* **复用**：写业务代码前先查 `examples/`（认证 `web/account_auth.py`、HTMX 局部刷新、FastAPI 挂载等），能 copy-adapt 就不重写。
* **Web 安全（带登录/公网时必读）**：应用涉及登录、多用户或公网部署时，先读 `references/05-coding/security.md` 并按其工作流落实——OAuth `state` 防 CSRF / session 签名语义（签名不加密）/ `Beforeware` 鉴权 + `xtra()` 行级隔离防越权 / FT 自动转义与 `NotStr` 慎用 / 密钥环境变量外置；本地单用户工具至少遵守其 §6 输入转义与 §7 密钥管理。
* **产出物**：`src/app.py`（组装入口：fast_app + 模块注册 + 路由转发）+ `web/` 视图模块 + 业务域包 + `db.py` 数据层 + `tests/` 对应测试。
* **验收标准**：语法检查 + 导入测试 + 对应单元/集成测试存在且通过（Red-Green-Refactor，禁止先实现后补测）。

### ⑥ 界面完善与视觉质检

* **任务**：逐页打磨界面观感（布局、视觉层级、间距、对比度、状态反馈），完善交互细节；用机器视觉质检验证界面。**先编码后完善**——⑤ 产出可运行的界面+业务，本步骤负责把观感打磨到位。
* **必读**：`references/06-ui-polish.md`（完善流程 / 迭代日志 / 质检工具分工）；`references/05-coding/ui-design.md`（布局模板、设计质量评审）。
* **铁律（界面交付门禁）**：**必须用机器手段验证界面**：
  * `scripts/ui_audit.py`（反模式审计，纯 headless，13 条禁令 / AI Slop / a11y，**禁止跳过**；自动抓取 `<link rel=stylesheet>` 外部 CSS 纳入审计；可用 `--ignore-ban "禁令名/序号/子串"` 豁免已知误报）
  * `scripts/ui_window_verify.py`（pywebview 原生窗口视觉质检：DOM 断言+可选截图；无头截图自动回退 html2canvas；**HTML 结构验证通过 ≠ 界面没问题**；无 GUI 强制 HTML 结构验证）
  * `scripts/ui_automate.py`（UI 交互自动化：点击/输入/导航/断言，验证按钮/表单/状态切换等交互行为正确性）
  * `scripts/pywebview_capability_probe.py`（可选：pywebview 能力回归探针，真实开窗验证 DOM / drag-region / load_css / state；升级 pywebview 或换环境后用它复核，不是每次交付必跑的 UI 门禁）
  * 质检/自动化 **exit 1 即禁止发布**；纯主观审美不在机器范围，按需人工判断，但**不将人工截图作为验收手段**。
* **要点**：UI 行为变更须同步更新/新增测试；质检脚本详细用法见 `references/07-quality-gate/Test/04-ui-tools.md`；设计质量评审详见 `references/05-coding/ui-design.md` 审美取向方法论。
* **产出物**：完善后的界面 + 质检报告（ui_audit / ui_window_verify / ui_automate）。
* **验收标准**：机器视觉质检通过 + 反模式审计通过 + UI 交互自动化通过。

### ⑦ 质量门禁（源代码交付前必过，三阶段按序执行）

* **总入口**：`references/07-quality-gate/INDEX.md`（Check/Test/Debug 三层心智图）。
* **Check 层（静态关卡，不运行完整应用）**，入口 `references/07-quality-gate/Check/INDEX.md`：
  * `references/07-quality-gate/Check/01-static-code-checks.md`（语法/导入/Ruff/运行验证/UI 反模式检查）
  * `references/07-quality-gate/Check/02-ui-audit.md`（`ui_audit.py` 13 条禁令 / 产品 UI 检查 / AI Slop / a11y）
  * `references/07-quality-gate/Check/03-route-hygiene.md`（路由显式化 `check_routes.py` / 前端→后端链路 `check_routes_linkage.py`）
* **Test 层（动态验证，运行真实代码路径）**，入口 `references/07-quality-gate/Test/INDEX.md`：
  * `references/07-quality-gate/Test/01-test-driven-development.md`（TDD 核心）
  * `references/07-quality-gate/Test/02-e2e.md`（业务路径 E2E + 视觉 E2E）
  * `references/07-quality-gate/Test/03-smoke-and-delivery.md`（源代码启动冒烟 / 交付检查 / release_gate）
  * `references/07-quality-gate/Test/04-ui-tools.md`（`ui_audit` / `ui_headless_verify` / `ui_window_verify` / `ui_automate` 分工）
* **Debug 层（失败处理闭环，任何 Check/Test 失败后进入）**，入口 `references/07-quality-gate/Debug/INDEX.md`：`references/07-quality-gate/Debug/01-debug-discipline.md`（调试总纲 / Prove-It / Flaky / 干净复测）。
* **阶段一（持续验证，每次改代码后立即执行）**：
  * `py_compile` 语法检查 + `python -c "from app import app"` 导入测试（细则见 Check/01）
  * `uv run pytest` 单元/集成测试全绿（逻辑门禁，非零即阻断）
* **阶段二（全面验证，功能开发完成后执行）**：
  * **用 `启动.bat` 启动应用**，自测正常+异常路径
  * UI 反模式检查（`scripts/ui_audit.py`，纯 headless，禁止跳过；反模式规则详见 Check/02）
  * 机器视觉质检（`scripts/ui_window_verify.py`：DOM 断言+可选截图；HTML 结构验证通过≠界面没问题；无 GUI 强制 HTML 结构验证）
  * UI 交互自动化（`scripts/ui_automate.py`：点击/输入/导航/断言，验证交互行为正确性）
  * 测试夹具 schema 对齐：新增测试须用 `scripts/fixture_schema_helper.py` 校验 insert 键全部存在于真实 db 列（见 `docs/troubleshooting.md` 第五章）
* **阶段三（源码交付门禁，开发完成后执行一次）**：
  * 前端→后端路由链路校验（`scripts/check_routes_linkage.py`：捕获前端引用但后端未注册的路由，防运行时 404。exit 1 = 阻断发布；规则详见 Check/03）
  * 统一发布门禁（`scripts/release_gate.py`：串联 pytest → check_routes → check_routes_linkage → UI 视觉质检 → verify_imports → check_refs，全绿才放行）
  * 源代码冒烟检查（从 `启动.bat` 启动，确认 HTTP 200、pywebview 窗口可用、后台业务健康端点可达；详见 `references/07-quality-gate/Test/03-smoke-and-delivery.md`）
* **铁律（测试驱动门禁，逻辑层，必须）**：新业务模块必须 test-first（Red-Green-Refactor），**禁止「先实现后补测」**；bug 修复必须 Prove-It（先写复现测试）；**每次改动后跑全量 `uv run pytest` + HTML 审计，非零即阻断**。pytest 管「逻辑对不对」，绝不写脆弱的 DOM/渲染单测（那是 `ui_window_verify.py` 的职责）。
* **警告（核心节流点）**：所有质量检查都针对从 `启动.bat` 启动的源代码应用；不得把可构建冻结产物当作验证结果。
* **放行判据**：pytest 全绿 + 机器视觉质检通过 + 路由链路校验通过 + 主流程走通 + 源代码启动无报错。
* **产出物**：pytest 报告 + 审计报告 + 质检报告 + 路由链路报告。
* **验收标准**：三个阶段全通过（持续验证 pytest 全绿 → 全面验证机器视觉质检通过 + 主流程走通 → 预发布门禁路由链路校验 + 冒烟通过）。

### ⑧ 源代码启动

* **任务**：用项目内的一键启动器运行并检查源代码应用；此步骤不生成冻结产物。
* **必读**：`references/04-project-init.md`（`启动.bat` + `launcher.py` + `launcher.json` 规则）；`references/05-coding/integration-patterns.md`（源代码运行时序）；`references/07-quality-gate/Test/03-smoke-and-delivery.md`（源代码冒烟检查）。
* **执行**：优先从项目目录双击 `启动.bat`。启动器使用 Python 3.11+，按 `launcher.json` 的 `use_venv=true` 创建或复用项目 `.venv`，并按 `requirements.txt` 检查和安装运行时依赖。需要无头 HTTP 服务时使用 `启动.bat server`；需要热重载时使用 `src/dev_main.py`。
* **铁律（源代码运行）**：
  * 保留控制台输出与启动诊断日志，避免把依赖安装或服务输出完全重定向。
  * 服务只绑定 `127.0.0.1`，`uvicorn` 源代码入口使用 `reload=False`；开发热重载只由 `dev_main.py` 提供。
  * 静态资源与数据使用源项目目录；应用数据写入项目 `data/`，不引入冻结目录判断。
  * 有后台业务服务时，启动检查需确认其健康端点可达，不能只确认首页返回 200。
* **产出物**：可用的源代码项目、启动器及源代码运行检查记录。
* **验收标准**：双击 `启动.bat` 能创建或复用项目 venv、安装缺少的依赖、启动 pywebview 窗口；关闭窗口后进程退出。
* 本技能的交付边界是源代码项目与一键启动脚本；需要冻结产物时，明确告知用户这不在本技能范围内，不要在本技能内代行构建。

### ⑨ 交付

* **任务**：填写交付清单 → 说明产物位置、用法、退出方式 → 交付确认。
* **必读**：`references/09-delivery.md`（交付清单要点 / 双用途 README / 验收）；`docs/delivery-checklist.md`（交付清单）；`docs/glossary.md`（术语）。
* **要点**：交付清单须含源代码运行证据（pytest 全绿 + `启动.bat` 启动结果 + 机器视觉质检通过 `ui_window_verify.py`），供用户验收参考；README 必须同时服务用户（说明书）与 LLM（克隆说明书）两类读者。
* **产出物**：已填写的源代码项目交付清单 + 双用途 README（用户说明书 + LLM 克隆说明书）。
* **验收标准**：用户双击 `启动.bat` 即可创建项目 venv 并启动源代码应用；README 可对照克隆出同等应用。
* **备选交付形态**：本技能默认交付源代码桌面项目与一键启动器。另有两种独立专题，按用户需求选择；它们不使用桌面源代码启动器的质量门禁：
  * 用户要"一个离线 `.html`、可转发"（纯展示/内容固定、无需 Python 后端）→ `references/single-file-html-export.md`（选型判据 + 实测有效的导出配方 + 离线四铁律）。
  * 用户要"部署到公网、零配置、免运维"（多人访问、无本地持久盘前提）→ `references/vercel-cloud-deploy.md`（Vercel 云部署工作流 + 会话密钥/外部存储/CDN 脚本等约束 + 官方资源）。
