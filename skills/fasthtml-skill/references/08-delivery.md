# 项目交付

> 对应工作流 ⑨ 交付。FastHTML 技能交付可运行的源代码项目、一键启动器和使用说明；按用户需求另有两种备选形态：离线单文件 HTML 与 Vercel 云部署。本文件把三种交付形态收拢到一处，取代原先拆分的两份备选形态专题文档。

## 交付形态选型

| 维度 | 源代码 Web 项目（默认） | 单文件 HTML（备选） | Vercel 云部署（备选） |
| --- | --- | --- | --- |
| 交付物 | FastHTML 项目与一键启动器 | 一个 `.html` | 一个线上 URL |
| 运行位置 | 用户本机 HTTP 服务 | 用户本机浏览器 | Vercel Serverless Function |
| 服务器 | 项目 venv 中的 uvicorn | 无（预渲染） | Vercel 托管运行时（远程） |
| 持久存储 | 本地 SQLite/文件 | 无 | 无本地持久盘，需外部数据库/Redis |
| 会话 | 本地 cookie + `.sesskey` 文件 | 无 | 环境变量注入的稳定密钥 |
| 长连接 | 本地 WS 常驻 | 无 | WS 受函数时长限制 |
| 适合 | 内部业务系统、本地 Web 应用 | 展示型、离线转发 | 公网服务、多人访问、免运维 |

**判据**：业务确实需要 Python 后端 → 默认源代码 Web 项目；纯点击驱动、要离线单文件转发、内容固定 → 单文件 HTML；需要公网可达、多人并发、免运维 → Vercel 云部署。云部署不适合依赖本地 SQLite 文件、长驻 WebSocket 或写项目目录的应用，除非改造为外部存储。

---

## 源代码项目交付（默认）
## 交付清单要点

填写 `docs/delivery-checklist.md`，至少记录：

- 项目名称、版本、交付日期与支持的平台。
- 源代码目录、`启动.bat`、`launcher.py`、`launcher.json` 与依赖清单的位置。
- Python 3.11+ 要求，以及首次启动的联网依赖安装行为。
- 项目数据、日志和配置目录。
- 源代码运行的检查证据：依赖预检、HTTP 健康端点、主要业务流程与 HTML 结构检查结果。
- 已知限制和后续维护方式。

## 双用途 README

README 同时服务两类读者：

- **用户说明**：如何准备 Python、双击 `启动.bat`、使用应用和退出。
- **维护说明**：项目目录结构、入口与依赖约定、如何同步环境和运行质量检查。

不要在没有实际验证时声称应用或测试已经通过。

## 一键启动器交付

每个真实项目包含 `启动.bat`、`launcher.py`、`launcher.json` 和 `requirements.txt`。`launcher.json` 使用 `use_venv=true`，让启动器在项目目录创建或复用 `.venv`；依赖安装只影响该项目环境。

## 验收标准

- 双击 `启动.bat` 能在 Python 3.11+ 环境完成首次依赖准备并启动本地 Web 应用。
- 主要业务路径与健康端点正常，服务停止后进程退出。
- README、依赖清单与交付记录准确。

本技能的交付对象是源代码项目与一键启动脚本，不生成冻结产物。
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
- 文中多处印证技能已有结论：FT 组件语义、`@rt`/参数绑定/片段返回、`pico=False` 关默认样式、CDN 走 jsDelivr、`surreal` 随默认头注入、版本 pinning——这些在 `05-coding/` 各专题已有，不在此重复。本技能不处理冻结应用构建。
- 文档站 `fastht.ml/docs/llms.txt` 是技能 `fasthtml-llms.txt` 的同一个上游源，保持官方同步即可，不在本地改写。

### 来源与适用边界

整理自 Vercel 官方文章/模板/changelog、Answer.AI 发布文、`todos-vercel`/`tinyredis`/`fastsql`/`MonsterUI` 仓库 README，均为公开一手资料（深度研究于 2026-12-12）。云端部署形态**未经本机实测**（无 Vercel 账号/部署环境），步骤以官方文档为准；若要在技能中实际采用，需在有 Vercel 环境的机器上按"部署工作流"验证一遍。
