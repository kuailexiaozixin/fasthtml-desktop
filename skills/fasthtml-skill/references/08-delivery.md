# 项目交付

> 对应工作流 ⑨ 交付。本技能默认交付「源代码项目 + 一键启动脚本」；按用户需求另有三种备选形态：离线单文件 HTML、Vercel 云部署、Windows EXE 安装包。本文件把四种交付形态及其全部细节收拢到一处；技能内各处只做导航引用，不在此文件外重复阐述。

## 交付形态选型

| 维度 | 源代码 + 一键启动（默认，第一形态） | 单文件 HTML（备选） | Vercel 云部署（备选） | EXE 安装包（备选） |
| --- | --- | --- | --- | --- |
| 交付物 | FastHTML 项目 + `启动.bat` 启动器 | 一个 `.html` | 一个线上 URL | 一个 Windows 安装包（.exe） |
| 运行位置 | 用户本机 HTTP 服务 | 用户本机浏览器 | Vercel Serverless Function | 目标机（无需 Python） |
| 服务器 | 项目 venv 中的 uvicorn | 无（预渲染） | Vercel 托管运行时（远程） | 内嵌 uvicorn + Python |
| 持久存储 | 本地 SQLite/文件 | 无 | 无本地持久盘，需外部 DB/Redis | 安装目录旁（装到只读目录时改 `%APPDATA%） |
| 会话 | 本地 cookie + `.sesskey` 文件 | 无 | 环境变量注入的稳定密钥 | 本地 cookie + 稳定密钥 |
| 长连接 | 本地 WS 常驻 | 无 | WS 受函数时长限制 | 本地 WS 常驻 |
| 适合 | 内部业务系统、本地 Web 应用 | 展示型、离线转发 | 公网服务、多人访问、免运维 | 要给不懂 Python 的用户双击安装 |
| 启动器/安装器 | 一键 `启动.bat` | 无 | 无 | Inno Setup 安装包 |

**判据**：业务需要 Python 后端、用户在有 Python 的机器上跑 → 第一形态；纯展示、要离线单文件转发 → 单文件 HTML；要公网可达、多人并发、免运维 → Vercel；要脱离 Python 环境、给普通用户双击安装 → EXE 安装包。云部署不适合依赖本地 SQLite、长驻 WebSocket 或写项目目录的应用。

---

## 第一形态：源代码 + 一键启动脚本（默认）

> 这是本技能的默认交付形态。交付物是一份可由用户双击启动的 FastHTML 源代码项目。**关于一键启动脚本的全部规则集中在本节**——技能内其他文件（SKILL.md、`04-project-init.md`、`docs/` 各文件、README.md）只做导航引用，不再重复阐述。

### 交付物构成

每个 Web 项目必备：`启动.bat`（一键双击启动器）+ `launcher.py`（一键启动决策层，双击后端的唯一逻辑源）+ `launcher.json`（启动配置）+ `requirements.txt`（装依赖用）+ 双用途 `README.md` + `.gitignore` + `.env.example`。骨架由 `scripts/bootstrap_project.sh`（或 `.ps1`）生成，禁止从零手写 `pyproject.toml`。

### 一键启动器铁律（场景分叉，最高优先级）

**开发工作流（真实项目）** 与 **examples（演示语料）** 是两个目的相反的场景——环境策略、依赖策略、可接受副作用全部相反，只在「用户双击 `启动.bat` 就能跑」上相同。**禁止把两个场景的启动器互相套用**（尤其禁止把开发工作流的重型可写启动器搬进 examples）。

**通用规则（两个场景都遵守）**：

1. **`启动.bat` 是唯一标准用户入口**：用户双击即可启动，无需终端、无需手动装环境。`.py` 双击默认用编辑器打开、不会运行，故用户入口统一是 `启动.bat`；`start.py` / `dev_main.py` 仅作开发者 CLI。每个 Web 项目都必须随附 `启动.bat`，缺失即补全。
2. **GBK/ANSI 编码 + CRLF 行尾，严禁 UTF-8/LF**：`cmd.exe` 按系统 ANSI 编码（中文 Windows 即 CP936）读取 `.bat`，且只认 `
\n` 行尾。写成 UTF-8（尤其无 BOM）或 LF 会导致「双击闪退/满屏乱码」且不生成 `启动诊断.log`。模板与 bootstrap 生成时均显式按 GBK 读写并规范化为 CRLF。
3. **bat 只派发，Python 做决策**：`启动.bat` 只做三件事——`cd` 到目录、确认 PATH 有 `python`、交权给同目录 `launcher.py`（目标 ≤8 行）。严禁在 batch 里写依赖预检/安装、注册表查询、日志取证等决策逻辑（batch 无异常处理、无数据结构、`errorlevel` 在括号块内语义诡异、中文强依赖 GBK）。`launcher.py` 用 `sys.executable` 天然消除解释器二义性。
   - **可选：无控制台静默派发（实测 Windows）**：若应用面向「不弹控制台、不干扰用户前台任务」的场景，派发阶段直接选定无控制台解释器——优先 `.venv\Scripts\pythonw.exe`，否则 `pythonw`——并用 `start "" /B` 后台交权给 `launcher.py`；仍不在 bat 内做依赖/安装决策；关键是**优先选中 `.venv\Scripts\pythonw.exe`**，使 `use_venv=true` 时 `sys.prefix` 已在项目 venv 内，`ensure_venv` 直接返回、不触发向控制台版 `python.exe` 的重入；若 venv 尚不存在而由系统 `pythonw` 派发，自定义启动器在切解释器重入时也须使用对应 `pythonw.exe` 路径。文件仍按铁律 2 以 GBK+CRLF 保存（纯 ASCII 天然兼容）；需保留启动诊断日志时由 `launcher.py` 的 tee 双写负责，不回退到全量重定向。
4. **启动器统一真源（推荐，非强制）**：`templates/shared/launcher.py` 是无状态参考引擎，项目差异放同目录 `launcher.json`（键：`app_name`/`entry`/`use_venv`/`isolated_venv`/`bundled_venv`/`auto_install`/`side_processes`/`install_note`/`startup_note`）。用 `scripts/gen_launchers.py` 把「引擎副本 + JSON + bat」三件零风险操作分发，避免逐个手改；改逻辑只改共享引擎再跑 gen。**但这是推荐做法**——若某示例需求独特，完全可自写符合铁律的启动器，形态不限。
5. **切解释器重入禁止 `os.execv`**（Windows 路径含空格必炸）：凡需切解释器重执行自身（`use_venv` 进项目 `.venv`、`isolated_venv` 进外置环境），必须用 `subprocess.call([...]) + sys.exit(rc)`。`execv` 用空格拼 argv 且不加引号，路径含空格（实测 `...\WPS 灵犀\...`）会静默失败；`subprocess` 走 `list2cmdline` 会正确加引号。重入时给子进程传 `FD_REEXEC=1`，让其以追加模式续写同一份 `启动诊断.log`，否则会截断父进程记录。
6. **依赖预检必须解析 `requirements.txt`，禁止写死子集**：逐条读取并 `importlib.util.find_spec()` 检查，禁止手写模块名常量。写死子集会产生假阳性放行（预检通过→跳过安装→应用在真正缺失的包上崩溃；实测有示例缺 `fastapi`/`requests` 在导入期崩溃）。包名与 import 名不一致需维护映射（`python-fasthtml→fasthtml`、`python-dotenv→dotenv`、`Pillow→PIL`）。无 `requirements.txt` 必须先补齐。
7. **禁止全量重定向输出**：严禁 `"%PY%" "%ENTRY%" > "%LOG%" 2>&1` 把全部输出吞进文件——pip 安装数分钟界面静默，用户无法判断卡死还是在工作。实时可观测性的诊断价值高于事后取证；需留档用 tee 式双写。
8. **README 双用途**：既是用户使用说明书（怎么装/启动/退出），又是 LLM 克隆说明书（目录树/入口/依赖/运行维护要点，可对照克隆出一模一样的应用）。缺失即补全。

**开发工作流（§A 真实项目）**：环境策略=隔离优先。① `use_venv: true`——`启动.bat` 经 `launcher.py` 在**项目目录内**创建或复用 `.venv`，依赖装进该 venv，不污染用户全局 `site-packages`；② 运行时业务依赖用 `uv add` 写入 `pyproject.toml`，用 `uv.lock` + `uv sync` 复现；③ 可写 `启动诊断.log` 做完整取证，但必须 tee 双写保证控制台实时可见；④ 从 `启动.bat` 反复验证源代码应用，通过后进入交付。

**examples（§B 演示语料）**：环境策略=副作用最小优先，对宿主机影响近似只读。其具体策略（复用全局环境、禁止 `.venv`、禁止写死路径、版本互斥、`ISOLATED_VENV`/`BUNDLED_VENV`、禁止降级用户已装包、验证门禁）**不在本文件展开**，见 `examples/README.md` §启动器策略（examples 专属）——与 §A 正好相反，不可混用。

### 共享 venv vs 项目 venv 判定表

`sync_upstream.py --ensure` 维护的 `examples/.venv`（共享 venv）与开发工作流 `launcher.json` 的 `use_venv=true`（项目 `.venv`）是两套并存环境，按用途选择，禁止混用：

| 判定维度 | 共享 venv（`examples/.venv`） | 项目 venv（`<项目>/.venv`） |
| --- | --- | --- |
| 适用场景 | `.venv` 演示语料、跑上游示例、只读验证 | §A 真实开发项目、交付给用户的源代码应用 |
| 谁创建/维护 | `scripts/sync_upstream.py --ensure` 建共享 venv 并做依赖预检 | `启动.bat` → `launcher.py` 按 `launcher.json` 建/复用 |
| 依赖来源 | 示例集合的公共依赖（`manifest.json` 管理文件集） | 项目自己的 `requirements.txt` / `pyproject.toml` + `uv.lock` |
| 副作用边界 | 近似只读，尽量不污染宿主机 | 项目目录内可写，不污染全局 `site-packages` |
| 是否可套用对方启动器 | 禁止把开发工作流重型可写启动器搬进 examples | 禁止把 examples 的轻薄启动器搬进真实项目 |

幂等复核口径：`sync_upstream.py --ensure` 按 `manifest.json` 校验文件集与 blob SHA，重复执行不改写已存在的用户脚本；环境是否变化以依赖锁文件/哈希为准，不写死依赖版本号计数。

### `use_venv=true` 的启动链路

启动器在项目目录建最小 `.venv` 并 re-exec 进去 → 首次运行按 `requirements.txt` 逐条预检依赖，缺失则 `pip install` 到该 venv（不污染全局）→ 启动 `src/main.py` 提供本地 HTTP 服务（`uvicorn.run(app, reload=False)`，绑定 `127.0.0.1`；热重载仅由 `src/dev_main.py` 提供）→ Ctrl+C 或服务停止后进程退出。普通用户双击即用，无需终端。

### 极简加启动器的方法论

铁律是硬的，创建过程可以很轻：① 当前 examples 缺脚本时由 `scripts/sync_upstream.py --ensure` 的 `gen_bats()` 补齐简化 `.bat` 并调用共享环境依赖预检，已有脚本保留（`gen_launchers.py` 的 `CONFIGS` 是旧 01–20 清单，禁止用于当前 examples）；② 新建项目跑 `bootstrap_project.ps1` 生成源代码蓝图，脚手架生成的 `launcher.json` 默认用项目内 `.venv`；③ 需求特殊到共享引擎难覆盖时按铁律自写一个 `launcher.py` + 薄 `启动.bat` + `launcher.json`。核心：**铁律是硬的，模板是软的**。

### 交付清单（标准交付记录）

填写下面这份清单作为交付记录（每交付一个源代码项目填写一份，可在交付说明中引用）：

| 项目 | 内容 |
| --- | --- |
| 项目名称 | |
| 版本 | |
| 交付日期 | |
| 开发与验证环境 | Python / 操作系统 |

| 项目 | 路径/值 |
| --- | --- |
| 项目目录 | |
| 一键启动入口 | `启动.bat` |
| 启动决策层与配置 | `launcher.py` / `launcher.json` |
| 运行依赖 | `requirements.txt` / `pyproject.toml` |
| 数据目录 | `data/` |
| 日志 | `启动诊断.log` / 应用日志目录 |
| 本地配置 | `.env.example`（真实密钥不应交付在文件中） |

使用方式：Python 3.11+；首次启动双击 `启动.bat`，在项目 `.venv` 中安装缺少的依赖；运行环境为 Python 3.11+ 与浏览器；仅服务模式用 `启动.bat server`；按 `Ctrl+C` 或停止服务退出。

源代码运行检查（逐项勾选）：

- [ ] 项目虚拟环境创建或复用成功，依赖预检通过。
- [ ] 健康端点返回成功。
- [ ] 至少一条主要业务路径成功。
- [ ] 异常输入给出清晰反馈。
- [ ] 浏览器访问服务页面渲染正常。
- [ ] 关闭应用后服务退出、端口释放。
- [ ] README、运行依赖和已知限制已更新。

已知限制表（限制项 / 描述 / 后续安排），无限制时留空并注明无。

- [ ] 清单与实际项目内容一致。
- [ ] 用户入口与首次运行步骤说明清楚。
- [ ] 未填写未经验证的测试或运行结果。

### 验收标准

双击 `启动.bat` 能在 Python 3.11+ 环境完成首次依赖准备并启动本地 Web 应用；主要业务路径与健康端点正常，服务停止后进程退出；README、依赖清单与交付记录准确。
---

## 单文件 HTML 导出（备选交付形态）

> 本技能默认交付是 FastHTML 源代码 Web 项目，由项目内一键启动器运行本地 HTTP 服务。本节是**独立专题**：当用户明确要"一个 `.html`、双击即用、可离线转发"时，走这里的路线；它采用静态浏览器页面，不需要 Python 服务。

### 何时用、何时不用

本技能的源代码 Web 项目隐含前提是**业务确实需要 Python 后端**。开工前先按交互性质选型，避免"杀鸡用牛刀"：

| 维度 | 单文件 HTML（预渲染 + 内联 JS，本节路线） | 源代码 Web 项目（技能默认路线） |
|------|------------------------------------------|-------------------------------|
| 交付物 | 一个 `.html` | FastHTML 项目与一键启动器（本地 HTTP 服务） |
| 运行依赖 | 只要浏览器 | 项目 Python 环境与本地浏览器 |
| 服务器 | 无（预渲染片段 + data 属性 + 少量 JS） | 本地 uvicorn HTTP 服务 |
| 交互能力 | 受限于预渲染内容，纯前端 | 完整服务端能力，每次交互可查库/算逻辑 |
| 适合 | 图表/文档/展示型、内容固定、要离线转发 | 业务系统、要后端逻辑/状态、要本地 Web 体验 |
| 内容膨胀 | 预渲染详情越多文件越大 | 不受此限（数据留在服务端） |

**判据**：需要服务器调用、有 Python 后端在干活（查库、状态、服务端逻辑）→ 用默认源代码 Web 项目；纯点击驱动、要离线单文件转发、内容固定 → 单文件 HTML 更合适。一篇图卡、一份可点详情的交互文档属于后者；一个带数据库和状态机的业务系统属于前者。

### 导出配方（实测有效、通用）

FastHTML **没有内置的单文件导出函数**。下面这套方案已在本机**实测跑通**（FastHTML 0.15.2 + 本地 Edge 真机点击验证），且**对任意 FastHTML 应用通用**——核心是**不手工拼组件**，而是让 FastHTML 自己渲染，再把结果静态化：

1. **爬取真实渲染**：用 Starlette `TestClient` 请求每个路由，拿到 FastHTML 真实产出的整页 HTML（普通请求）和片段 HTML（带 `HX-Request: true` 头）。
2. **抽取交互目标**：正则扫出页面里所有 `hx-get` / `hx-post` 的 URL，逐个按片段请求渲染，存成 `{url: html}` 字典。
3. **剥离外部依赖**：删掉 CDN `<script src="https://...">` 和 `<link href="https://...">`（FastHTML 默认注入 htmx/fasthtml.js/surreal/css-scope-inline 四个 CDN 脚本，0.15.x 实测确认）。
4. **内嵌片段 + 通用拦截器**：把字典作为 `<script type="application/json">` 内嵌，注入一段原生 JS：委托监听 click，命中 `[hx-get]/[hx-post]` 元素时按其 `hx-target` 把对应片段 `outerHTML` 换入。从此不依赖 HTMX、不依赖服务器。
5. **严守离线**：遵守下方"离线自包含四铁律"。

#### 通用导出器（可直接复用）

```python
# export_single_file.py —— 对任意 FastHTML app 通用
import re, json, sys
from urllib.parse import urlparse
from starlette.testclient import TestClient

def crawl(app, start="/"):
    """爬整页 + 所有 hx-get/hx-post 片段，均取 FastHTML 真实渲染结果。"""
    c = TestClient(app); seen=set(); pages={}; frags={}; q=[start]
    while q:
        url = q.pop(0)
        if url in seen: continue
        seen.add(url)
        r = c.get(url)
        if r.status_code != 200: continue
        pages[url] = r.text
        for m in re.finditer(r'hx-(?:get|post)="([^"]+)"', r.text):
            t = m.group(1)
            if t.startswith("/") and t not in frags:
                rf = c.get(t, headers={"HX-Request": "true"})
                if rf.status_code == 200: frags[t] = rf.text
    return pages, frags

def strip_external(doc):
    """去掉所有 CDN script/link 与 canonical，CSS/字体须已内联。"""
    doc = re.sub(r'<script[^>]*src="https?://[^"]*"[^>]*>\s*</script>', '', doc)
    doc = re.sub(r'<link[^>]*href="https?://[^"]*"[^>]*>', '', doc)
    return doc

def build_interceptor(frags):
    store = json.dumps(frags, ensure_ascii=False)
    return f"""<script id="sf-frags" type="application/json">{store}</script>
<script>
(function(){{
  var store = JSON.parse(document.getElementById('sf-frags').textContent);
  document.addEventListener('click', function(e){{
    var el = e.target.closest('[hx-get],[hx-post]');
    if(!el) return;
    var url = el.getAttribute('hx-get') || el.getAttribute('hx-post');
    url = url.split('?')[0];
    if(!(url in store)) return;
    e.preventDefault();
    var target = el.getAttribute('hx-target');
    var node = target ? document.querySelector(target) : el;
    if(node) node.outerHTML = store[url];
  }});
}})();
</script>"""

def export(app, start, out):
    pages, frags = crawl(app, start)
    doc = strip_external(pages[start])
    doc = doc.replace("</body>", build_interceptor(frags) + "\n</body>")
    open(out, "w", encoding="utf-8").write(doc)
    return out

# main.py 里用一个开关切换：
#   if "--export" in sys.argv: export(app, "/", "dist/app.html")
#   else: serve()
```

#### 实测证据（本机，2026-12-12）

- **环境**：FastHTML 0.15.2 / fastcore 2.3.19 / Starlette 1.10.0；浏览器为本地已装 Edge（隔离实例，未下载任何浏览器）。
- **交互回路**：加载导出文件 → 初始文本正确 → 点击按钮 A → 片段 HTML（含 `<b>` 子节点）正确换入且未被转义 → 点击按钮 B → 再次正确换入，全程无 console error。
- **通用性**：换成 `hx-post`、多 `hx-target`、不同片段结构的另一个应用，爬取/抽取/渲染同样全部通过——证明方案不依赖具体组件写法。
- **离线**：导出文件不含任何 `src="https://..."` / `href="https://..."` 外部引用。

#### 两个实测坑

- **富文本片段须用 `NotStr`**：`P("AAA <b>x</b>")` 会把 `<b>` 当文本转义成 `&lt;b&gt;`（FastHTML 的正确行为）；要让片段含真实 HTML 标签，写 `P(NotStr("AAA <b>x</b>"))`。
- **带查询串的 URL**：片段字典的 key 是 `urlparse(url).path`，拦截器里也应 `url.split('?')[0]` 后再查表，否则带参 `hx-get` 匹配不上。

> **内容膨胀提醒**：每个片段都被预渲染进文件，文件随内容量增长。内容很多时改为内嵌**数据 JSON**、在浏览器里用 JS 渲染，比预渲染整段 HTML 更省体积。

### 离线自包含四铁律

一个 HTML 要"换台机器、断网也长得一模一样"，必须从一开始就杜绝外部依赖：

1. **CSS 内嵌**，不用 `<link>` 从网络加载。
2. **不引外部字体**（webfont / CDN 字体）。
3. 用 `pico=False` 关掉 FastHTML 默认样式表——否则它会注入一个网络 CSS（本技能默认就关闭 Pico，见 `05-coding/ui-design.md`）。
4. 字体用**系统字体栈**兜底，保证跨机一致。

**任何 `https://` 依赖都会让离线破功，字体是最容易被忽略的那个。**

**字体本地化警句**：要辨识度又不能引外部字体时，用 `@font-face` 把自定义字体**本地化**（字体文件用 base64 内嵌或随文件同目录分发），绝不留 CDN 字体链接。字体角色的设计约定见 `05-coding/ui-design.md`。

### 与技能主线的关系

- 本路线**不经过** uvicorn，也不产出可执行应用；它是选型边界里的独立备选。
- 单文件产物属于"静态 HTML"，技能主线的 HTML 结构审计针对运行中的本地 HTTP 服务——两者验证手段不同。导出的单文件直接在浏览器里打开验证即可。
- 本路线与 SKILL.md 中"服务端渲染约束、禁用静态 HTML 入口工具"的铁律并不矛盾：那条铁律针对的是**默认源代码 Web 项目**的质检方式；单文件是用户明确选择的另一形态，不套用源码项目的质检流程。

### 来源与适用边界

思路最初整理自 Michael Blaess 的实战博客《A web interface without a JavaScript project? FastHTML in the Python stack》（2026-07-31，基于 FastHTML 0.14.13），作者在一个"时间轴 + 可点详情卡 + 切换"的交互文档上实践过、但未公开完整源码。本节的"渲染爬取 + 通用拦截器"方案是**重新设计并在本机实测验证**的实现（FastHTML 0.15.2），比原文的纯手工 `to_xml()` 配方更通用——无需为每个组件手写导出逻辑，新增交互只要带 `hx-get`/`hx-post` 就会被自动爬取。


---

## Vercel 云部署（备选交付形态）

> 本技能默认交付是 FastHTML 源代码 Web 项目，由项目内一键启动器运行本地 HTTP 服务。本节是**独立专题**：当用户明确要"把 FastHTML 应用部署到公网、零配置、免运维"时，走这里的路线。它采用远程无状态运行时，与本地源代码项目有不同的部署前提。

### 何时用、何时不用

源代码项目与单文件 HTML 都假设"跑在用户本机"；Vercel 云部署则把应用跑在**无状态的 Serverless Function 集群**上，前提是"需要公网可达、且不依赖本地持久盘/长连接"。三种形态按需求选型，避免混用：

| 维度 | 源代码 Web 项目（技能默认） | 单文件 HTML（本文 §单文件 HTML 导出） | Vercel 云部署（本节） |
|------|---------------------------|------------------------------------------|------------------------|
| 交付物 | FastHTML 项目与一键启动器 | 一个 `.html` | 一个线上 URL |
| 运行位置 | 用户本机 HTTP 服务 | 用户本机浏览器 | Vercel Serverless Function |
| 服务器 | 项目 venv 中的 uvicorn（本地） | 无（预渲染） | Vercel 托管运行时（远程） |
| 持久存储 | 本地 SQLite/文件 | 无 | **无本地持久盘**，需外部数据库/Redis |
| 会话 | 本地 cookie + `.sesskey` 文件 | 无 | 环境变量注入的稳定密钥 |
| 长连接 | 本地 WS 常驻 | 无 | WS 受函数时长限制 |
| 适合 | 内部业务系统、本地 Web 应用 | 展示型、离线转发 | 公网服务、多人访问、免运维 |

**判据**：需要公网可达、多人并发访问、不想管服务器 → Vercel；需要本地数据/本地访问 → 源代码 Web 项目；纯展示且要单文件转发 → 单文件 HTML。云部署**不适合**依赖本地 SQLite 文件、长驻 WebSocket 或写项目目录的应用，除非改造为外部存储。

### 部署工作流（官方推荐路径）

1. **准备入口**：Vercel 加载顶层 `app` 对象（**不经过 `serve()`**）。支持入口文件 `app.py` / `index.py` / `server.py` / `main.py` / `wsgi.py` / `asgi.py`，含 `src/` 或 `app/` 下的位置；自定义入口在 `pyproject.toml` 设 `tool.vercel.entrypoint = "pkg.web:app"`。
2. **注入会话密钥**：`fast_app(secret_key=os.environ["SESSKEY"])`，在导入应用**之前**设好 `SESSKEY`。Functions 运行时不能写项目目录，省略密钥时 `.sesskey` 自动生成会失败；同一部署环境的所有实例必须共用一把 key 才能读同一份签名会话。缺失即让启动失败（fail-fast）。
3. **外置持久数据**：Functions 文件系统只读，`/tmp` 仅约 500MB 临时空间且不跨实例共享。用外部数据库，或 Vercel Marketplace 的托管 Redis/Postgres；不要依赖 Fastlite 的本地 SQLite 文件存持久化数据。
4. **部署**：`pip install -r requirements.txt` 本地验证 → `vercel --prod`，或连 Git 仓库 `git push` 触发部署。零配置模板见下方"官方资源"。
5. **升级回归**：pin 依赖版本（FastHTML 仍在 0.x、发版频繁），升级后依次回归**整页响应、HTMX 片段、表单解析**再部署。

### 关键约束与坑（官方文档实证）

- **会话密钥只读环境**：`secret_key` 是不可加密的签名（防篡改不防查看）；Function 不能写项目目录 → 必须由环境变量提供稳定的 `SESSKEY` 会话密钥。
- **数据库不是本地文件**：实例不共享本地 DB，`/tmp` 临时；Answer.AI 的 `todos-vercel` 样例用 tinyredis + Vercel KV 演示外部 Redis 存储，但其会话密钥有硬编码 fallback，生产必须换成必填 `SESSKEY` 环境变量。
- **CDN 脚本与 CSP**：默认 headers 从 jsDelivr 加载 HTMX / fasthtml.js / **surreal** / css-scope-inline；CSP 拦截 HTMX 则交互失效。自托管做法：本地放脚本 + `default_hdrs=False` 关默认头 + 手动 `Script(src=...)` 补齐所需文件（关了默认头就必须自己补齐，否则什么都加载不到）。
- **WebSocket 有期限**：经 Starlette 支持，`fast_app(exts=["ws"])` 加载 HTMX WS 扩展；连接达到函数时长上限会断开，扩展会自动重连。
- **复杂前端交互的边界**：HTMX 每次交互等服务器响应，网络不可用时无法即时本地行为（拖拽/绘图/乐观更新/离线）→ 这类场景需 JS + 浏览器端状态，或 out-of-band swap 更新多区域。
- **包体积与运行时**：Python runtime 2024-11-29 GA；标准 Function 包上限 5GB。
- **HTMX 版本**：0.14.x 默认 HTMX 2.0.7，`htmx4=True` 选 4.0.0；切换版本前测试扩展与行为差异。

### 官方资源与样例

- **零配置模板**：`github.com/vercel/vercel/tree/main/examples/fasthtml`（`main.py` + `requirements.txt` + `public/`）；另有 `github.com/vercel/examples/tree/main/framework-boilerplates/fasthtml`;一键部署 `vercel init fasthtml` 或模板页 Deploy 按钮。
- **在线 Demo**：`fasthtml-template.vercel.app`。
- **真实部署样例**：`github.com/AnswerDotAI/todos-vercel`——用 `tinyredis`（AnswerDotAI 极简 Redis API）作持久层，`requirements.txt` 仅 `python-fasthtml` + `tinyredis>0.0.1`；依赖环境变量 `VERCEL_KV_URL` 与 `SESSKEY`。
- **官方深度文章**：`vercel.com/i/fasthtml`（2026-10-05，生产部署全指南）；官宣 `vercel.com/changelog/fasthtml-htmx-python-vercel`（2024-07-29）。
- **框架理念**：`answer.ai/posts/2024-08-03-fasthtml.html`（Jeremy Howard，FastHTML 发布文：6 行起步、内置 Auth/DB/缓存/样式且可替换扩展，一键部署 Railway/Vercel/HuggingFace 或任意 VPS）。

### 与技能主线的关系

- 本文是独立的云部署路线，不改变技能默认的源代码 Web 项目工作流；用到时按本文部署步骤操作。
- 文中多处印证技能已有结论：FT 组件语义、`@rt`/参数绑定/片段返回、`pico=False` 关默认样式、CDN 走 jsDelivr、`surreal` 随默认头注入、版本 pinning——这些在 `05-coding/` 各专题已有，不在此重复。需要冻结产物时用下方第四种交付形态。
- 文档站 `fastht.ml/docs/llms.txt` 是技能 `fasthtml-llms.txt` 的同一个上游源，保持官方同步即可，不在本地改写。

### 来源与适用边界

整理自 Vercel 官方文章/模板/changelog、Answer.AI 发布文、`todos-vercel`/`tinyredis`/`fastsql`/`MonsterUI` 仓库 README，均为公开一手资料（深度研究于 2026-12-12）。代码形态已本地模拟验证（2026-12-13，D:\Python + fasthtml 0.15.2：顶层 `app` ASGI 直调、整页/HTMX 片段/表单解析、签名会话跨请求往返、`SESSKEY` 注入与缺失 fail-fast、只读目录 import 不写 `.sesskey`，共 10 项全过）；真实 Vercel 部署仍待账号验证（无 Vercel 账号/部署环境，Function 只读文件系统、预览/生产 URL、CDN/CSP 头实际拦截情况未经云端实测），步骤以官方文档为准；若要在技能中实际采用，需在有 Vercel 环境的机器上按「部署工作流」完成预览部署与冒烟验证。


---

## EXE 安装包交付（备选，第四形态）

> 当用户要"脱离 Python 环境、给不懂 Python 的用户双击安装"FastHTML 应用时走这里。本章把 FastHTML 专属要点收拢到一处。本节自含打包要点（模式选择、hook、路径、冒烟、安装包），只讲 FastHTML 特异部分。套 pywebview 原生窗口是本形态的可选叠加层（见下「FastHTML 专属：套 pywebview 原生窗口」子节），不套则按本节无窗口流程交付，通用原理按 [PyInstaller 官方文档](https://pyinstaller.org/en/stable/)（模式取舍 [onefile/onedir](https://pyinstaller.org/en/stable/usage.html#onefile-and-onedir)、[spec](https://pyinstaller.org/en/stable/spec-files.html)、[hook](https://pyinstaller.org/en/stable/hooks.html)、[运行时路径](https://pyinstaller.org/en/stable/runtime-information.html)）与 [Inno Setup 官方文档](https://jrsoftware.org/ishelp/) 取舍。

### 何时用、何时不用

FastHTML 是**纯 SSR 框架、无静态资源目录**，打包时不需要收集前端 assets（有 `assets/` 才加）。适合：给不懂 Python 的用户交付一个双击安装的 Windows 桌面应用，且应用逻辑确实需要 Python 后端。不适合：纯展示（用第一/单文件形态即可）、需要频繁热更新业务代码（EXE 每次要重打包）、公网多人访问（用 Vercel）。

### FastHTML 专属：套 pywebview 原生窗口（可选叠加）

> 套壳只改「入口怎么开窗」，不改 FastHTML 应用本身：同一个 `app` 对象、同一条 uvicorn 服务链，只是窗口模式下由 pywebview 窗口加载 `http://127.0.0.1:<port>`，替代用户手动开浏览器。下文只讲 FastHTML 特异部分（入口时序、健康端点、SSR/HTMX 下的桥接边界），pywebview 的窗口 API、JS 桥接基础签名与探针实证按 pywebview 官方文档（<https://pywebview.flowrl.com/>）取舍，不在此重复。

**套/不套判据（速记）**：要公网、多端、远程访问或免运维 → 不套（浏览器打开本地服务，或走 Vercel）；单机双击安装、目标机无 Python 环境、要桌面感或本地系统能力（如打开文件对话框、调用本机程序）→ 套。套壳的额外代价是 WebView2 运行时依赖、打包矩阵变复杂、信任面扩大（见下「安全信任面」），不是默认项。

**入口时序（FastHTML 专属写法）**：技能模板的源代码入口本就用 `uvicorn.run(app, reload=False)` 绑 `127.0.0.1`；套壳是在同一进程里把这条服务放进后台线程、等健康端点就绪后再建窗，**禁止**另起一个服务进程或改走 `serve()`（开发期热重载语义，只属于 `src/dev_main.py`）：

```python
import threading
import time

import uvicorn
import webview

from src.main import app  # 与无窗口形态共用同一个 FastHTML app 对象；注意按目标 fasthtml 版本解包 fast_app() 返回值（本机实测返回 (app, hw) 二元组，src/main.py 里须 app, hw = fast_app(...) 解包后导出 app，否则此处 import 到的 app 是 tuple、@app.get 会报 'tuple' object has no attribute 'get'）

PORT = 5001  # 与下方打包命令无关；端口被占时改走环境变量并同步改开窗 URL

def _wait_ready(timeout: int = 30) -> bool:
    import urllib.request
    for _ in range(timeout):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/healthz", timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False

if __name__ == "__main__":
    threading.Thread(
        target=lambda: uvicorn.run(app, host="127.0.0.1", port=PORT, reload=False),
        daemon=True,
    ).start()
    if not _wait_ready():
        raise RuntimeError("本地服务未能及时启动")
    webview.create_window("MyApp", f"http://127.0.0.1:{PORT}")
    webview.start(debug=False)  # debug 是 start() 的参数，不是 create_window() 的
```

**健康端点自己加**：FastHTML 没有现成的 `/healthz`，套壳前在应用侧注册一条轻量路由（不查库、不调外部服务），开窗与冒烟都探它，不要只 `sleep` 固定秒数：

```python
@app.get("/healthz")
def healthz():
    return {"status": "ok"}
```

**JS 桥接边界（SSR/HTMX 场景）**：FastHTML 以服务端渲染 + HTMX 换页为主，`pywebview.api`（`js_api`）只补浏览器沙箱做不到的本地能力，不要把业务逻辑改走 JS 直调 Python。硬规则：页面 JS 必须等 `pywebviewready` 事件后才能调用 `pywebview.api.*`；HTMX 每次换页后若首屏脚本立即调 Python，同样要复查就绪时机，否则偶发 `pywebview is not defined`。Python 侧给窗口状态预写值时，同样不要假设 JS 回调里立刻读得到，需在窗口加载完成后写入或让 JS 重试读取。

**安全信任面（套壳必答）**：开窗 URL 只加载本机 `127.0.0.1` 页面；`js_api` 暴露给窗口内页面，等于把本地能力交给被加载的内容。若页面允许导航到远程/不可信地址，必须限制导航来源，不得把 `js_api` 暴露给远程页面。交付说明里要写清这一信任面，不要只写「双击即用」。

**WebView2 运行时**：Windows 下 pywebview 默认走 Edge WebView2。目标机没有 WebView2 Runtime 时窗口打不开，交付说明要给出微软 Evergreen Runtime 的官方安装方式；不要在用户不知情时静默安装软件，是否随包捆绑、来源与许可写进交付文档，无离线需求时优先引导用户装官方件。

**端口与就绪（自有框架服务形态细节）**：固定端口可能被占用——用环境变量选端口后把同一个值传给 uvicorn 与 `create_window()`；端口探测与绑定之间仍可能竞争，捕获并记录绑定错误。窗口创建前请求 `/healthz` 确认应用层就绪，不要只等固定秒数；健康检查保持轻量，不依赖耗时外部操作。关窗后的退出清理见下条。

**frameless 拖拽区（FastHTML 写法）**：自绘标题栏（`frameless=True`）时，给充当标题栏的元素加类名 `pywebview-drag-region`——FastHTML 侧即 `Div("My App", cls="pywebview-drag-region", style="height:32px;")`，再在 Python 侧 `webview.create_window('App', url, frameless=True, easy_drag=False)`。选择器改名走 `webview.settings['DRAG_REGION_SELECTOR']`（旧模块常量已弃用）；拖拽区与整窗可拖（`easy_drag=True`）二选一，表单类应用推荐拖拽区。

**联调表（FastHTML 形态）**：

| 现象 | 常见原因 | 检查方式 |
|---|---|---|
| 窗口白屏，HTTP 不通 | 服务未启动、端口被占用或入口导入失败 | 查看启动器日志并请求 `/healthz` |
| 浏览器能访问但窗口白屏 | 创建窗口早于服务就绪、WebView2 缺失或 URL 配置错误 | 检查健康等待、`127.0.0.1` 地址与 WebView2 Runtime |
| 关闭窗口后进程仍在 | 服务或伴随进程未清理 | 检查 daemon 线程与 sidecar 退出清理 |
| 页面链接返回 404 | `hx_get`/`href`/`action` 与已注册路由不一致 | 路由链路检查：所有目标 URL 必须命中已注册 `@rt` 路由 |
| 静态资源 404 | 静态目录映射与源项目不一致 | 从 `src/` 检查 `StaticFiles` 挂载路径（冻结态走 `_MEIPASS` 只读区） |

打包命令里 FastHTML 本身用 `--collect-all fasthtml` 整包收集（见下「FastHTML 打包命令」节已含此项）；`MODE = "asgi"` 一行只是 pywebview 通用入口的契约标记，fasthtml 模板的 `src/app.py` 不需要它，套壳入口直接引用同一 `app` 对象即可。

**退出清理**：`webview.start()` 阻塞主线程，uvicorn 在 daemon 线程中，关窗后主进程退出、服务随之结束。若应用另有后台业务子进程（sidecar），在退出路径里终止它，并按本节冒烟验证其健康端点——主 HTTP 200 时 sidecar 可能已死（假绿）。

### 模式选择：onedir 为准

工程上**推荐 `--onedir`**：onefile 每次启动都要把内容解压到临时目录（`_MEIxxxxxx`），启动慢、运行于临时目录难排查；onedir 不解包、启动快、依赖可见易排错。代价是 onedir 产出的是**一整个散文件夹**，不便投放——**正因如此更需要安装器（Inno Setup）把它规整成安装包**，安装位置由用户在向导中自定义（默认用户可写目录），形成"onedir bundle → 安装包 → 用户"的单一交付路径。

> 杀软误报的正确归因：standard PyInstaller 的 onefile/onedir 误报率并无显著差异；真正诱发误报的是 **UPX 压缩、未签名、默认 bootloader 签名**。故打包加 `--noupx`，分发前用 `signtool` 做代码签名（含时间戳）。不要把"onedir 误报少"当作因果，它的真实优势是启动快与易排错。

### FastHTML 打包命令（onedir）

```bash
REM --onedir --noupx --console；默认裸构建不整包 collect-all（需时按下方"三层证据法"逐库追加 --collect-all <lib> 行）
pyinstaller --onedir --noupx --console --name MyApp ^
  --hidden-import <函数内懒加载的模块> ^
  src/main.py
```

- **console=True 必须**：FastHTML 应用的 uvicorn 服务需要控制台输出便于诊断；`--windowed` 会让 stdout 为 None、问题难查。
- **三层证据法（决定 collect-all / hidden-import 的精确纪律，替代"无脑 collect-all 三个包"）**：打包前先按序查证目标库（uvicorn / starlette / fasthtml 等）的收集需求——① 查 `pyinstaller-hooks-contrib` 的 `stdhooks/hook-<lib>.py` 是否已覆盖（本机实测 uvicorn/anyio/pydantic/jinja2/websockets 有 hook、**starlette 与 fasthtml 没有**），再查**本技能自带**的 `scripts/hook-fasthtml.py`（收 `fasthtml` 运行时数据文件、剔 `.pyi` 存根，经实践验证，随本技能分发、不依赖其他技能）——挂法 `--additional-hooks-dir <本技能根>/scripts`；② 查目标库 site-packages 下是否自带 `__pyinstaller/` 目录（有则经 `pyinstaller40` entry-point 自动发现其 hook）；③ **先裸构建**，再读产物旁的 `warn-<name>.txt`，把缺失的懒加载子模块与数据文件逐个补 `--hidden-import` / `--collect-data`。fasthtml 的数据文件缺口（`fasthtml/katex.js` 等，经 `Path(__file__).parent` 运行时读取）裸构建实测不收、运行时 `FileNotFoundError`——挂 `scripts/hook-fasthtml.py` 即收齐（已实践验证），比每次手写 `--collect-data`/`--collect-all fasthtml` 更稳且剔掉了无用 `.pyi` 存根；不默认三行 collect-all 整包。
- **懒加载模块**：写在函数体内的 `from X import Y` 静态分析抓不到，打包"成功"但运行时 `ModuleNotFoundError`；需显式 `--hidden-import`，或写入 `src/pyinstaller_hidden_imports.txt` 由构建脚本自动读取。
- **pico=False**：FastHTML 应用默认关闭 Pico CSS（`fast_app(..., pico=False)`），打包不引入其网络样式。
- **套 pywebview 时额外加三行 hidden-import**：`--hidden-import clr --hidden-import webview.platforms.winforms --hidden-import webview.platforms.edgechromium`。pywebview 包内 `webview/__pyinstaller/` 自带的 PyInstaller hook（经 `pyproject.toml` 的 `pyinstaller40` entry-point 让 PyInstaller 自动发现；判据是目标 pywebview 版本是否实际含该目录——实测 5.3.1 起含、5.3 无，以 `pip show pywebview` 或上游 tag 核对，勿写死版本号）只收集 `webview/lib`、`webview/js` 等运行时文件，**不负责平台后端 hidden-import**，仍需按目标平台显式声明（Windows 为 winforms/edgechromium/clr）；contrib 的 `hook-clr.py`/`hook-clr_loader.py` 另收 .NET 互操作链的 `Python.Runtime.dll`/`ClrLoader.dll`，不在包内 hook 覆盖范围。

### 冻结态数据目录（FastHTML 专属坑）

FastHTML 源代码模式把数据写在项目 `data/`；冻结态默认把可写数据放 **EXE 同级**（安装位置由用户自定义、默认可写，程序数据一体、可整体搬移）。仅当用户把程序装进只读目录导致写入失败时，才改用 `%APPDATA%`：

```python
import sys
from pathlib import Path
if getattr(sys, "frozen", False):
    DATA_DIR = Path(sys.executable).parent                # 默认：EXE 同级（安装位置用户自定义）
    # 若装到只读目录（如 Program Files）导致写入失败，才改用下一行：
    # DATA_DIR = Path(os.environ["APPDATA"]) / "YourApp"
    RESOURCE_DIR = Path(sys._MEIPASS)                     # 只读资源
else:
    DATA_DIR = Path("data")
    RESOURCE_DIR = Path(".")
```

SQLite 库、`.sesskey` 会话密钥、日志都放 `DATA_DIR`（默认 EXE 同级，随安装位置由用户自定义）；只有把程序装进只读目录时才改用 `%APPDATA%`。会话密钥仍用 `fast_app(secret_key=...)`，冻结态首次运行生成到 `DATA_DIR` 并持久化，保证重启后会话不失效。日志用 `logging` 落盘到 `DATA_DIR`，不依赖 `print`。套 pywebview 且应用带本地静态文件时，同理把静态目录放只读区 `RESOURCE_DIR`（`--add-data assets;assets`，Windows 分隔符为 `;`，macOS/Linux 为 `:`），不要与可写的 `DATA_DIR` 混放；FastHTML 纯 SSR 无静态目录时此条不触发。

### 制作安装包与验证

用 **Inno Setup** 把 `--onedir` 的 `dist/` 打成安装包：`winget install JRSoftware.InnoSetup.7` 安装；`.iss` 关键段（`AppId` GUID、`DefaultDirName={localappdata}\YourApp`（默认用户可写目录、用户在向导可改位置）、`PrivilegesRequired=lowest`、`[Files] recursesubdirs`、`[Languages] ChineseSimplified`、`[UninstallDelete]` 干净卸载）；GUI `Compile` 或 `iscc.exe` 编译；产物做 MZ 头校验。按上面关键段编写完整 `.iss`（精简可运行版，`{#MyAppName}` 等为脚本内常量，`AppId` GUID 每次发布用 Tools > Generate GUID 重新生成）：

```iss
[#define MyAppName "MyApp"]
[#define MyAppExeName "MyApp.exe"]
[#define MyAppVersion "1.0.0"]
[#define MySourceDir "dist\MyApp"]

[Setup]
AppId={{GENERATE_RANDOM_GUID}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\{#MyAppName}
PrivilegesRequired=lowest
Compression=lzma2/ultra64
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=MyApp-setup

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Files]
Source: "{#MySourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"

[Icons]
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{group}\卸载 {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\*"
```

编译：GUI 打开 `.iss` 点 `Compile`，或命令行 `ISCC.exe installer.iss`（参数随 Inno Setup 版本变，输出目录/文件名已写在 `.iss` 内时命令行只留脚本名最稳）。

交付前冒烟：安装→双击启动→首页与业务健康端点 HTTP 200→退出后端口释放→卸载无残留。有后台业务子进程时必须验证其健康端点，否则 HTTP 200 可能是"假绿"（服务在、业务崩）。冒烟脚本按本节步骤自建（安装→双击→健康端点 200→端口释放→卸载无残留）。最小可运行版（存为 `scripts/smoke_test.py`，改 `EXE_PATH`/`CHECK_URL` 后运行；有后台业务子进程时把其健康端点加入 `CHECK_URLS` 一并验）：

```python
import subprocess, sys, time, urllib.request
from pathlib import Path

EXE_PATH = Path("dist/MyApp/MyApp.exe")
CHECK_URLS = ["http://127.0.0.1:8000/"]   # 首页 + 业务健康端点
WAIT_SECONDS = 15

def ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status == 200
    except Exception:
        return False

proc = subprocess.Popen([str(EXE_PATH)], stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True)
try:
    deadline = time.time() + WAIT_SECONDS
    passed = False
    while time.time() < deadline:
        if proc.poll() is not None:
            print(proc.stdout.read()[-2000:] if proc.stdout else "", file=sys.stderr)
            sys.exit("EXE 提前退出")
        if all(ok(u) for u in CHECK_URLS):
            passed = True
            break
        time.sleep(1)
    print("[PASS] 健康端点 200" if passed else "[FAIL] 健康端点未就绪")
    sys.exit(0 if passed else 1)
finally:
    if proc.poll() is None:
        proc.terminate()
        try: proc.wait(timeout=5)
        except Exception: proc.kill()
```

套 pywebview 时冒烟加验三条：原生窗口真窗可见且标题正确（不是只看到控制台进程在跑）；在一台无 WebView2 Runtime 的目标机上确认有明确提示/安装引导，而不是白屏无反馈；关窗后进程退出且端口释放（见下条）。退出后在目标机复核端口释放（`netstat -ano | findstr :8000` 无监听）且卸载后 `{app}` 目录无残留，才算交付冒烟通过。

### 边界声明

- 体积：**第一道闸（最省）是打包用的 `.venv` 只装 app 真实运行时依赖**（别把 torch/scipy 等全局堆积的无关大库带进环境）——产物体积≈这个最小闭包；**第二道闸（事后补救）**才用 `--exclude-module` 逐一排除无关大库、以「排除前后冒烟仍绿」为判据。能走第一道闸就不靠第二道闸（两道闸细节见上方「三层证据法」与「FastHTML 打包命令」节，本文件自含、不依赖外部技能）。
- 交叉编译：不能在一台机器上打出其他 OS 的包，Windows EXE 须在 Windows 构建；macOS（py2app）、Linux（AppImage）另走各自路线，在对应平台构建。
- 套 pywebview 时额外依赖目标机 WebView2 Runtime（Windows）：Win11 自带，Win10 旧机可能缺失，交付说明须给出微软 Evergreen Runtime 官方安装方式，不要静默安装。
- 套 pywebview 时 `js_api` 是本地信任面：窗口只应加载本机 `127.0.0.1` 页面，不得把本地能力暴露给远程/不可信导航页面。
- 本形态**不使用源代码启动器的质量门禁**（那套针对 `启动.bat` 启动的源代码应用）；EXE 用上面的安装包冒烟流程验证。

### 端口冲突回退与"闪退"可观测性（真实事故沉淀）

两个真实交付事故模式，打包时必须在入口侧防住（不改 FastHTML 应用本身）：

**① 默认端口被非本应用占用**：常见软件会常驻 8000/8080 等端口（Docker Desktop、开发服务）。诊断：`netstat -ano | findstr :<port>` 后 `tasklist | findstr <PID>`。预防：冻结入口（双击场景）先探测默认端口，被占则自动改用下一个空闲端口，并把同一端口传给 uvicorn 与（若套壳）`create_window()`——端口探测用 `socket.bind` 试绑即可。

**② "终端一闪而过"**：冻结 EXE 失败即 exit(1)，双击场景下控制台毫秒级关闭，用户只见闪退、无法诊断（实测案例：端口占用错误信息根本没机会被看到）。入口保护壳三件套：

```python
try:
    app_main()
except SystemExit as exc:
    if exc.code not in (0, None):
        write_crash_log(f"exit({exc.code})")   # EXE 同级 crash.log + %LOCALAPPDATA%\<App>\ 兜底
        pause_if_interactive()                  # sys.stdin.isatty() 时 input() 等按键
    raise
except BaseException:
    write_crash_log(traceback.format_exc())
    traceback.print_exc()
    pause_if_interactive()
    raise SystemExit(1)
```

要点：无参数（双击）路径必须走同一个壳；`pause` 仅在真终端（`isatty()`）执行，避免挂起 CI 管道；日志双写防安装目录只读。

### 用 .spec 文件构建时的收集写法（PyInstaller 6.22.3 实测）

上面的打包命令是 CLI 直调形态。若改用 `.spec` 驱动，收集指令**必须**经 helper 函数显式传参：

```python
from PyInstaller.utils.hooks import collect_all
fh, bh, dh, _ = collect_all('fasthtml')     # 返回 (hiddenimports, binaries, datas, deps)
hu, bu, du, _ = collect_all('uvicorn')
a = Analysis(['src/main.py'],
             hiddenimports=fh + hu,
             datas=dh + du)
```

**头号陷阱**：`Analysis(collect_submodules=[...], collect_data=[...])` 这种 kwargs 写法在 PyInstaller 6.22.3 会被 `**_kwargs` **静默吞掉**——构建"成功"（exit 0）但零收集，运行时才炸 `ModuleNotFoundError`。写 spec 时禁止这两种 kwargs 形态；CLI 直调不受影响（`--collect-all` 等 flag 仍有效）。
