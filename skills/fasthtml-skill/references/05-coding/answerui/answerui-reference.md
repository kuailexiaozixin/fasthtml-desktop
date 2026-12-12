# AnswerUI 参考（优先增强 / 建议方案）

> **状态**：本技能在默认方案（FastHTML + HTMX + pywebview + Surreal + css-scope-inline + 图标三方案）之外**优先推荐的 UI 增强方案**。需要现成的语义化样式层与组件体系时，建议采用 AnswerUI；接入前确认项目使用 `python-fasthtml>=0.15.1` / HTMX 4。
>
> 上游：[AnswerDotAI/answerui](https://github.com/AnswerDotAI/answerui)；浏览器包 `@answerdotai/answerui`，Python 包 `answerui-py`；许可证 Apache-2.0。官方文档站：https://AnswerDotAI.github.io/answerui/ ；pypi：https://pypi.org/project/answerui-py/

## 官方文档（已纳入上游同步，勿手动维护）

本技能把 AnswerUI 官方 LLM 文档作为 `manifest.json → web_files` 同步，**随 `python scripts/sync_upstream.py --check / --ensure` 自动更新、与官方逐字一致**。组件 API、CSS 令牌、最佳实践等官方内容一律以这两份为准，本文件不再手抄：

| 本地文件 | 官方来源 | 覆盖内容 |
| --- | --- | --- |
| `answerui-llms.txt` | `https://AnswerDotAI.github.io/answerui/llms.txt` | 总索引：组件清单（layout/controls/surfaces/status/overlays/data）、最佳实践、非显然技巧、Browser foundation / Python components 子页索引 |
| `answerui-index.md` | `https://AnswerDotAI.github.io/answerui/index.md` | 官方首页：安装（npm/pip）、FastHTML 用法（`reg.hdrs()` / `reg.serve(app)`）、`reg.rule` / `Btn.variant` 定制、notebook 预览、pyskill（`doc(answerui.skill)`） |

> **维护纪律**：这两份是官方派生文件，保持与官方完全一致，不在本地改写；要查具体组件签名/变体/规则，优先 `answerui-llms.txt` 找模块 → 在装有 `answerui-py` 的 venv 里用 `doc(answerui.<mod>)` / `doc(<Component>)` 读实时文档。本技能共享 venv 不自动升级 AnswerUI，避免影响已跑通的示例（各 example 依赖声明为 `python-fasthtml>=0.12`、不锁版本，实际解析到的 FastHTML 版本随安装时点变化）。

## 适用边界（技能侧判断）

AnswerUI 用语义标记属性（如 `card`、`btn`、`stack`）加 CSS 变量与 cascade layers 提供样式，Python 构造器与浏览器资产一一对应，输出标准 HTML。它适合：

- 希望 HTML 保持语义化、可被其他框架复用的服务端渲染页面；
- 希望 CSS 通过变量与 `@layer` 做主题化定制；
- 需要少量原生 JS 行为（popover、tabs、copy 等）又不想引入重前端框架的场景。

**版本与打包建议**：AnswerUI 需要 FastHTML >=0.15.1 / HTMX 4，建议在满足该基线的项目中直接采用。技能 examples 的依赖声明是 `python-fasthtml>=0.12`（不锁版本），共享 venv 实测装到 0.15.x（2026-12-12 实测 0.15.2，官方 PyPI 已 0.15.3），已满足门槛；但 pinned 的上游示例快照源自 0.14.x 时期。因此接入 AnswerUI 前，先在项目隔离 venv 确认实际 FastHTML 版本 ≥0.15.1，并验证一次 HTMX 4 与 PyInstaller 资产收集即可。

**为何以 HTMX 4 为门槛（升级到 0.15.x 的行为差异）**：AnswerUI 依赖 HTMX 4 的 swap/partial 机制；FastHTML 从 0.15.0 起 `fast_app(htmx4=...)` 默认 `True`（加载 htmx 4.0.2，要求 Python >=3.11；`htmx4=False` 退回固定的 htmx 2.0.7）。迁移时有两处行为变化会让 0.14.x 的代码“静默改变”，采用 AnswerUI 或升级项目须留意：

- **属性继承默认关闭**：`implicitInheritance: false`，子元素不再继承父级的 `hx-target` / `hx-swap`，需显式写 `hx_target_inherited` / `hx_swap_inherited`。
- **错误响应不再换入页面**：FastHTML 在 htmx 的 `noSwap` 列表加入 `4xx` / `5xx`（htmx 自身默认仅 `[204, 304]`），错误状态不会被 swap 进页面。

0.15.1 新增 **Partial 系列**辅助函数（`Partial` / `Replace` / `Morph` / `Append` / `Prepend` / `Before` / `After` / `Clear` / `Delete` / `Partials`），官方推荐用它替代 `hx_swap_oob`；在 HTMX 4 路径下，AnswerUI 的 toast、clear、run_js 也已迁移到 `<hx-partial>`。`hx_swap_oob` 仍可用，既有 0.14.x 写法不会失效。

## 安装与实时文档（技能侧要点）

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

维护要求：**在使用 AnswerUI 的项目开始前和发布前，先更新 `pyskills` 与 `answerui-py`，再以 `doc(answerui.skill)` 的实时结果为准。**（更完整的安装/用法/定制示例见同步文件 `answerui-index.md`。）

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

需要内容哈希的静态资源路由时，`app = FastHTML(); reg.serve(app)`（自动注册 `/answerui/<hash>/...` 与 `fastlucide` sprite）。打包时优先 `reg.serve(app)` 或确认内联资产完整。语义标记写法（`Card(..., stack=True)`、`Btn(..., icon=True)` 等）与 `@layer` 定制细节见 `answerui-llms.txt`。

## 打包要点（Windows / PyInstaller）—— 技能特有，官方无

隔离 spike 实测：FastHTML 0.15.x + AnswerUI 0.0.x 的 onefile 构建可以运行，但必须显式收集：

```text
--collect-data answerui
--collect-data fastlucide
--collect-submodules answerui
--collect-submodules uvicorn
--collect-submodules fasthtml
--add-data "<venv>/Lib/site-packages/fastlucide/_icons.py;fastlucide"
```

`fastlucide/_icons.py` 是运行时读取的数据文件，不是普通 import 模块；漏掉会抛 `FileNotFoundError`。定位 Python 包内资产可用 `from answerui import assets`（返回 `styles.css`、`browser.js`、`fonts/` 所在目录的 `Path`），按该路径补 `--add-data` 更稳。打包后应启动一次 HTTP 冒烟，检查 `card`/`btn` 标记、`@layer` 与 AnswerUI 资产是否存在。

## 依赖（技能侧摘要）

- Python：`python-fasthtml>=0.15.1`、`fastcore>=2.2.47`、`fastlucide`；Python `>=3.11`。
- 浏览器：官方 npm 包自带 `styles.css` / `fonts.css`（内置 IBM Plex）/ `browser.js` 及按需模块；样式自包含，无需额外 CSS 框架。完整模块清单见同步的 `answerui-llms.txt`。

## 配套生态（fastlucide）

`fastlucide` 是 AnswerUI 的图标层，Lucide 图标库的 FastHTML 包装。通常用 `SvgSprites` / `fastlucide.icons.spritesheet` 输出 SVG sprite，再通过 `<use>` 引用；`reg.ftrs()` 返回包含已导入图标的 sprite sheet。图标是内嵌 SVG，不依赖外部 CDN。这也契合本技能「内联 SVG / Emoji / 本地字体图标」图标方案的首选内联路线。

## 相关

- CSS 框架选型与默认方案边界：`../ui-design.md`（Step 2；本技能默认关闭 Pico、走自研 `layout.py`）
- 官方同步文件：`answerui-llms.txt`、`answerui-index.md`（由 `manifest.json → web_files` 自动维护）
