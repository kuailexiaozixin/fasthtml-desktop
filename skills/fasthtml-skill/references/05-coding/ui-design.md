# 界面设计

> 本文档支撑工作流 ②（设计活动：信息架构、布局决策、设计系统选型）、⑤（界面实现：界面与业务一体编码）、⑥（界面完善与视觉质检）。
> **不制作独立纯界面原型文件**——服务端渲染下"界面"即路由函数返回的 HTML 片段（如 `views.order_detail(oid)` 同时是界面与业务出口），设计活动直接落为代码，界面与业务同步演进。参照 FastERP：无原型文件，界面质量由 `web/layout.py` 设计系统 + `ui_audit` 审计 + 机器视觉质检保证。

***

## 一、设计上下文（② 架构设计阶段完成）

在设计之前，先建立产品设计上下文，明确"谁用/做什么/为什么/不要做成什么样"与"颜色/字体/间距/圆角怎么定"。推荐在项目根目录创建两个文件：

**PRODUCT.md** — 产品上下文，回答"谁用/做什么/为什么/不要做成什么样"
**DESIGN.md** — 视觉规范，回答"颜色/字体/间距/圆角怎么定"

这两个文件中的设计令牌可以直接映射为 FastHTML 的 CSS 变量：

```css
:root {
  --color-surface: oklch(0.97 0.005 75);
  --color-accent: oklch(0.55 0.12 45);
  --font-family: -apple-system, sans-serif;
}
```

> **审美取向（避免做成"AI 模板感"）**：设计令牌不是随便填几个色值，而要像"小工作室设计总监"那样**为这个具体项目做有辨识度的取舍**。以下审美取向方法论**完整内联**自 **frontend-design**（fasthtml 上游捆绑的设计方法论，Apache License 2.0 授权），技术栈无关，产出直接映射进 FastHTML 的 `Style()` 与组件。共五步：锚定主题 → 设计原则 → 两遍流程 → 克制与自我批评 → 文案写作。

### 第一步：锚定主题（Ground it in the subject）

* 若 brief 没有钉死产品/主题是什么，动手前先自己钉死：**命名一个具体主题、它的受众、页面的单一任务**，并明说你的选择。

* 把记忆中关于用户偏好的信息、他们正在构建的上下文、你此前做过的设计，都当作线索。

* 独特选择的来源是**主题自身世界**——它的材料、工具、物件、行话。全程用 brief 的真实内容与主题来构建，而不是通用模板。

### 第二步：设计原则（Design principles）

* **Hero 是论点**：以主题世界中最有特征的东西开场，形态随主题定（大标题 / 图像 / 动画 / 现场演示 / 交互时刻）。"大数字 + 小标签 + 支撑统计 + 渐变强调"是模板答案，仅当确属最优才用。

* **排版承载个性**：刻意配对 display 与 body 字体，不随手取用任何项目都用的同族字体；建立清晰的字号阶梯，字重/字宽/字距都有意为之，让字体处理本身成为记忆点，而非内容的搬运车。

* **结构即信息**：编号 / 眉题 / 分隔线 / 标签要编码内容的真实含义，不装饰。`01 / 02 / 03` 这类编号标记仅当内容真是序列（真实流程、带顺序的时间线）时才用——先质疑它是否成立再决定要不要。

* **刻意运用动效**：想清楚动画能否服务主题——编排式时刻通常比零散特效更有力，但有时少即是多，多余动画会加重"AI 生成感"。

* **复杂度匹配愿景**：极繁方向需要精细执行，极简方向需要间距/字体/细节的精确。优雅 = 把选定的愿景执行到位。

* **慎重对待文案**：设计简报常不含真实内容，文案往往要你补。文案可以像设计本身一样让作品显得模板化——见下方"第五步"。

### 第三步：两遍流程（brainstorm → 评审 → build）

先按设计简报头脑风暴一份紧凑的 token 系统（色彩 / 字体 / 布局 / 签名），**评审对照 brief**，确认独特性后才开始写码。与 FastHTML 的落地衔接如下：

| token 维度  | 设计方法论要求                                                                                     | 映射到 FastHTML                                                                        |
| --------- | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| **色彩**    | 4–6 个**具名 hex**（如 `--ink: #1a1a2e`、`--accent: oklch(0.55 0.12 45)`），从主题自身的材料/术语里长出来，而非套通用模板 | 写进 `:root { ... }` 的 CSS 变量，在 `Style()` 中注入                                         |
| **字体**    | 2+ 角色：有性格的 display 标题字（克制使用）+ 互补的 body 正文字 + 可选的 utility 数据/说明字                             | 用 `@font-face` 本地化或系统字体栈；display/body 通过 CSS 变量 `--font-display` / `--font-body` 区分 |
| **布局**    | 用一句话概念 + ASCII 线框描述（如"左导航固定、主区卡片流"）；编号/分隔线/标签**必须编码真实含义**，不装饰                               | 对应本文档第七节的布局模板（`sidebar()` / `form_group()` 等组件）                                     |
| **签名记忆点** | 全页**唯一**的、让人记住的元素（如一个行业特有的仪表盘主视觉）；其余保持安静                                                    | 落在页面 hero 区（`web/` 视图的签名区），用 `Div(cls="signature")` 承载                          |

> **反模式校准**：当前 AI 生成设计高度聚集于三种套路——①奶油底(#F4F1EA)+高对比衬线+陶土色；②近黑底+单一荧光绿/朱红强调；③报纸式细线栏+零圆角+密排。三者本身合法，但**只要主题没指定，就别把自由度花在这三种默认上**；brief 钉死了方向就严格照做——brief 自己的措辞永远优先。

> **评审计划**：写码前把上述计划对照 brief 过一遍——任何部分若读起来像"任何同类页面都能产出的通用默认"（不妨用类似提示词跑一遍看是否殊途同归），就**修订该部分并说明改了啥、为什么**。确认相对独特性后才开始写码，之后每个颜色/字体决定都从修订后的计划推导。
> **写码时当心 CSS 选择器特异性互相抵消**：类选择器（`.section`）与元素选择器（`.cta`）容易互相取消，尤其常见于 section 之间的 padding/margin。规划与迭代尽量在脑内完成，有较高信心时再给用户看。

### 第四步：克制与自我批评（Restraint and self-critique）

* **把大胆用在一处**：签名元素是全页唯一记忆点，四周保持安静克制，砍掉不服务主题的装饰。*不冒险本身就是一种冒险*。

* **守住质量底线**（不宣称即默认做到）：响应式降到移动端、键盘焦点可见、`prefers-reduced-motion` 时动效关闭。

* **边写边自评**：环境支持就截图回看——一图胜千言。记住 Chanel 的建议：出门前照镜，摘掉一件配饰。

* **随手记录**：把试过/放弃的方向速记下来，供后续 passes 参考（人类创作者有记忆、总想尝试新东西）。

### 第五步：设计中的文案写作（More on writing）

* **文案是设计材料**：文字出现在设计中只有一个理由——让它更容易理解、从而更容易使用，不是装饰。动笔前先问：这个设计需要说什么、怎样说最能帮用户走完整个流程。

* **从最终用户视角写作**：用人们控制、认识的东西命名（人"管理通知"，不是"配置 webhook"）；用大白话描述功能，而不是贩卖它。**具体永远好过聪明**。

* **默认主动语态**：控件就写它实际发生的事——"保存更改"而非"提交"；动作在整个流程中保持同名（按钮写"发布"，弹 toast 就写"已发布"）。界面词汇是用户的指路牌，连贯一致是用户学会走路的途径。

* **失败与空态是方向，不是情绪**：解释出了什么错、怎么修，用界面的语气而非人的语气；错误不道歉、也从不含糊。空屏是一张行动邀请函。

* **语气口语化且经过调校**：平实动词、句子式大小写、无填充词，语气匹配品牌与受众。**每个元素只做一件事**：label 就 label、example 就 example，没有悄悄身兼数职的元素。

> 视觉密集型应用（营销页/品牌站，见下文"界面投入按场景分级"）务必先走上述五步再进入界面实现；数据管理型后台把"锚定主题 + 字体层级 + 结构即信息 + 文案从用户视角"用足即可，动效编排可省。

***

## 二、界面设计活动（② 架构设计阶段完成）

### 为什么界面直接落码、不单独做原型

纸笔草图或 Figma 原型的问题在于：

* 画的布局和实际渲染效果有差距

* 无法验证交互手感（点击、跳转、反馈）

* 做原型的时间成本不比写代码低

**fasthtml-skill 的界面设计与业务编码一体进行**——服务端渲染下"界面"就是路由函数返回的 HTML 片段，界面骨架与业务逻辑从第一行代码就同步演进：

```
按 ② 的页面结构清单写 web/ 视图 → uv run → 浏览器中看到带真实数据的界面 → 修改 → 再预览
```

先做"纯界面原型、再接业务"的两段式会割裂 FastHTML 的心智模型：原型文件用模拟数据验证布局，接入业务后界面随状态机变化（订单 Confirm→Deliver→Invoice→Pay 每一步的 UI 分支），原型形态立刻失效——等于写两份代码、双倍维护。FastERP 的实践是界面与业务一体：`web/views.py` 等视图模块直接带业务数据渲染，`web_app.py` 只做组装，全程无独立原型文件。

### Step 1：确定页面结构（信息架构）

列出应用有哪些页面、每个页面有什么元素，产出**页面结构清单**写入 `docs/architecture.md`：

```
以文件批量重命名工具为例：

首页 = 标题 + 参数表单（文件夹路径、操作类型、参数输入）+ 预览区 + 结果区
```

页面结构清单确认后，⑤ 编码时直接按它实现（界面与业务一体，不单独写界面文件）：

```python
# web/views.py — 界面实现（⑤ 编码阶段，直接带业务渲染）
from fasthtml.common import *

@rt
def index():
    return Titled("文件批量重命名",
        Div(
            H2("参数配置"),
            Form(
                Div(Label("文件夹路径"), Input(placeholder="D:\测试文件")),
                Div(Label("操作类型"), Select(
                    Option("添加前缀"), Option("添加后缀"), Option("替换文字"))),
                Div(Label("参数"), Input(placeholder="输入内容")),
                Button("预览", cls="btn"),
                style="display:flex; flex-direction:column; gap:12px;"
            ),
            cls="card"
        ),
        Div(
            H2("预览结果"),
            P("选择文件夹后显示预览...", style="color:#999;"),
            cls="card"
        ),
        Div(
            H2("执行结果"),
            P("执行后显示结果...", style="color:#999;"),
            cls="card"
        ),
    )
```

### Step 2：选 CSS 框架与设计系统

内联样式可以满足大部分场景。默认样式走自研 `layout.py` 设计系统 + 内联 CSS；需要现成语义化样式层时，**优先推荐 AnswerUI**（默认方案之外的首选增强）。

> **本技能不使用 Pico CSS**：FastHTML 的 `fast_app()` 默认会注入 Pico 样式，本技能一律以 `pico=False` 关闭，外观完全由 `layout.py` 设计系统（CSS 变量 + 内联样式）决定，避免引入 Pico 的默认观感与体积。仅在用户明确要求 Pico 时才例外。
>
> **关闭与锁定的精确口径**（易错）：① 只有 `pico=False` 能单独关 Pico；传自己的 `hdrs=` 只是把自定义头**追加**在默认头之后，不会移除 Pico。② `default_hdrs=False` 会连 HTMX 一起关（等于全关默认头），不要用它来单独关 Pico。③ Pico 的 CDN 来源是未固定的 `@latest`（0.14.12 起 `@anyblades/pico@latest`、0.14.31 起 `@sveti/blades@latest`），样式可能随官方无预警变化；若项目确需 Pico 且要求外观可复现，应关掉默认注入、自行以**固定版本**引入样式，而不是依赖 `@latest`。

| 方案 | 风格 | 何时使用 | 位置 |
| --- | --- | --- | --- |
| **内联 CSS / `layout.py` 设计系统** | 完全可控，默认路线 | 大多数桌面应用与业务后台 | 本文档与项目 `layout.py` |
| **AnswerUI**（默认之外的优先增强 / 建议方案） | 语义标记 + CSS 变量 + cascade layers；少量原生 JS 行为 | 希望语义 HTML、少 JS、强定制；建议项目采用 FastHTML >=0.15.1 / HTMX 4 | `./answerui/answerui-reference.md`（实时 `doc(answerui.skill)`） |
| ~~Pico CSS~~ | FastHTML 默认样式层 | **本技能不采用**，以 `pico=False` 关闭 | — |

> **AnswerUI 推荐说明**：AnswerUI 是本技能在默认方案（FastHTML + HTMX + pywebview + Surreal + css-scope-inline + 图标三方案）之外优先推荐的增强方案，语义化与可定制性优秀。若项目已在 FastHTML >=0.15.1 / HTMX 4 上（技能共享 venv 实测 0.15.2，examples 依赖声明 `>=0.12` 不锁版本），建议直接采用；接入前在隔离 venv 确认实际版本并验证一次 HTMX 4 与 PyInstaller 资产收集即可。

**设计系统统一收敛**：全站视觉一致性不靠逐页写样式，而靠统一的 `layout.py`——把 CSS 变量、`page()` 布局壳、通用组件集中在表示层一个模块（参照 FastERP `web/layout.py`：`LAYOUT_CSS` + `page()` 框架承载全站一致性）。⑤ 编码时所有页面都经 `page()` 壳渲染，⑥ 完善时只需改设计系统一处。

### Step 3：定义交互位置（HTMX 标注）

在页面结构清单中标出哪些区域将来会用 HTMX 动态更新，⑤ 编码时直接加 `hx_*` 属性：

```python
@rt
def index():
    return Titled("文件批量重命名",
        Div(Form(...), cls="card"),
        Div(
            H2("预览结果"),
            Div(id="preview",        # ★ 交互位置：将来用 hx_target 更新
                P("选择文件夹后显示预览...", style="color:#999;")),
            cls="card"
        ),
        Div(
            H2("执行结果"),
            Div(id="result",         # ★ 交互位置：将来用 hx_target 更新
                P("执行后显示结果...", style="color:#999;")),
            cls="card"
        ),
    )
```

页面结构清单标好 `id`，编码时直接加 `hx_*` 属性即可——这正是"界面与业务一体"：交互位置在设计阶段标注，编码阶段同步实现。

***

## 三、界面投入按场景分级（避免无谓投入）

不是所有应用都需要像素级打磨。按界面性质分级，把精力花在刀刃上：

| 场景类型                             | 界面投入                              | 说明                                                                    |
| -------------------------------- | --------------------------------- | --------------------------------------------------------------------- |
| **视觉密集型**（营销页、品牌站、强视觉表达）         | ⑤ 编码时视觉优先迭代（骨架先行成型 → 观感打磨 → 交互与业务细节；带真实内容/数据，不脱离内容打磨、不制作独立原型） | 视觉即产品，观感优先；此类页面逻辑薄、无复杂状态机，观感先行不会因业务接入而失效 |
| **数据管理型**（仪表盘、CRUD 后台、表单工具、表格密集） | 按骨架直接实现 + `ui_audit.py` 审计即可         | 布局以列表/表单/表格为主，基础排版与自定义设计系统已足够；**不追求像素级打磨**，确认结构后用 ui\_audit 守住反模式门禁即可 |
| **工具型 / API 查询型**（单页表单 + 结果展示）   | 轻量实现（表单 + 结果区占位）                  | 参考 `examples/01-announcement-downloader`                              |

> 无论哪种分级，**禁止跳过** **`ui_audit.py`** **反模式审计**（纯 headless，零 GUI 依赖）。视觉密集型额外建议结合 pywebview 原生窗口质检做机器视觉复检（见 09-Check&Test&Debug/Test/03-smoke-and-delivery.md 的 pywebview 原生视觉质检 `ui_window_verify.py`）。

> 两级投入并不违背"界面与业务一体"，差别只在**迭代重心**：数据管理型状态机复杂（订单 Confirm→Deliver→Invoice→Pay 每一步 UI 分支不同），先打磨观感会随业务接入而失效，故按骨架实现 + 审计收口；视觉密集型页面形态稳定、业务逻辑薄，视觉优先迭代不会因接业务而重做。两者都**不制作独立纯界面原型文件**、都不脱离真实内容打磨。

***

## 四、界面实现与完善（⑤ 编码 / ⑥ 完善质检）

### ⑤ 编码：界面与业务一体

```
按 ② 页面结构清单写 web/ 视图（带业务数据）→ uv run → 浏览器预览
  ↓ 不满意
修改 → 保存 → 浏览器自动刷新（live=True，开发期）
  ↓ 功能与骨架就绪
进入 ⑥ 界面完善与视觉质检
```

开启自动刷新（开发期）：

```python
app, rt = fast_app(live=True)  # 开发期用 live=True，改代码后浏览器自动刷新
```

### ⑥ 界面完善与视觉质检

⑤ 跑通功能与界面骨架后，⑥ 逐页打磨观感（布局、视觉层级、间距、对比度、状态反馈），并用机器视觉质检收口：

- `scripts/ui_window_verify.py`（pywebview 原生窗口视觉质检，可选 html2canvas 无头截图）
- `scripts/ui_automate.py`（UI 交互自动化）
- `scripts/ui_audit.py`（反模式审计，禁止跳过）

### 迭代日志

每次界面迭代只改一个变量，保存一个版本：

```
版本 1：页面结构（标题 + 表单 + 预览区 + 结果区）
版本 2：加上 CSS（内联样式，调整间距和颜色）
版本 3：加上布局（单栏→上下分栏→侧边栏，选最合适的）
版本 4：拆分组件的边界
```

***

## 五、图标处理（禁止把图标名当文本渲染）

> **⚠️ 高频真实 bug**：菜单/按钮的图标字段常存成字符串名（如 `"dashboard"`、`"folder"`、`"alert"`），
> 若直接 `Span(icon_name, cls="nav-icon")` 渲染，浏览器会把图标名当**纯文本**显示，再被 `.nav-icon { width: 20px }` 截断，
> 与相邻标签重叠成 `dash仪表盘d`、`fold研发项目`。**这在 HTML 层完全合法（无报错、状态 200），需 pywebview 原生视觉质检（渲染后 DOM 检查，见 09-Check&Test&Debug/Test/03-smoke-and-delivery.md 测试项五）才能发现**，
> 是纯 HTML 无头审计（ui\_audit.py / ui\_headless\_verify.py）的盲区。

图标三种正确做法：

| 方案             | 说明                                                             | 推荐度 |
| -------------- | -------------------------------------------------------------- | --- |
| **内联 SVG（首选）** | 图标名 → SVG 字符串字典，用 `NotStr(SVG)` 注入；无外部依赖、可 `currentColor` 跟随主题 | ★★★ |
| Emoji          | 直接用 `"📊"` 等 Unicode 字符；零依赖但风格不统一、跨系统字形不一                      | ★★  |
| 本地字体图标         | 把 iconfont 的 `.woff2` 用 `@font-face` 本地引用                      | ★   |

**禁止**：把图标名字符串当文本直接渲染。

内联 SVG 标准写法（fasthtml）：

```python
ICON_SVGS = {
    "dashboard": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" '
                 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                 'stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/>...</svg>',
    # ... 其余图标
}

# 渲染：必须用 NotStr，否则 SVG 标签会被转义成 &lt;svg&gt; 文本
Span(NotStr(ICON_SVGS.get(icon, "")), cls="nav-icon")
```

配套 CSS（让 SVG 居中且不被截断）：

```css
.nav-icon { display: inline-flex; align-items: center; justify-content: center;
            width: 20px; height: 20px; flex-shrink: 0; }
.nav-icon svg { width: 20px; height: 20px; }
```

> **验收**：渲染 HTML 里应出现 `<svg`，且**不应出现**任何图标名裸文本（`dashboard`/`folder`/`alert` 等）。
> 纯 HTML 断言可查这两条，但视觉对齐需经 pywebview 原生视觉质检确认（见 09-Check&Test&Debug/Test/03-smoke-and-delivery.md 测试项五）。

***

## 六、常用布局模板

### 单栏布局（最常用）

```python
def layout(title, *body):
    return Div(H1(title), *body, cls="container")
```

### 侧边栏布局

```python
def sidebar(*items):
    return Div(*[Div(item, cls="nav-item") for item in items], cls="sidebar")

def main_content(*children):
    return Div(*children, cls="main-content")

# 使用
@rt
def index():
    return Div(
        sidebar("仪表盘", "数据管理", "设置"),
        main_content(H2("仪表盘"), P("欢迎使用")),
        style="display:flex; gap:20px;"
    )
```

### 表单布局

```python
def form_group(label, input_element):
    return Div(Label(label), input_element, style="margin-bottom:12px;")

@rt
def settings():
    return Form(
        form_group("API Key", Input(type="password", placeholder="sk-...")),
        form_group("模型", Select(Option("gpt-4"), Option("gpt-3.5"))),
        Button("保存", cls="btn"),
        style="max-width:400px;"
    )
```

### 铺满式 AI 助手面板（chatbot 风格）

右侧主内容区要**占满「视口宽 − 侧边栏」**，而对话框输入框保持居中悬浮（参考 WorkBuddy 式 chatbot）。常见错误是给主内容区设 `flex:none`（或不保留拉伸），导致宽度被内部 `max-width:720px` 的输入框卡片「收缩」，窗口越大右侧空白越大。

```css
/* 容器层：在 .app-layout(flex 横向) 里保持拉伸，占满可用宽度 */
.main-content:has(.agent-wrap) {
  flex: 1 1 auto;   /* 必须保留拉伸，不可设 none */
  min-width: 0;     /* 允许在 flex 容器内收缩，避免溢出 */
  height: 100vh;
  overflow: hidden;
}
.agent-wrap { width: 100%; height: 100%; display: flex; flex-direction: column; }

/* 仅输入框卡片限宽居中悬浮，容器仍铺满 */
.agent-input-card { max-width: min(720px, 100%); width: 100%; }
.agent-compose { margin-bottom: 48px; }  /* 输入框与页面下边沿留悬空间隙 */
```

> 要点：`:has()` 覆盖默认 `flex` 时**务必保留拉伸**（`flex:1 1 auto` + `min-width:0`），否则容器会被内部限宽卡片「拉窄」，右侧出现大面积空白。

***

## 七、界面参考

`examples/` 下的示例可按界面形态挑选参考：

| 示例                                  | 布局      | 交互                        | 参考价值                |
| ----------------------------------- | ------- | ------------------------- | ------------------- |
| `01-announcement-downloader/app.py` | 单栏      | 表单 + 搜索 + 分页 + 批量下载       | API 查询型标准界面（轻量范式）   |
| `FastShop/web_app.py`               | 电商后台   | 商品 / 购物车 / 订单管理              | 电商业务界面参照                |
| `FastBI/web_app.py`                  | 多页面     | 仪表盘 + 图表 + RAG 问答            | 数据分析型界面                |
| `FastMail/web_app.py`                | 三栏      | 文件夹/标签筛选 + 列表 + 详情        | 资源浏览型界面（列表-详情-侧栏筛选） |
| `FastERP/FastERP/web_app.py`         | 侧栏 + 主区 | 业务模块导航 + 表格 + 表单 + 状态流转   | 分层模块化业务系统的界面参照（layout.py 设计系统 + 按页面域拆模块） |

***

## 八、设计检查清单

* [ ] 页面结构清单已确定（② 架构设计产出，每页有哪些元素）

* [ ] 每个页面的布局模式已确定（单栏 / 上下分栏 / 侧边栏）

* [ ] 交互位置（`id`）已在页面结构清单中标出

* [ ] UI 方案已选择（内联 CSS / 自定义设计系统；若采用优先增强 AnswerUI，已确认 FastHTML >=0.15.1 与打包资产；Pico 已以 `pico=False` 关闭），设计系统已收敛到 `layout.py`

* [ ] 设计令牌已按本文档"审美取向"节内联的 frontend-design 方法论收敛（锚定主题→设计原则→token 系统→文案），未落入 AI 三俗默认（奶油底/近黑底荧光绿/报纸细线栏）

* [ ] 文案从用户视角命名、主动语态、失败/空态有指路（非卖惨、非道歉）

* [ ] 打包前检查清单中确认资源引用方式符合预期（CDN / 本地均可，由项目决定）

* [ ] ⑤ 编码后界面可带真实数据在浏览器中正常运行预览

* [ ] ⑥ 界面完善后通过 `ui_audit` / `ui_window_verify` / `ui_automate` 质检
