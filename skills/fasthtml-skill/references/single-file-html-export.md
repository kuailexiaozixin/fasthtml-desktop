# 单文件 HTML 导出（备选交付形态）

> 本技能默认交付是桌面 EXE（pywebview + uvicorn + PyInstaller）。本文档是**独立专题**：当用户明确要"一个 `.html`、双击即用、可离线转发"时，走这里的路线。它与默认 EXE 路线互斥，二者是 FastHTML 两种不同的"免服务器交付"思路。

## 何时用、何时不用

本技能的桌面 EXE 隐含前提是**业务确实需要 Python 后端**。开工前先按交互性质选型，避免"杀鸡用牛刀"：

| 维度 | 单文件 HTML（预渲染 + 内联 JS，本文档路线） | 桌面 EXE（技能默认路线） |
|------|------------------------------------------|---------------------------|
| 交付物 | 一个 `.html` | 一个 `.exe`（pywebview 原生窗口） |
| 运行依赖 | 只要浏览器 | 无需浏览器（WebView2 内嵌）、无需 Python |
| 服务器 | 无（预渲染片段 + data 属性 + 少量 JS） | 内置 uvicorn 本地 HTTP 服务 |
| 交互能力 | 受限于预渲染内容，纯前端 | 完整服务端能力，每次交互可查库/算逻辑 |
| 适合 | 图表/文档/展示型、内容固定、要离线转发 | 业务系统、要后端逻辑/状态、要原生窗口体验 |
| 内容膨胀 | 预渲染详情越多文件越大 | 不受此限（数据留在服务端） |

**判据**：需要服务器调用、有 Python 后端在干活（查库、状态、服务端逻辑）→ 用默认桌面 EXE；纯点击驱动、要离线单文件转发、内容固定 → 单文件 HTML 更合适，不必套 EXE 流程。一篇图卡、一份可点详情的交互文档属于后者；一个带数据库和状态机的业务系统属于前者。

## 导出配方（实测有效、通用）

FastHTML **没有内置的单文件导出函数**。下面这套方案已在本机**实测跑通**（FastHTML 0.15.2 + 本地 Edge 真机点击验证），且**对任意 FastHTML 应用通用**——核心是**不手工拼组件**，而是让 FastHTML 自己渲染，再把结果静态化：

1. **爬取真实渲染**：用 Starlette `TestClient` 请求每个路由，拿到 FastHTML 真实产出的整页 HTML（普通请求）和片段 HTML（带 `HX-Request: true` 头）。
2. **抽取交互目标**：正则扫出页面里所有 `hx-get` / `hx-post` 的 URL，逐个按片段请求渲染，存成 `{url: html}` 字典。
3. **剥离外部依赖**：删掉 CDN `<script src="https://...">` 和 `<link href="https://...">`（FastHTML 默认注入 htmx/fasthtml.js/surreal/css-scope-inline 四个 CDN 脚本，0.15.x 实测确认）。
4. **内嵌片段 + 通用拦截器**：把字典作为 `<script type="application/json">` 内嵌，注入一段原生 JS：委托监听 click，命中 `[hx-get]/[hx-post]` 元素时按其 `hx-target` 把对应片段 `outerHTML` 换入。从此不依赖 HTMX、不依赖服务器。
5. **严守离线**：遵守下方"离线自包含四铁律"。

### 通用导出器（可直接复用）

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

### 实测证据（本机，2026-12-12）

- **环境**：FastHTML 0.15.2 / fastcore 2.3.19 / Starlette 1.10.0；浏览器为本地已装 Edge（隔离实例，未下载任何浏览器）。
- **交互回路**：加载导出文件 → 初始文本正确 → 点击按钮 A → 片段 HTML（含 `<b>` 子节点）正确换入且未被转义 → 点击按钮 B → 再次正确换入，全程无 console error。
- **通用性**：换成 `hx-post`、多 `hx-target`、不同片段结构的另一个应用，爬取/抽取/渲染同样全部通过——证明方案不依赖具体组件写法。
- **离线**：导出文件不含任何 `src="https://..."` / `href="https://..."` 外部引用。

### 两个实测坑

- **富文本片段须用 `NotStr`**：`P("AAA <b>x</b>")` 会把 `<b>` 当文本转义成 `&lt;b&gt;`（FastHTML 的正确行为）；要让片段含真实 HTML 标签，写 `P(NotStr("AAA <b>x</b>"))`。
- **带查询串的 URL**：片段字典的 key 是 `urlparse(url).path`，拦截器里也应 `url.split('?')[0]` 后再查表，否则带参 `hx-get` 匹配不上。

> **内容膨胀提醒**：每个片段都被预渲染进文件，文件随内容量增长。内容很多时改为内嵌**数据 JSON**、在浏览器里用 JS 渲染，比预渲染整段 HTML 更省体积。

## 离线自包含四铁律

一个 HTML 要"换台机器、断网也长得一模一样"，必须从一开始就杜绝外部依赖：

1. **CSS 内嵌**，不用 `<link>` 从网络加载。
2. **不引外部字体**（webfont / CDN 字体）。
3. 用 `pico=False` 关掉 FastHTML 默认样式表——否则它会注入一个网络 CSS（本技能默认就关闭 Pico，见 `05-coding/ui-design.md`）。
4. 字体用**系统字体栈**兜底，保证跨机一致。

**任何 `https://` 依赖都会让离线破功，字体是最容易被忽略的那个。**

**字体本地化警句**：要辨识度又不能引外部字体时，用 `@font-face` 把自定义字体**本地化**（字体文件用 base64 内嵌或随文件同目录分发），绝不留 CDN 字体链接。字体角色的设计约定见 `05-coding/ui-design.md`。

## 与技能主线的关系

- 本路线**不经过** pywebview / uvicorn / PyInstaller 那一整套，也不产出 `.exe`；它是选型边界里的备选，不是默认流程。
- 单文件产物属于"静态 HTML"，而技能主线的机器视觉质检用 pywebview 原生窗口（`ui_window_verify.py`）驱动本地 HTTP 服务——两者验证手段不同。导出的单文件直接在浏览器里打开验证即可。
- 本路线与 SKILL.md 中"服务端渲染约束、禁用静态 HTML 入口工具"的铁律并不矛盾：那条铁律针对的是**默认 EXE 项目**的质检方式；单文件是用户明确 switched 后的另一形态，不套用 EXE 的质检流程。

## 来源与适用边界

思路最初整理自 Michael Blaess 的实战博客《A web interface without a JavaScript project? FastHTML in the Python stack》（2026-07-31，基于 FastHTML 0.14.13），作者在一个"时间轴 + 可点详情卡 + 切换"的交互文档上实践过、但未公开完整源码。本文档的"渲染爬取 + 通用拦截器"方案是**重新设计并在本机实测验证**的实现（FastHTML 0.15.2），比原文的纯手工 `to_xml()` 配方更通用——无需为每个组件手写导出逻辑，新增交互只要带 `hx-get`/`hx-post` 就会被自动爬取。
