# Vercel 云部署（备选交付形态）

> 本技能默认交付是桌面 EXE（pywebview + uvicorn + PyInstaller）。本文档是**独立专题**：当用户明确要"把 FastHTML 应用部署到公网、零配置、免运维"时，走这里的路线。它与默认 EXE 路线互斥——二者是 FastHTML 两种不同前提的交付形态。本文内容整理自官方资料，不改动技能默认的本地打包/质检流程。

## 何时用、何时不用

桌面 EXE 与单文件 HTML 都假设"跑在用户本机"；Vercel 云部署则把应用跑在**无状态的 Serverless Function 集群**上，前提是"需要公网可达、且不依赖本地持久盘/长连接"。三种形态按需求选型，避免混用：

| 维度 | 桌面 EXE（技能默认） | 单文件 HTML（`single-file-html-export.md`） | Vercel 云部署（本文档） |
|------|---------------------|------------------------------------------|------------------------|
| 交付物 | 一个 `.exe` | 一个 `.html` | 一个线上 URL |
| 运行位置 | 用户本机进程 | 用户本机浏览器 | Vercel Serverless Function |
| 服务器 | 内置 uvicorn（本地） | 无（预渲染） | Vercel 托管运行时（远程） |
| 持久存储 | 本地 SQLite/文件 | 无 | **无本地持久盘**，需外部数据库/Redis |
| 会话 | 本地 cookie + `.sesskey` 文件 | 无 | 环境变量注入的稳定密钥 |
| 长连接 | 本地 WS 常驻 | 无 | WS 受函数时长限制 |
| 适合 | 内部业务系统、离线/本地数据 | 展示型、离线转发 | 公网服务、多人访问、免运维 |

**判据**：需要公网可达、多人并发访问、不想管服务器 → Vercel；需要离线/本地数据/原生窗口 → 桌面 EXE；纯展示且要单文件转发 → 单文件 HTML。云部署**不适合**依赖本地 SQLite 文件、长驻 WebSocket 或写项目目录的应用，除非改造为外部存储。

## 部署工作流（官方推荐路径）

1. **准备入口**：Vercel 加载顶层 `app` 对象（**不经过 `serve()`**）。支持入口文件 `app.py` / `index.py` / `server.py` / `main.py` / `wsgi.py` / `asgi.py`，含 `src/` 或 `app/` 下的位置；自定义入口在 `pyproject.toml` 设 `tool.vercel.entrypoint = "pkg.web:app"`。
2. **注入会话密钥**：`fast_app(secret_key=os.environ["SESSKEY"])`，在导入应用**之前**设好 `SESSKEY`。Functions 运行时不能写项目目录，省略密钥时 `.sesskey` 自动生成会失败；同一部署环境的所有实例必须共用一把 key 才能读同一份签名会话。缺失即让启动失败（fail-fast）。
3. **外置持久数据**：Functions 文件系统只读，`/tmp` 仅约 500MB 临时空间且不跨实例共享。用外部数据库，或 Vercel Marketplace 的托管 Redis/Postgres；不要依赖 Fastlite 的本地 SQLite 文件存持久化数据。
4. **部署**：`pip install -r requirements.txt` 本地验证 → `vercel --prod`，或连 Git 仓库 `git push` 触发部署。零配置模板见下方"官方资源"。
5. **升级回归**：pin 依赖版本（FastHTML 仍在 0.x、发版频繁），升级后依次回归**整页响应、HTMX 片段、表单解析**再部署。

## 关键约束与坑（官方文档实证）

- **会话密钥只读环境**：`secret_key` 是不可加密的签名（防篡改不防查看）；Function 不能写项目目录 → 必须由环境变量提供稳定的 `SESSKEY` 会话密钥。
- **数据库不是本地文件**：实例不共享本地 DB，`/tmp` 临时；Answer.AI 的 `todos-vercel` 样例用 tinyredis + Vercel KV 演示外部 Redis 存储，但其会话密钥有硬编码 fallback，生产必须换成必填 `SESSKEY` 环境变量。
- **CDN 脚本与 CSP**：默认 headers 从 jsDelivr 加载 HTMX / fasthtml.js / **surreal** / css-scope-inline；CSP 拦截 HTMX 则交互失效。自托管做法：本地放脚本 + `default_hdrs=False` 关默认头 + 手动 `Script(src=...)` 补齐所需文件（关了默认头就必须自己补齐，否则什么都加载不到）。
- **WebSocket 有期限**：经 Starlette 支持，`fast_app(exts=["ws"])` 加载 HTMX WS 扩展；连接达到函数时长上限会断开，扩展会自动重连。
- **复杂前端交互的边界**：HTMX 每次交互等服务器响应，网络不可用时无法即时本地行为（拖拽/绘图/乐观更新/离线）→ 这类场景需 JS + 浏览器端状态，或 out-of-band swap 更新多区域。
- **包体积与运行时**：Python runtime 2024-11-29 GA；标准 Function 包上限 5GB。
- **HTMX 版本**：0.14.x 默认 HTMX 2.0.7，`htmx4=True` 选 4.0.0；切换版本前测试扩展与行为差异。

## 官方资源与样例

- **零配置模板**：`github.com/vercel/vercel/tree/main/examples/fasthtml`（`main.py` + `requirements.txt` + `public/`）；另有 `github.com/vercel/examples/tree/main/framework-boilerplates/fasthtml`;一键部署 `vercel init fasthtml` 或模板页 Deploy 按钮。
- **在线 Demo**：`fasthtml-template.vercel.app`。
- **真实部署样例**：`github.com/AnswerDotAI/todos-vercel`——用 `tinyredis`（AnswerDotAI 极简 Redis API）作持久层，`requirements.txt` 仅 `python-fasthtml` + `tinyredis>0.0.1`；依赖环境变量 `VERCEL_KV_URL` 与 `SESSKEY`。
- **官方深度文章**：`vercel.com/i/fasthtml`（2026-10-05，生产部署全指南）；官宣 `vercel.com/changelog/fasthtml-htmx-python-vercel`（2024-07-29）。
- **框架理念**：`answer.ai/posts/2024-08-03-fasthtml.html`（Jeremy Howard，FastHTML 发布文：6 行起步、内置 Auth/DB/缓存/样式且可替换扩展，一键部署 Railway/Vercel/HuggingFace 或任意 VPS）。

## 与技能主线的关系

- 本文是**第三种交付形态**的知识储备，不改变技能默认 EXE 路线；用到时按本文独立流程操作，不套用 EXE 的 PyInstaller 打包与 `ui_window_verify` 视觉质检。
- 文中多处印证技能已有结论：FT 组件语义、`@rt`/参数绑定/片段返回、`pico=False` 关默认样式、CDN 走 jsDelivr、`surreal` 随默认头注入、版本 pinning——这些在 `05-coding/`、`08-packaging/` 各专题已有，不在此重复。
- 文档站 `fastht.ml/docs/llms.txt` 是技能 `fasthtml-llms.txt` 的同一个上游源，保持官方同步即可，不在本地改写。

## 来源与适用边界

整理自 Vercel 官方文章/模板/changelog、Answer.AI 发布文、`todos-vercel`/`tinyredis`/`fastsql`/`MonsterUI` 仓库 README，均为公开一手资料（深度研究于 2026-12-12）。云端部署形态**未经本机实测**（无 Vercel 账号/部署环境），步骤以官方文档为准；若要在技能中实际采用，需在有 Vercel 环境的机器上按"部署工作流"验证一遍。
