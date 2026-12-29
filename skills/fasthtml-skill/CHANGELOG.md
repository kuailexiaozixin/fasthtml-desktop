# 变更记录

## 2.1.2 (2026-12-29)

### 变更
- npm 版本推进至 2.1.2（2.1.1 之后）；内容与 main-tip 一致（08-delivery 体积纪律/三层证据法/两道闸已含）。
## 2.1.0 (2026-12-22)

### 变更
- **上游参考文档同步 + 版本号统一 2.1.0**：`sync_web_files` 同步 3 个官方 web 文档源（fh-pyinstrument `core.md`/`index.md`、answerui `llms.txt`），`manifest.json` 对应 pin 更新（e1c4381→5dfb461、1d6b9f2→11d4a8d、4aedf21→9e3ff28）；版本号统一为 2.1.0（`SKILL.md` frontmatter / `package.json` / release tag / npm 包）。
- **静态 SPA 托管 + 反向代理配方补入（实测 0.15.5）**：`references/05-coding/fasthtml-fastapi.md` 新增"混合前端"节——用 `fast_app(pico=False, default_hdrs=False, routes=[Mount('/assets', StaticFiles(...)), 精确 Route 挂 PWA 根文件])` 原样托管已编译 Vite/CRA 产物，`fasthtml.proxy.proxy_routes` 转发 `/api`/`/webui`/`/ws` 到后端，`@rt('/')` 返回注入外壳 DOM 的 HTML；写明 **`proxy_routes` 前缀剥离语义**（`prefix/path`→`target/path`，target 须带前缀，附三种前缀的 target 写法表与"后端404先查前缀"排障），以及"在 `#root` 外注入 DOM 不被 React 覆盖"的通用手法。`SKILL.md` 架构节把"禁用静态 HTML 入口"铁律改为"新建项目 SSR + 托管既有静态产物是合法混合形态"，HARD-GATE 补 `doc(fasthtml.skill)` 的 pyskills 前提与无 pyskills 时的 `print(sk.__doc__)` 降级（实测 `fasthtml.skill.__doc__` 有完整 compact guide，doc() 用法本身正确）。
- **引入 AdvancedDiskCleaner 桌面对照示例并纳入同步**：`manifest.json` 新增第 27 个源 `Asform-Dev/Advanced-Disk-Cleaner`（pin `b228d16`、local_dir `examples/AdvancedDiskCleaner`、license 标 `NO-LICENSE`），经 `sync_upstream.py --force AdvancedDiskCleaner` 真实同步 4 个源文件并逐字校验 blob SHA 与上游一致；`examples/README.md`（定位 / 可借鉴要点 / 总览表）、`SKILL.md`、`README.md`、`THIRD_PARTY_NOTICES.md` 同步登记该示例。它是本例库唯一的 FastHTML+pywebview 桌面形态，无 License、含多处反模式，定位为对照参考、勿直接复用代码。
- **pywebview 内容迁移至独立技能、定位收敛为 Web 应用**：技能从「FastHTML + pywebview 桌面壳」调整为 FastHTML Web 应用技能（正向表述）。原生窗口相关文档与脚本移交独立技能维护；Web 页面 CSS/DOM 质检判据保留在本技能。本技能侧：质量门禁主线由原生窗口质检改为 headless（ui_audit / ui_headless_verify），release_gate.py 第 4 门改调 ui_headless_verify.py，Web 骨架入口改为 uvicorn Web 服务，模板依赖去掉 pywebview，元数据/术语表/排障/架构图全面 Web 化。历史条目按 append-only 保留。
- **本地布局与交付范围收敛**：仓库根目录成为唯一源码位置，删除本地 `skills/` 发布副本；本技能只交付 FastHTML 开发与源代码一键启动，不再包含可执行文件构建指引。对齐版本号（`package.json` 2.0.16、技能版本 1.17.22）。
- **移除 FastFactoring 示例源**：上游仓库 `predictivelabsai/FastFactoring` 返回 HTTP 404（已下线/转私有），从 `manifest.json` 的同步源中彻底移除并删除本地快照；`examples/README.md`、`SKILL.md` 中相关引用与「25 个/25 源」口径同步更正为 24。其余 24 个源与 3 个 web 文档源不变。
- **台账指纹基线对齐**：保留源的 `snapshot_sha256` 更新为本地实测（抽样验证本地内容与各源 pinned tree 实质一致）；`venv.python` 由失效的 3.13.14 路径更正为本机 3.13.18；修正后 `python scripts/sync_upstream.py --check` 全部「已是最新」、退出码 0。
- **打包文档补强**：`deep-dive.md` 增补 Nuitka 极限编译优化、32/64 位权衡与 Inno Setup 商业级安装包封装，`02-build-commands.md` 增补 DLL 体积足迹分析（均标注为可选商业级增强，不改 `--onefile` 铁律）。
- **Web 应用安全专题**：新建 `references/05-coding/security.md`，基于 FastHTML 官方 OAuth 文档与 `fasthtml-example`（oauth_example/passkey/image_app_session_credits）权威源码系统整理——安全设计工作流、OAuth 两条路线与 `OAuth` 类/`get_auth`/五铁律、session 签名语义（签名防篡改不加密）、`Beforeware` 鉴权 + `xtra()` 行级隔离、OAuth `state` 与 passkey challenge 防 CSRF/重放、FT 转义与 `NotStr` 慎用、密钥环境变量外置、四类安全回归用例；标注 legacy 示例警示与本地 EXE 的适用边界。`05-coding/INDEX.md`、`16-non-functional.md`、`SKILL.md` ⑤ 三处登记协同。
- **fastsql 语料纳入自动同步**：fastsql（SQLAlchemy V2 的 MiniDataAPI 实现）无 llms.txt 也无 pyskill，改将其官方 gh-pages 的 `core.html.md` / `index.html.md` 经 jsdelivr 镜像（`cdn.jsdelivr.net/gh/...`，已核验与官方 blob 逐字一致，规避 raw.githubusercontent 网络不可达）登记为 2 个 `web_files` 源，本地落 `references/05-coding/fastsql/`；`fasthtml-doc-sources.md` 增"生态库 LLM 语料（数据层）"表统一登记 fastlite/fastsql，web_files 增至 8 源。
- **FastHTML 设计哲学补入（About 区四页）**：核实官方 About 区 Vision/Foundations/Technology/Components 四页（无 `.md`、不在 llms.txt 索引，按需 webfetch 抓取），把此前技能缺失的"为什么这样设计"就近补进已有文档——`01-system-context.md` 加"设计哲学"（no compromise / scale down-up / 两类工具陷阱 / 四基石）、`integration-patterns.md` 加"超媒体范式"（API vs 超媒体 / HTMX 四约束 / 片段 / 与桌面壳关系）、`fasthtml-doc-sources.md` 加 About 页来源表 + FT 组件哲学（为何弃模板 / FT 结构 / UI 库生态 / h2f 技巧）。四页无 `.md` 源可同步，故不登记 web_files，改为标注 URL + 抓取时点。
- **Pico 关闭口径精确化**：`deep-dive.md`、`ui-design.md` 补充关闭 Pico 的三个易错点——只有 `pico=False` 能单独关 Pico、传 `hdrs=` 只是追加不移除、`default_hdrs=False` 会连带关掉 HTMX；并注明 Pico 来源为未固定的 `@latest`（0.14.12 `@anyblades/pico`→0.14.31 `@sveti/blades`），需可复现时应固定版本自行引入。
- **HTMX 4 基线差异补入**：`answerui-reference.md` 版本段补充 FastHTML 0.15.x 从 HTMX 2 切到 HTMX 4 的两处行为变化（属性继承默认关闭、4xx/5xx 加入 `noSwap`）与 0.15.1 的 Partial 系列辅助函数，呼应 AnswerUI 的 0.15.1/HTMX 4 门槛与技能 0.14.x 基线差异。
- **请求时才暴露的错误补入**：`ft-handlers-typing.md` 新增"请求时才暴露的错误"一节（`fasthtml.svg` 导入位置、`Titled("")` 空 h1、`serve()` 重启≠浏览器刷新需 `live=True`），并点明 `.to()` 路由引用改名不断链的收益；原 §六~§八 顺延为 §七~§九。
- **交付形态选型边界**：`01-system-context.md` 新增"单文件 HTML vs 桌面 EXE"对照表与判据，明确技能桌面 EXE 的隐含前提（业务确实需要 Python 后端），纯展示/离线转发场景不必套 EXE 流程。
- **Vercel 云部署独立专题**：新建 `references/vercel-cloud-deploy.md`（第三种交付形态），整理 Vercel 官方文章/模板/changelog、Answer.AI 发布文与 `todos-vercel`/`tinyredis` 等一手资料——三形态对照、零配置部署工作流（顶层 `app`、入口文件、`SESSKEY` 环境变量、外置存储）、关键约束与坑（只读文件系统、CDN/CSP、WS 期限、HTMX 版本）、官方资源；标注云端形态未经本机实测。`01-system-context.md` 选型边界改为三选一并指向该专题，`SKILL.md` 备选交付形态同步登记。
- **references 失效/过时内容修正**：全量核测 76 个外链（48 个真实外链）——`fastlite-llms.txt` 的 Docs 链接 `index.html.md` 已 404，改由官方 `llms.txt` 同步修复为 `index.md`，并把该源**新增到 `manifest.json → web_files`（`fastlite-llms-index`，pinned `6dd2ec8004c2`）纳入自动同步**，防止再次过时；`answerui-reference.md` / `ui-design.md` 中"技能基线 0.14.x"的过时陈述改为准确口径（examples 依赖 `>=0.12` 不锁版本、共享 venv 实测 0.15.2、官方 PyPI 0.15.3、pinned 快照源自 0.14.x 时期），保留版本变更史实陈述不动。
- **手写文档防过时纪律**：`fasthtml-doc-sources.md` 末段"按技能策略过滤不采用的行"是移除行过滤后的过时残留，改为"与官方逐字一致、不过滤"；新增"防过时维护纪律"——官方派生文件必须登记 web_files 自动同步、手写文档用引用式表述/实测时点替代裸版本硬编码、最低兼容版本与历史史实不随升级改写。
- **清理版本硬编码**：`03-environment.md` 基础依赖去掉写死的下限（`python-fasthtml>=0.6.0` / `pywebview>=5.0` 等），改为动态安装 + `uv.lock` 锁版本；`pywebview-shell.md` / `SKILL.md` / `cross-platform.md` 中陈述"当前/适用范围"的版本号改为引用式（实测命令 / manifest / 时点标注），保留正文逐条"实证 X 版本"的可追溯证据标注不动。
- **离线自包含四铁律**：`deep-dive.md` 离线段补入四条硬前提（CSS 内嵌、不引外部字体、`pico=False`、系统字体栈）与字体本地化警句（`@font-face` + `--add-data`，禁用 CDN 字体）。

### 新增
- **单文件 HTML 导出独立专题**：新建 `references/single-file-html-export.md`，收拢并展开"单文件 HTML"备选交付形态——交付形态对照表与判据、导出配方、离线自包含四铁律与字体本地化警句、与 EXE 主线的关系及来源。`01-system-context.md` 的选型边界段、`deep-dive.md` 的离线四铁律段剥离原文、改为指向该专题的链接；`SKILL.md` ⑨ 交付新增"备选交付形态"登记。
- **导出方法升级为实测方案**：`single-file-html-export.md` 的配方从手工 `to_xml()` 示意改为**实测跑通的通用方案**——TestClient 爬真实渲染 + 抽取 `hx-*` + 通用点击拦截器的完整可运行导出器；本机 FastHTML 0.15.2 + 本地 Edge 真机点击回路 PASS、`hx-post`/多 target 通用性 PASS、导出文件零外部引用。附实测发现的两个坑（`NotStr` 富文本转义、带查询串 URL 需归一）。验证全程复用本地已装 Edge，未下载任何浏览器。
- **新增两个示例源**：`FastPassword`（密码与凭据管理，Apache-2.0）与 `FastSkills`（Agent 技能目录，MIT），已从上游同步本地快照并生成启动器；示例总数 24 → 26，`examples/README.md` 补「可借鉴要点」与总览两行，`SKILL.md` 口径同步更正。
- **`fasthtml-llms.txt` 恢复官方完整原文**：移除 manifest 中的 `strip_lines_containing` 行过滤（原过滤 `css-scope-inline` 等行），本地派生副本不再裁剪官方索引，pinned 由 `1f8d7c0c78b9` 更到 `5e4e88f18eec`。
- **明确不使用 Pico CSS**：`SKILL.md` 与 `ui-design.md`、`deep-dive.md` 注明本技能默认关闭 Pico（`pico=False`），样式走自研 `layout.py` 设计系统 + 内联 CSS；`deep-dive.md` 的离线示例补 `pico=False`。官方同步文档（`fasthtml-llms.txt` 等）不做技能侧改写。
- **AnswerUI 定位上调**：`answerui-reference.md` 由「可选评估路线」改为默认方案之外的**优先增强 / 建议方案**，保留版本门槛与打包事实，去掉贬低性表述。
- **共享 venv 重建**：`examples/.venv` 原基于失效的 Python 3.13.14，按 `manifest.json` 的 `venv.python` 用本机 3.13.18 重建；62 个依赖全部安装并写入 `.deps.sha256`，40 个模块导入核验通过（39/40 + 补装 pymupdf 后全绿）。
- **新项目启动器冒烟测试**：FastPassword / FastSkills 以 SQLite 模式经启动器同款 `uvicorn app:app` 起服务，首页与 `/api/docs` 均 HTTP 200（FastSkills seed 载入 482 条、FastPassword schema 就绪），测试用临时 DB 已清理。
- **历史痕迹清理**：移除 `manifest.json` 的 `retired_sources` / `_maintenance` 过程性字段；`README.md`、`SKILL.md`、`sync_upstream.py` 中写死的 Python 版本改为引用 `manifest.json` 的 `venv.python`，不再残留「由 X 更新为 Y」式叙述。修改记录统一由本 CHANGELOG 承载。

### 重命名
- **技能更名 `fasthtml-desktop` → `fasthtml-skill`**：本地安装目录、SKILL.md `name`、仓库 URL、npm 包名（`dsh-fasthtml-desktop` → `dsh-fasthtml-skill`）、`skills/` 发布目录（发布树内）、`index.js`/`cordis.patch.yml`/README/contributing 及全部 references/scripts/templates 的技能身份引用统一更新（CHANGELOG 历史条目保持原样，如实记录旧名）。

### 新增
- **AnswerUI 官方索引纳入同步机制**：`manifest.json → web_files` 新增 `answerui-llms-index`（官方 `llms.txt`）与 `answerui-docs-index`（官方 `index.md`），随 `--check/--ensure` 自动更新、与官方逐字一致；`answerui-reference.md` 精简为技能侧定位/版本门槛/打包要点 + 指向同步文档的索引，官方内容不再手动维护。

### 清理
- **垃圾清理**：删除技能目录内 `__pycache__`（4 处）与 `.pytest_cache`（1 处）等运行缓存。

### 提示
- `gh api` 依赖 `GH_TOKEN`；已将本机 token 固化到用户级环境变量，新终端/重启 Loomy 后自动生效。

## 2.0.3 (2026-11-27)

### 修复
- **DSH npm 包未包含技能内容**：此前 npm tarball 只带根级元文件，`skills/fasthtml-desktop/`、templates 与 references 均缺失；现调整 `files` 白名单和 `index.js` 的 `resourceBase`，npm 包可自包含技能。
- **bootstrap 生成器未充分使用模板**：改为消费 `.env.example`、`.gitignore`、`pyproject`、`dev_main`、requirements、README、启动器与 hook 模板；生成的 Python 文件统一 UTF-8 无 BOM。
- **嵌套包模板错误**：修正蓝图 `main.py` 的 `str/Path` 混用，平铺与嵌套包项目均可启动。
- **依赖与入口约定**：生成依赖补充 `requests`；启动器默认镜像改为可用的 Aliyun；移除未使用的 calculator 样例和 inline-css 模板。

## 2.0.1 (2026-11-10)

### 修复
- **`sync_upstream.py --ensure` 在全新安装下崩溃**：`replace_example()` 对尚不存在的 `examples/<Name>/` 目录直接调用 `rename()`，抛 `FileNotFoundError`，导致「首次使用自动拉取上游快照」在干净环境（仓库新克隆 / npm 新安装）完全不可用。现改为：目录不存在时跳过「备份 / 恢复」步骤，直接建目录拷入；空 stage 回滚分支同样加守卫。
- **`--help` 会触发完整同步**：原 `-h / --help` 未处理，等同无参数执行完整 `--ensure`（会真的下载 25 个快照）。现补 `USAGE` 并提前返回 0。
- `tarfile.extractall` 增加 `filter="data"`（Python ≥3.12），消除 3.14 默认行为变更告警并拒绝危险路径。

### 变更（npm 分发包口径与 Git 仓库对齐）
- **npm 包不再内置 25 个上游示例快照**：`examples/` 只随包发布 `README.md` + `check_deps.py` 占位，首次使用执行 `python scripts/sync_upstream.py --ensure` 自动拉取（25 源见 `manifest.json` → `sources`）。
- 包体积：解包 **64.9 MB → 约 1.48 MB**，文件数 **2771 → 181**，压缩包 **31.7 MB → 约 0.49 MB**（`npm pack` 实测：tgz 516,204 B / unpacked 1,550,274 B / 181 files）。
- `.npmignore` 增加 25 条 `examples/<Name>/` 排除规则；`package.json` 的 `files` 由目录 `"examples"` 收窄为 `examples/README.md`、`examples/check_deps.py`（`files` 允许列表优先于 `.npmignore`）。

## 2.0.0

### 变更（DSH Cordis Bundle 元数据）
- 对齐 DSH bundle 规范：`dsh.bundle.patch` → `cordis.patch.yml`；新增 `icon.svg` 与 `locale/{en,zh}.json`。
- `peerDependencies` 对齐运行期：`@deepseek-ai/dsh-skill ^0.2.2-rc.1`、`@deepseek-ai/cordis ^4.1.0`。


## 1.14.2 (2026-10-21)

### 修复
- **补齐漏上传的 3 张 liquidround 截图**（v1.10.0 同步时遗漏）：`reverse-mergers-overview-desktop.png`（修复 user_guide.md 第 180 行失效图片链接）、`reverse-mergers-spac-comparison-desktop.png`、`reverse-mergers-canadian-import-mobile.png`。

## 1.14.1 (2026-10-21)

### 变更
- **参考文档更名**：`fasthtml-llms-ctx.txt` → `fasthtml-llms-ctx-full.txt`，与官方 https://www.fastht.ml/docs/llms-ctx-full.txt 命名对齐。
- **参考文档内容同步**：更新为官方最新全量版（364,799 字节），含顶部 21 条文档索引、HTMX 配置项补充、MonsterUI API 更新（FrankenRenderer/ScrollSpy/LoaderButton/ToggleBtn 等）。
- **引用更新**：SKILL.md / README.md / contributing.md / INDEX.md / ft-handlers-typing.md 共 8 处引用同步更名。
## 1.14.0 (2026-10-16)

### 新增
- **examples/ 新增 2 个参考实现（23 → 25）**：`FastCRM/`（销售 CRM，端口 5006，SQLite 离线可用，AI 助手 BYOK）与 `FastDataGov/`（数据治理平台，端口 5062，PostgreSQL，多数据平台适配器）。两者均来自 Predictive Labs（`predictivelabsai`），MIT 许可。
- **examples/README.md 登记**：新增两项目「可借鉴要点」章节（FastCRM 6 条 / FastDataGov 6 条）与总览表行（无启动脚本，`python web_app.py` / `python main.py` 入口）。
- **README.md**：参考实现计数 23 → 25（3 处），来源段 MIT 项目数 18 → 20，业务场景补充 CRM、数据治理。
- **THIRD_PARTY_NOTICES.md**：MIT 许可列表并入 FastCRM / FastDataGov。

## 1.13.0 (2026-09-29)

### 修改
- **examples/ 目录整体替换为 FastOffice 套件 23 项目**：原 20 示例（01-Bricksmith … 20-FastHelpdesk）清除；新目录为 FastOffice 套件原样迁移（FastAccounts / FastBI / FastBot / FastCLM / FastCal / FastDPS / FastDocs / FastDrive / FastERP / FastFPA / FastHRM / FastLegal / FastMail / FastMeet / FastOffice / FastPE / FastSheets / FastShop / FastSlides / FastSurvey / FastVC / FastWiki / liquidround），未做 pywebview 桌面壳、未做启动器规范改造、未做 SQLite 化，运行形态为浏览器模式 + 共享 .venv。
- **.venv 随迁**：FastOffice\.venv → examples\.venv（Python 3.13.14）；examples 与 FastOffice 两侧 40 个启动脚本共 160 处 venv 路径重定向（examples 用相对 %~dp0..\.venv，FastOffice 指向 examples\.venv）；启动说明.md 同步。
- **examples/README.md 按原标准重写**：定位声明 / 端口表 / 总览表（业务·技术路线·依赖·入口）/ 验证状态 / 启动器策略（现状与目标）/ 23 逐项目章节 / 跨示例可复用设计模式。
- **迁移补全（与仓库完全一致）**：恢复迁移时排除的 `.sesskey` 与演示数据（FastBot/FastCLM/FastCal/FastHRM/FastLegal/FastOffice/FastPE/FastSurvey/liquidround 的 screenshots/output 共 112 项），examples 各项目与 FastOffice 逐文件一致（残留差异 0）。
- **venv 依赖修复**：liquidround 核心模块（`utils/auth.py` 等 6 文件）import psycopg2，补装 psycopg2-binary 2.9.13（此前 venv_audit 卸载判断遗漏核心模块）。
- **旧示例引用全面修正**：SKILL.md（2 处）、project-structure.md（2 处）、module-design.md（1 处）、ui-design.md 界面参照表（换为 FastERP/FastBI/FastMail/FastShop）、01-need-discovery.md、04-project-init.md；技能 README 目录树与来源段更新为 23 项目；THIRD_PARTY_NOTICES.md 重写为 23 项目许可证总表（18 MIT / 3 Apache-2.0 / FastLegal AGPL-3.0 / FastWiki 无声明）。
- **失效工具处置**：`scripts/sync_examples.sh` 移除（针对原 01-20 上游拉取，迁移后失效）；`scripts/gen_launchers.py` 头部标注待启动器改造时重写清单；`genui-hypermedia-reference.md` 头部标注所引示例已移除。
- **examples/README.md 重写为逐项目可借鉴要点**（v3，最终形态）：23 个项目各一节，每节「业务定位 + 3-6 条可借鉴要点（指向真实模块路径，实测核验）」，共 98 条；启动方式与端口仅出现一次（总览表）；验证状态与启动器现状/目标各一段。README 核心价值回归「可借鉴要点」，辅助信息去重。
- **FastOffice 原目录移除**：examples 为唯一家（23 项目 + 共享 .venv + 完整数据），FastOffice 及其 `_assets\_tmp` 备份/脚本一并删除；备份信息见本条目「备份与回滚」。

### 验证
- 全量 import 20/20 通过；FastERP / FastShop / FastBot / FastWiki 真实启动 HTTP 200；启动-FastERP.bat 完整链路（相对路径解析 → 启动服务）HTTP 200。

### 备份与回滚
- 原 20 示例完整备份：`C:\Users\贺新\AppData\Roaming\WPS 灵犀\serverdir\user_skills\FastOffice\_assets\_tmp\examples_backup_20260929_221435\`（含原 README.md 与全部子目录）。
- 迁移脚本：`FastOffice\_assets\_tmp\migrate_examples.py`（备份→清除→复制→README）。
- 回滚：将备份目录内容复制回 examples 即可恢复迁移前状态。

## 1.12.0 (2026-09-17)

### 重构
- **「架构约束（选型前必读）」并入 ② 架构设计**：删除 SKILL.md 独立章节，内容内联为「铁律（架构选型：服务端渲染约束，选型前必读）」，置于 ② 架构分层铁律之前——FastHTML 服务端渲染本质（磁盘无静态 HTML 入口）、禁用依赖静态 HTML 入口的工具（注入式质检 / /live 热重载 / SSR 预渲染）、正确路径是真实渲染引擎驱动（ui_window_verify / ui_automate / ui_audit）。至此 SKILL.md 全部规则并入工作流①→⑨，无任何独立规则章节。

### 修改
- **SKILL.md frontmatter 补 `license: MIT`**：对齐 Agent Skills 开放规范（agentskills.io）与 `gh skill publish` 校验项（license 为推荐字段），version 升至 1.12.0。
- **README 安装章节新增 `gh skill install` 方式**：本仓库为 root-level 单技能仓库（`*/SKILL.md`），符合 `gh skill` 发现约定（`skills/*/SKILL.md`、`skills/{scope}/*/SKILL.md`、`*/SKILL.md`、`plugins/{scope}/skills/*/SKILL.md`），支持 `gh skill install / list / preview / update --pin`。

### 验证
- gh skill 发布合规逐项核验通过：name `fasthtml-desktop` 符合 kebab-case 命名规则且与目录名（仓库名）匹配；description 存在；license 已补；无 allowed-tools 数组问题；无 metadata.github-* 安装元数据残留；SKILL.md 261 行 < 500 行建议上限。
## 1.11.0 (2026-09-17)

### 重构
- **SKILL.md 铁律融入工作流**：删除独立章节「必须遵守的铁律（最高优先级）」「命令代执行规则」「代码与结构原则（架构分层铁律 / TDD 铁律）」，全部内容内联到对应工作流步骤——② 架构设计（架构分层/模块化业务域优先/数据模型状态机前置/接口契约落 pytest）、③ 环境准备（环境先行/venv/依赖管理分级/命令代执行/命令超时）、④ 项目初始化（bootstrap 铁律/一键启动器全规则）、⑤ 编码（编码铁律/TDD 红绿重构/修改后验证纪律）、⑥ 界面完善（机器视觉质检门禁）、⑦ 质量门禁（pytest 非零阻断/冒烟健康端点）、⑧ 打包（onefile/hidden-import/DRY-RUN/服务启动时序）。SKILL.md 成为纯工作流驱动文档：读到哪步执行哪步规则，无分散章节。
- **references 按工作流①→⑨编号重组**：
  - ① `01-need-discovery.md`（不变）
  - ② `02-architecture/`（原 architecture/ 18 章 + module-design.md）
  - ③ `03-environment.md`（新建：从原 04-agent-execution-and-env.md 拆出环境部分）
  - ④ `04-project-init.md`（原 launch-standard-deliverable.md + 项目初始化流程）
  - ⑤ `05-coding/`（project-structure / ui-design / pywebview-shell / integration-patterns / ft-handlers-typing / fasthtml-fastapi / execution-and-env / fasthtml-refs / pywebview-examples）
  - ⑥ `06-ui-polish.md`（新建：界面完善流程 + 机器视觉质检分工）
  - ⑦ `07-quality-gate/`（原 09-Check&Test&Debug/）
  - ⑧ `08-packaging/`（deep-dive + cross-platform + 原 packaging/ 7 章）
  - ⑨ `09-delivery.md`（新建：交付清单要点 + 双用途 README）

### 修改
- 全部文件引用路径更新为重组后路径（references 内部、SKILL.md、docs/troubleshooting.md、scripts/build_cross_platform.py、README.md、contributing.md、templates/shared/launcher.py、examples/*/launcher.py、pywebview-examples 注释）。
- `02-architecture/INDEX.md` 新增模块设计导航；`08-packaging/INDEX.md` 新增 deep-dive/cross-platform 总览。

### 清理
- 删除 `references/04-agent-execution-and-env.md`（拆分为 03-environment.md 与 05-coding/execution-and-env.md）。
- 删除空的 `references/packaging/` 目录（文件已并入 08-packaging/）。
## 1.10.0 (2026-09-17)

### 重构
- **SKILL.md 工作流重构**：② 架构设计合并原 ②-α 功能模块设计（删除 ②-α 独立步骤），任务扩展为「定骨架（几层/哪几个业务域/域间依赖方向）+ 定域内细节（每域功能清单/接口契约/数据流）+ 数据模型与状态机前置 + 界面设计活动（信息架构/布局决策/设计系统选型）」，产出物首位为表结构清单 + 状态机定义，接口契约直接落 pytest 骨架文件（契约/测试/实现同步演进）。
- **步骤⑤⑥ 语义与顺序调整**：原 ⑤ 界面设计（纯界面原型）→ 新 ⑤ 编码（界面与业务一体，按 ② 分层骨架与页面结构清单编码，不制作独立原型文件）；原 ⑥ 编码 → 新 ⑥ 界面完善与视觉质检（逐页打磨观感 + ui_window_verify / ui_automate / ui_audit 机器质检）。
- **不制作原型**：删除「先原型后业务」两段式工作流——服务端渲染下界面即路由函数返回的 HTML 片段，设计活动并入 ②，界面与业务同步演进（参照 examples/04-FastERP/）。

### 修改
- `references/05-project-structure.md`：标准项目结构改为**分层模块化**（`web/` 表示层 + `services/` 业务域包 + `db.py` 数据层），不再提及扁平包；模块划分改为**业务域优先**（sales/purchasing/inventory/accounting 第一维度，auth/config/errors 技术横切第二维度）。
- `references/02-module-design.md`：定位改为「② 架构设计阶段内使用」；新增**业务域优先命名模板**（业务域视角示例表，与技术视角示例并存）。
- `references/03-ui-design.md`：整体重写——由「原型驱动」改为「界面设计」方法论：设计活动（信息架构/布局决策/设计系统选型）在 ② 完成；界面实现与完善（⑤/⑥）；保留 frontend-design 五步方法论、图标处理、布局模板、反模式校准全部内容；新增设计系统收敛到 `layout.py`（参照 FastERP `web/layout.py`）。
- `SKILL.md` 架构分层铁律：模块化表述升级为**业务域优先**，显式引用 `examples/04-FastERP/fasterp/`。

### 清理
- 删除 `templates/prototype-app.py.tmpl`（UI 原型模板，工作流不再制作原型；无脚本引用）。

## 1.9.1 (2026-09-17)

### 清理
- 清除文档中的历史演进残留（技能修改/文档变动/文件迁移类表述）：
eferences/07-integration-patterns.md 删除「原四个技能」指代；
eferences/launch-standard-deliverable.md 删除「旧 sync_launchers.py 已废弃」「旧版 启动.bat」历史叙事；
eferences/fasthtml-refs/genui-hypermedia-reference.md 的「现状（2026-08 修正）/早期方案/本技能后期」改为现状描述；
eferences/09-Check&Test&Debug/Check/02-ui-audit.md 的「旧版漏检」改为中性能力表述。历史变更统一只在本文件记录。
- 删除根目录历史快照 SKILL.md.bak.20260901-152817（对应 1.9.0 重构，已在本文件记录）。

### 修改
- 
eferences/launch-standard-deliverable.md 章节与条目统一编号：顶层章节改为「一、场景分叉铁律 / 二、通用规则 / 三、启动器 A / 四、启动器 B / 五、方法论小结」，通用规则 9 条、启动器 A 4 条条目顺序编号。

## 1.9.0 (2026-09-01)

### 重构
- **SKILL.md「完整工作流」与「分步执行详解」合并为单一连续章节**：解决 LLM 在执行技能时读完「完整工作流（最低执行清单）」后即直接执行、略过/跳过分步执行详解的问题。现在每个步骤（①→⑨）统一以正文段落呈现，内联**必读参考、复用要点、产出物、验收标准**，须读完并执行完本步骤全部内容后再进入下一步，不得跳过任一字段。

## 1.8.0 (2026-08-31)

### 新增
- **代码与结构原则新增「TDD 铁律（测试驱动开发，必须）」章节**：明确红-绿-重构循环（Red→写失败测试 / Green→写最少代码让测试通过 / Refactor→优化结构且测试仍全绿）、核心原则（测试先行 / 小步快跑 / 测试即文档 / 回归保障）、好处（代码质量 / 设计更优 / 减少调试 / 重构有信心 / 需求清晰），并与本技能工作流衔接：test-first、Prove-It、pytest 只管逻辑、全量 pytest+HTML 审计非零即阻断。

### 重构
- **SKILL.md「工作流融合」重构**：删除独立的「目录结构与主题路由」路由章节与「各步骤产出物清单」表格（路由表/清单表易分叉、易被略过），将五目录参考文件（`architecture/` 18 章、`fasthtml-refs/` 4 文件、`packaging/` 8 文件、`pywebview-examples/` 59 脚本、`09-Check&Test&Debug/` 12 文件）的「文件→用途→查阅时机」及产出物/验收标准**全部内联到工作流 ①→⑨ 对应步骤**（新增「分步执行详解」小节），以工作流为唯一可靠主线。

## 1.7.0 (2026-08-30)

### 新增
- **架构分层铁律（表示层-业务层-数据层）**：SKILL.md 新增"代码与结构原则 > 架构分层"章节，明确三层分层、依赖单向自上而下、禁止跨层调用；强调模块化、关注点分离、高内聚低耦合。
- `references/05-project-structure.md` 新增"架构分层与模块化"章节：三层职责、模块化拆包（auth/billing/report）、数据访问收敛 Repository 模式。
- 强化 `references/architecture/INDEX.md` 与各架构章节，统一架构分层表达。

### 修改
- 更新 `SKILL.md`：架构分层铁律指向 `references/05-project-structure.md`、`references/architecture/INDEX.md`、`references/02-module-design.md`。

### 清理
- 移除 `references/fasthtml-refs/` 下无许可证声明的第三方 llms 上下文文件（`faststrap-llms.txt`、`monsterui-llms-ctx.txt`），保持合规。

## 1.6.0 (2026-08-24)

### 新增
- `references/03-ui-design.md` **完整内联 frontend-design 设计方法论**（fasthtml 上游捆绑方法论，Apache 2.0 授权）：锚定主题、设计原则（Hero 是论点 / 排版承载个性 / 结构即信息 / 刻意动效 / 复杂度匹配愿景 / 慎重文案）、两遍流程（token 系统 → 评审 → build）、克制与自我批评、文案写作五步，产出直接映射 FastHTML `Style()` 与组件，技术栈无关。
### 修改
- `SKILL.md` 路由表：移除独立 frontend-design 引用，审美方法论并入 `references/03-ui-design.md`（自包含章节）。
- 同步本地定制：`references/07-integration-patterns.md`、`references/fasthtml-refs/genui-hypermedia-reference.md` 修订版。
### 清理
- 移除 `references/fasthtml-refs/` 下无许可证声明的第三方 llms 上下文文件（`faststrap-llms.txt`、`monsterui-llms-ctx.txt`），保持合规。

## 1.5.1 (2026-08-16)

### 修复
- 新增 `.gitattributes` 强制 `.bat` 以 CRLF 分发（`*.bat -text`），修复 release 源码 zip 下载后 `.bat` 因 LF 行尾无法在 Windows cmd 运行的问题。

## 1.5.0 (2026-08-16)

### 重构
- 重组为 `skills/fasthtml-desktop/` 结构以符合 `gh skill publish` 规范（root 结构 → skills/ 嵌套，技能自包含）。
### 新增
- CI workflow：`gh skill publish --dry-run` + 目录结构检查（`.github/workflows/ci.yml`）。

## 1.4.0 (2026-08-13)

### 新增
- 打包为可分发 dsh 插件 `dsh-fasthtml-desktop` 并发布 npm，在 DeepSeek Harness 中一键安装：`dsh plugin --profile web add dsh-fasthtml-desktop`
- npm 包根 = 技能仓库根，SKILL.md 及 references/examples 等资源全部随包自包含，不依赖发布者机器
- 形态：Cordis Bundle（Host 侧）；skill 插件（嵌入式提供方，参照官方 `dsh-skill-badge`）
### 文档
- README 安装章节补充 dsh 插件一键安装方式、GitHub Release 源码归档下载安装说明
### 合规
- 移除第三方上游未声明许可证的合规风险警告说明

## 1.3.0

### 说明
- 未单独发布：版本号策略变更，1.4.0 起与 dsh 插件版本号对齐（跳过 1.3.0），技能内容迭代并入 1.4.0。

## 1.2.0 (2026-07-19)
### 同日深度复核补（二次校验，万无一失）
- `scripts/check_routes_linkage.py` **修复路由发现盲区**：原实现只识别 `@rt/@ar/@app.route/@router.route`，漏掉 fasthtml 常规写法 `router = APIRouter()` 后 `@router("/path")` —— 此类项目会被误判"未检测到任何后端路由"并错误 exit 2 / 误报 404。改为先扫描 `APIRouter(...)` 赋值建立`变量名→prefix`映射，再对 `@<变量名>`（含 `.route`）装饰器套用对应 prefix。已用三类合成用例验证：prefix 路由匹配(0) / 无 prefix 路由匹配(0) / 真实 404(1)，真实项目回归 0。
- `scripts/check_refs.sh` **修复退出码异常**：原脚本在 `while read` 管道 subshell 中累加 `ERR` 导致计数丢失且偶发退出码 `-1`。改为临时文件累加器，现稳定退出 0/1（0=全部通过，1=死链/模板不一致），已用真实技能树验证通过。
- `references/12-fixture-alignment.md` **修正事实错误**：原"Organization 真实字段 unit_code/is_rd"描述不实（真实列为 id/level/name/parent_id）。改为如实列举臆造字段（code/is_rd_unit/district 等）与真实列对照，避免误导。

### 修订（同日补）
- `scripts/release_gate.py` 修复 **路径解析依赖 cwd** 的缺陷：原实现把 `--src` 直接传给 pytest 和 linkage 扫描，当从非项目目录调用或 `--src` 相对路径时，会误判为「无 .py 文件 / 无测试」而错误阻断或错误放行。改为引入 `--root`（所有相对路径基准，默认 cwd），`--src`/`--tests` 均相对 `--root` 解析；pytest 目标与路由扫描目标彻底分离。已用真实项目（workspace cwd + 绝对 --root）、合成 404 故障、空 src 三种场景验证：正确项目 exit 0、故障项目 exit 1、空 src 优雅拒绝。


fasthtml-desktop 质量门禁与防回归加固（实战复盘：夹具对齐与统一发布门禁）

### 新增（门禁 / 防回归）
- `scripts/release_gate.py` — 统一发布门禁编排器：把 pytest / check_routes / check_routes_linkage /（可选 UI 视觉质检 `ui_window_verify.py`）/ verify_imports / check_refs 串成一条流水线，**全绿才放行**（required 步骤非零即整体非零，CI 可直接用）。UI 质检为 pywebview 原生窗口（零额外浏览器、零浏览器授权），不卡强拦。
- `scripts/fixture_schema_helper.py` — 测试夹具与 db schema 对齐助手（根治「fixture rot」：insert 字典引用不存在的列导致整批测试静默失败）；自带自测，兼容 fastlite/dbc4/dataclass/pydantic。
- `references/12-fixture-alignment.md` — 夹具对齐强制规则与落地指南。

### 修改（红线补全）
- `references/04-agent-execution-and-env.md` — 新增「AI 生成源码编码铁律」：`.py` 一律 UTF-8 无 BOM，禁止用 PowerShell `Set-Content` 写源码（实战中曾因编码损坏致整批测试失败）。

### 关联（本轮先于本条目落地的技能脚本改进）
- `scripts/check_routes_linkage.py`（前端→后端链路 404 死链校验，与 check_routes.py 互补）
- `scripts/build_windows_exe.ps1` 构建铁律 #9：清理前先 kill 残留进程 + Remove-WithRetry，防 dist 句柄锁（WinError 5）
- 路由卫生 §4.5 / a11y §4.4.1 / 统一门禁合约（P6）已写入 quality-check 拆分后的子文件


## 1.1.0 (2026-07-17)

fasthtml-desktop 技能全量审计与改进（第二轮）。

### 清理
- 移除 `SKILL_IMPROVEMENT_REPORT.md`（108KB 审计工作文档，改进已全部落地）

### 新增（第二轮审计补全 — 2026-07-17）
- `templates/project-blueprints/web-desktop-exe/src/dev_main.py.tmpl` — 开发模式入口（热重载+浏览器预览）
- `references/05-project-structure.md` 增加嵌套包方案 B + 约束例外 + 验证方法
- `references/06-pywebview-shell.md` 增加使用场景速查表 + 常用组合 + v5/v6 版本差异

### 新增
- `docs/delivery-checklist.md` — 标准化交付清单模板（R-12）
- `references/02-module-design.md` — 功能模块设计模板（R-17）
- `examples/05-announcement-downloader/` — API 查询型桌面工具示例（嵌套包结构）
- `examples/06-financial-analyzer/` — 综合型桌面工具示例：网络采集+Excel处理+文件整理+系统监控，融合四种模式
- `templates/prototype-app.py.tmpl` — UI 原型模板
- `scripts/ensure_uv_env.sh` / `bootstrap_project.sh` / `build_windows_exe.sh` — .ps1 的 bash 包装脚本，通过 dash 间接调用（R-01）
- `scripts/check_refs.sh` — 文件引用完整性检查（R-13）
- `scripts/ui_audit.py` — Python UI 设计质量审计（R-20）
- `scripts/ui_headless_verify.py` — 无头 UI 验证（R-19）
- `scripts/sync_examples.sh` — 示例同步脚本（R-14）
- `templates/shared/main.py` — 共享入口模板（R-14）

- `.gitignore.tmpl` / `.env.example.tmpl` — 标准项目文件（R-05）

### 修改
- **SKILL.md**：工作流增加已有项目分支（R-07）；步骤⑨引用交付清单（R-12）；最低执行清单重写为 16 项×工作流步骤映射表（F-SKILL-05）；产出物清单表（R-16）；CSS 内联铁律改为分层策略（R-02）
- **08-quality-check.md**：语法检查增加 UTF-8 编码（R-03）；增加修改后导入测试 §1b（R-21）；冒烟测试增加业务路径验证和 CDN 可用性检测（诊断模式，非阻断条件）（R-18）；增加方案 D HTML 结构验证（R-19）
- **03-ui-design.md**：CSS 框架选型增加离线可用维度（R-02）
- **04-agent-execution-and-env.md**：依赖清单补全 requests/pydantic + 常用业务依赖表（R-11）；新增 pywebview 版本验证和功能对照表（F-SKILL-06）
- **01-need-discovery.md**：场景路由表增加 API 查询型路由 + MoSCoW 优先级（R-08）
- **02-architecture.md**：新增架构设计产出物章节（含路径表+检查清单）（F-02-02）；业务流示例增加通用场景映射参考（F-02-03）；图生成指南改为"所有图类型强制交付物"（F-02-04）
- **main.py.tmpl**：支持嵌套包路径 + wait_for_server + 优雅退出（R-04）
- **pyproject.patch.toml.tmpl**：Python ≥3.10 + requests/pydantic 依赖（R-10）
- 所有示例 `pyproject.toml`：依赖格式统一（独立行）、Python 版本统一为 ≥3.10（R-14/3.3）

### 修复
- 搜索 Bug：stock 参数从 `""` 改为实际值，增加市场-代码前缀校验
- 日期验证运行时错误：修复 `_today` 变量引用断裂
- .ps1 脚本 bash 不可执行：创建 .sh 包装脚本（dash -c 间接调用）

## 1.0.0 (2026-07-16)

fasthtml-desktop 技能初始版本。整合 FastHTML + pywebview + PyInstaller 技术栈，提供完整的桌面 EXE 开发全生命周期技能。覆盖从需求澄清、架构设计、环境准备、项目初始化、界面设计、编码、验证到打包交付的 9 步工作流。

### 核心文件
- `SKILL.md` — 技能主文件（工作流 + 铁律 + 命令规则）
- 10 个 references 参考文件（需求澄清、架构设计、UI 设计、环境规范、项目结构等）
- 3 个自动化脚本（环境准备、项目初始化、打包）
- 4 个业务示例模板
- 项目蓝图骨架

## 2.1.1 (2026-12-29)

### 变更
- **08-delivery PyInstaller 体积纪律对齐**：默认裸构建不再整包 --collect-all fasthtml/uvicorn/starlette，改按「三层证据法」逐库查证（contrib 现成 hook → 包内 __pyinstaller/ 自动发现 → 裸构建读 warn-*.txt 补漏）后按需追加；EXE 套壳 pywebview 段补 fast_app() 返回值随目标版本解包判据；体积控制立「两道闸」（最小 venv 只装真实运行时依赖为第一道闸、--exclude-module 为事后第二道闸）。
