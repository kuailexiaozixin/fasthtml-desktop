# AnswerUI 参考（可选）

> **状态**：可选评估路线，不是本技能的默认 UI 依赖。接入前必须确认项目使用 `python-fasthtml>=0.15.1` / HTMX 4。
>
> 上游：[AnswerDotAI/answerui](https://github.com/AnswerDotAI/answerui)；浏览器包 `@answerdotai/answerui`，Python 包 `answerui-py`；许可证 Apache-2.0。官方文档：https://AnswerDotAI.github.io/answerui/
>
> 本技能不维护 AnswerUI 静态文档快照。运行时以已安装的 `answerui-py` 的 `doc(answerui.skill)` 为准；项目要最新文档时，先在自己的 venv 升级 `answerui-py`，再执行 live `doc()`。技能共享 venv 不自动升级 AnswerUI，以免破坏 FastHTML 0.14 示例。

## 适用边界

AnswerUI 用语义标记属性（如 `card`、`btn`、`stack`）加 CSS 变量与 cascade layers 提供样式，Python 构造器只是薄封装，输出仍是标准 HTML。它适合：

- 希望 HTML 保持语义化、可被其他框架复用的服务端渲染页面；
- 希望 CSS 通过变量和 `@layer` 定制，而不是堆 Tailwind 类名；
- 只需要少量原生 JS 行为（popover、tabs、copy 等）。

它不适合当前技能共享环境 `examples/.venv` 的 FastHTML 0.14.x 直接混用。若要在桌面产物中使用，需单独验证 FastHTML 0.15.1、HTMX 4 与 PyInstaller 资产收集。

## 两种入口

AnswerUI 的浏览器基础可以作为纯前端资产使用，不依赖 Python：

```bash
npm install @answerdotai/answerui
```

```js
import '@answerdotai/answerui/styles.css';
import { mountPopover } from '@answerdotai/answerui/floating.js';
```

`styles.css` 单独使用即可覆盖原生 `dialog`、`details`、CSS tooltip 等；需要 popover、响应式 navbar、tabs/toolbar/hover card、剪贴板时才分别引入 `floating.js`、`fit.js`、`interactions.js`、`copy.js`。服务端渲染页面用 `browser.js` 自动挂载并监听 htmx swap 后的新 DOM。Svelte 等框架也可以直接输出相同的语义标记，在组件生命周期内引入对应模块。

Python 侧见下方 FastHTML 用法；它只是同一套资产上的薄构造器，不是另一套样式系统。

## 安装与更新

在隔离的项目 venv 中：

```bash
python -m pip install -U "answerui-py" "pyskills" "python-fasthtml>=0.15.1"
```

在支持 pyskills 的 Python 内核中，每次都读取当前安装包：

```python
from pyskills import *
import answerui.skill

list_pyskills()        # 应能看到 answerui.skill
doc(answerui.skill)    # 读取当前安装的 answerui-py 的完整指南
doc(Btn)               # 查看具体组件的签名、变体与规则
```

维护要求：**在使用 AnswerUI 的项目开始前和发布前，先更新 `pyskills` 与 `answerui-py`，再以 `doc(answerui.skill)` 的实时结果为准。**

## FastHTML 最小用法

```python
from fasthtml.common import *
from answerui.all import *

app = FastHTML(hdrs=reg.hdrs(), ftrs=reg.ftrs())
rt = app.route

@rt("/")
def index():
    return Titled("AnswerUI", Card(Stack(H2("Hello"), Btn("Save"))))
```

需要内容哈希的静态资源路由时，使用：

```python
app = FastHTML()
reg.serve(app)
```

`reg.hdrs()` 内联样式与脚本；`reg.serve(app)` 注册 `/answerui/<hash>/...` 资源路由。桌面应用打包时优先使用 `reg.serve(app)` 或确认内联资产完整。

## 组件与定制

主要组件：

| 模块 | 组件/能力 |
| --- | --- |
| layout | `Stack`、`Cluster`、`Grid`、`Flow` |
| controls | `Btn`、`Input`、`Textarea`、`Select`、`Group`、`Affix`、`Toolbar`、`Copy`、`Switch`、`Checkbox`、`Radio`、`Range`、`Field`、`Fieldset` |
| surfaces | `Card`、`Inset`、`Disclosure`、`Accordion`、`Badge`、`Avatar` |
| status | `Alert`、`Toaster`、`Toast`、`Progress`、`Spinner`、`Skeleton` |
| overlays | `Popover`、`Dropdown`、`Dialog`、`Tooltip` |
| navigation/data | `NavBar`、`DataTable`、`SummaryList` |

定制入口：

- `reg.rule(':root { --hue: 150; --radius: 0; }', 'theme')`：全局主题；
- `Btn.rule('caps', 'text-transform: uppercase;')`：组件级规则；
- `Btn.variant('cta', '...')`：命名变体，之后可 `Btn('...', cta=True)`；
- `@hypelt`：把自定义组件接入注册表；
- `reg.elements`、`Btn.rules`、`Btn.variants`：运行时可检查注册内容；
- `demo(page)`：在 notebook/isolated iframe 中预览当前资产。

AnswerUI 默认把应用规则放在 `app` cascade layer，`utilities` 层最后覆盖；不要直接改 `styles.css` 来定制。

## 打包要点（Windows / PyInstaller）

隔离 spike 实测：FastHTML 0.15.x + AnswerUI 0.0.x 的 onefile 构建可以运行，但必须显式收集：

```text
--collect-data answerui
--collect-data fastlucide
--collect-submodules answerui
--collect-submodules uvicorn
--collect-submodules fasthtml
--add-data "<venv>/Lib/site-packages/fastlucide/_icons.py;fastlucide"
```

`fastlucide/_icons.py` 是运行时读取的数据文件，不是普通 import 模块；漏掉会抛 `FileNotFoundError`。打包后应启动一次 HTTP 冒烟，检查 `card`/`btn` 标记、`@layer` 与 AnswerUI 资产是否存在。

## 依赖

- Python：`python-fasthtml>=0.15.1`、`fastcore>=2.2.47`、`fastlucide`；Python `>=3.11`。
- 浏览器：`styles.css`、`fonts.css`（内置 IBM Plex）、`browser.js` 及按需的 `floating.js` / `interactions.js` / `fit.js` / `copy.js`；无 Tailwind 运行时依赖。
- 开发/文档：`numpy`、`scipy`、`matplotlib`、`pandas`（非运行时必需）。

## 配套生态

- **fastlucide**：AnswerUI 的图标层，是 Lucide 图标库的 FastHTML 包装。通常用 `SvgSprites`/`fastlucide.icons.spritesheet` 输出 SVG sprite，再通过 `<use>` 引用；`reg.ftrs()` 会返回包含已导入图标的 sprite sheet。图标是内嵌 SVG，不依赖外部 CDN。

## examples 当前 UI 栈

`examples/` 不是统一 UI 框架，不能用一个组件的取舍代表全部：

- 21 个示例显式关闭 FastHTML 默认样式头，使用自有 `LAYOUT_CSS`/局部 CSS/组件函数；
- FastBot、FastOffice、FastWiki 保留 FastHTML 默认样式头，并叠加自有 CSS；
- FastLegal 使用 MonsterUI（Tailwind/FrankenUI/DaisyUI 路线）；
- FastCMS 的少数帮助/文档页面额外引入 Tailwind CDN，主应用仍是自有 CSS；
- 当前没有示例使用 AnswerUI。

因此 AnswerUI 的接入应是新项目或迁移项目的可选路线，不应假设它能直接替换 examples 的共同设计系统。

