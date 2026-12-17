# 示例 / Examples

> **⚠️ 本目录的实际代码不在 Git 仓库中**——26 个 FastOffice 示例目录（FastAccounts/、FastCMS/、FastDrive/ …）与 1 个 FastHTML+pywebview 桌面对照示例 `AdvancedDiskCleaner/`，由同步机制在用户端补全，已加入 `.gitignore`。
>
> 首次克隆后运行：
> ```bash
> python scripts/sync_upstream.py --ensure
> ```
> 自动同步 `predictivelabsai` 组织上游 + 创建共享 `examples/.venv` + 生成一键启动 `启动-*.bat`。
> 后续同步更新：`python scripts/sync_upstream.py --check`（检测新提交）/ `--force`（强制重拉）。
> 默认按 compare → trees → raw 做文件级增量，变更过多或增量不可用时下载固定 SHA 的整仓库 tarball 兜底；替换前统一校验文件集与 blob SHA。
> 机制详见 `../scripts/sync_upstream.py` 与 `../manifest.json`（27 源的 SHA pinning + exclude + keep 规则）。

> **定位**：FastHTML 应用范例库——FastOffice 套件 26 个可运行的企业级 Web 应用 + 1 个 FastHTML+pywebview 桌面形态对照示例（AdvancedDiskCleaner）。每个项目都是参考语料，**可借鉴要点**指向真实源码位置，做自己的 FastHTML 应用时可直接抠走对应零件。

> **运行**：双击项目根目录 `启动-<项目>.bat`，浏览器打开 `http://127.0.0.1:<端口>`（端口见总览表）；共享环境 `examples\.venv`（基础解释器版本见 `../manifest.json` 的 `venv.python`）。启动器先检查 venv 与依赖，再由 `scripts/open_when_ready.py` 等待服务就绪后打开浏览器。无启动脚本项目（FastCal / FastLegal，PostgreSQL）按各自 README 配置后启动。
>
> **启动验证（2026-11-26）**：23 个已有启动脚本逐一启动并通过 `GET / == HTTP 200`；依赖自检 24/24 通过，共享 venv `pip check` 无冲突。FastCal / FastLegal 仍要求外部 PostgreSQL，故不提供脚本。

## 专题解读文档集（按主题，非逐项目）

本目录的 [解读/](解读/) 子目录把套件的可借鉴点**按专题重组**——同一主题（无论出现在哪些项目）集中一篇，避免逐项目重复。按问题快速定位：

1. **工程骨架怎么搭**（分层/同构/双入口/目录组织）→ [专题一 架构与工程骨架](解读/01-架构与工程骨架.md)
2. **登录/权限/加密怎么做** → [专题二 认证权限与安全](解读/02-认证权限与安全.md)
3. **数据建模/存储切换/状态机/迁移** → [专题三 数据与持久化](解读/03-数据与持久化.md)
4. **HTMX/富文本/看板/公式/SEO/i18n** → [专题四 前端交互与UI](解读/04-前端交互与UI.md)
5. **LLM 抽象/RAG/agent/AI 助手** → [专题五 AI集成与Agent](解读/05-AI集成与Agent.md)
6. **支付/邮件/日历/OAuth/Webhook/迁移管道** → [专题六 外部服务集成](解读/06-外部服务集成.md)
7. **桌面壳/启动器/venv/打包** → [专题七 桌面形态与交付](解读/07-桌面形态与交付.md)
8. **按业务域找最接近的项目抄建模** → [专题八 业务域建模速览](解读/08-业务域建模速览.md)

> 判据：找「技术关注点」读 01–07，找「业务最接近的项目」读 08。下方保留逐项目速查便于按项目名反查，机制级解读以专题篇为准。

## 可借鉴要点（逐项目速查）

### FastAccounts

> 财务总账：凭证、分录、复式记账与银行对账。

- **复式记账引擎** `ledger.py`：账套→凭证→分录→科目余额，借贷平衡校验——把会计恒等式变成代码的完整范例。
- **银行连接器** `connectors/`（base/providers/stubs）：适配器模式，同一接口下真实银行、模拟银行可切换，对接外部 API 的通用模板。
- **税务模块** `tax.py` 与 **文档导出** `documents.py`：财务域里税费计算、单据导出的落点。
- **双入口** `web_app.py` + `api_app.py`：同一业务同时服务页面与 API，分离部署的参照。

### FastBI

> BI 分析平台：多数据源、看板图表与检索问答。

- **RAG 检索问答** `rag.py` + `web/rag_views.py`：向量检索 + 生成，问答视图与数据看板并列的完整实现。
- **SSE 流式输出** `web/sse.py`：问答结果流式推送到页面的做法。
- **图表渲染层** `web/charts.py`：看板图表统一封装。
- **认证并存** `web/suite_auth.py` / `account_auth.py` / `google_auth.py`：同一应用同时挂多种登录方式的骨架。
- **图数据库可选** `graph_db.py` + `web/graph_ai.py`：图谱能力作为可选增强而非硬依赖的设计。

### FastBot

> AI 机器人：多轮 agent、工具调用与浏览器自动化。

- **agent 循环** `fastbot/agent.py`：消息→工具→再推理的循环，无框架实现 agent 的最小内核。
- **工具注册** `fastbot/tools.py`：工具按名字注册、供模型调用的契约设计。
- **浏览器自动化** `fastbot/computers.py` + `computer_service.py`：把浏览器当工具交给 agent 操作。
- **人机协作** `fastbot/agui.py` + `supervisor_service.py`：agent 请求人工接管（human-in-the-loop）的交接协议。
- **凭据管理** `fastbot/credentials.py`：第三方凭据的存取与校验，不落明文。

### FastCLM

> 合同生命周期管理：起草、审批、签署、归档、提醒。

- **服务化业务域** `fastclm/services/`（22 个服务）：contracts/drafting/review/signatures/approvals/reminders/notifications/retention/audit/backups——超大业务域按职责拆服务的组织范本。
- **合同生命周期** `fastclm/lifecycle.py`：状态流转集中管理，界面与业务函数都是它的投影。
- **存储抽象** `fastclm/storage.py`：本地 / S3 可切换，上传下载与存储后端解耦。
- **提醒引擎** `fastclm/reminders.py` + **审计日志** `services/audit.py`：到期提醒、全量审计的通用实现。
- **安全纵深** `services/malware.py`（附件恶意扫描）+ `services/retention.py`（保留策略）+ `security.py`。
- **SCIM 与 SSO** `services/scim.py` + `auth.py`：企业身份目录对接的参考。

### FastCMS

> 轻量级内容管理系统：页面树、富文本、媒体库、版本与发布流。

- **分层 CMS 骨架** `app/` + `admin/`：前台页面、内容 API、账户/Google 登录与后台管理分层，互不混写。
- **页面树与内容块** `admin/page_editor.py` + `app/blocks.py`：拖拽排序页面树、StreamField 风格组合内容块。
- **媒体与全文检索** `admin/media_library.py` + `app/search.py`：媒体集合/标签与 SQLite FTS5 搜索。
- **发布与版本** `app/pages.py`：草稿、审核、定时发布、修订历史与恢复。
- **动态表单与 JSON API** `app/forms.py` + `app/fastapi_api.py`：后台建表、回收问卷、CSV 导出与无头 CMS 接口。

### FastCRM

> 销售 CRM：线索、看板成单管道、联系人、组织、任务、活动时间线、AI 助手。

- **Frappe CRM 的 FastHTML 重写**：以服务端 HTMX 重铸成熟开源 CRM 核心域，业务建模可直接对照原版（README）。
- **看板成单管道** `web/`：拖拽式 Kanban 状态流转的 HTMX 实现范本。
- **SQLite 落地即用** `db.py`：`FASTCRM_DB` 环境变量驱动的单文件 SQLite（`fastcrm.sqlite`），Docker 卷挂载持久化。
- **合成数据种子** `seed.py`：确定性合成数据（无 PII）填充演示环境，种子数据工程范例。
- **AI 助手接活数据**：基于库内实时数据的 AI 助手，BYOK 目录（`byok/`）管理各家 LLM。
- **验证语料** `tests/` + `swagger.json`：接口契约与测试同仓库交付。

### FastDataGov

> 数据治理平台：统一目录、血缘、数据质量、责任人、认证与访问申请。

- **适配器契约** `fastdatagov/adapters/`（base/contract_ready/snowflake/fabric/databricks/demo/registry）：厂商中立的平台适配器层，同一公共契约下多数据平台可插拔。
- **配置驱动** `fastdatagov/config.py`：pydantic-settings + AliasChoices（DB_URL/PORT 等）集中配置的 12-Factor 范本。
- **仓储模式** `fastdatagov/repository.py`：数据访问收拢单一入口，`REPOSITORY_MODE` 切换后端。
- **后台作业** `fastdatagov/jobs/` + `quality_plugins.py`：同步/质检任务的租约（lease）机制实现。
- **合成数据** `fastdatagov/synthetic/`：演示数据生成器，与 FastCRM seed 同思路。
- **Web 分层** `fastdatagov/web/`（routes/pages/components/api/security/auth_routes）：页面、组件、API、安全四层分离。

### FastCal

> 团队日历：轮询调度、时区安全、冲突预防。

- **调度算法** `fastcal/domain/slots.py`（时段领域）+ `services/scheduling.py`：候选人忙闲轮询、时区换算与冲突检测的领域建模。
- **日历提供商适配** `fastcal/providers/`（google_calendar/fastmeet/postmark）：外部日历/邮件服务统一适配。
- **数据库迁移** `alembic/`：SQLAlchemy + Alembic 管理表结构演进。
- **预约链接** `fastcal/auth/provision.py`：访客预约的签发与校验。

### FastDPS

> 文档处理服务：上传、转换、分发、审批管道。

- **文档生命周期** `fastdps/domain/lifecycle.py`：文档从创建到归档的状态机。
- **RBAC 权限** `fastdps/rbac/service.py`：角色-权限-资源的权限模型。
- **工作流引擎** `fastdps/services/workflows.py`：审批流步骤编排。
- **开放标准** `fastdps/services/ocds.py`：对接开放合同数据标准（OCDS）的实践。

### FastDocs

> 文档编辑器：文档库、块编辑、模板、版本历史、AI 写作。

- **套件同构骨架** `db.py` + `web/`（views/api/api_core/landing/layout/developer/seo/auth）：FastDocs/FastDrive/FastMail/FastMeet/FastSheets/FastSlides 六件套共用同一工程骨架，新建同型产品直接复制改业务。
- **AI 写作助手** `web/ai.py`：生成、续写、改写功能与页面集成的落点。
- **认证矩阵** `web/account_auth.py` / `google_auth.py` / `suite_auth.py`：账号体系、Google 登录、套件统一登录并存。

### FastDrive

> 文件管理：文件树、分享链接、权限、AI 助手。

- **套件同构骨架**：与 FastDocs 同构（见上），业务换成文件域。
- **分享令牌** `web/views.py`：分享链接的令牌签发与权限校验。
- **AI 助手** `web/ai.py`：文件检索、总结等助手能力。

### FastERP

> ERP：订单到收款、采购到付款、库存、会计引擎。

- **业务域包 + 分层模块化** `FastERP/fasterp/`（sales/purchasing/inventory/accounting/preorders）+ `FastERP/web/` + `FastERP/db.py`：依赖单向自上而下，界面、业务、数据三层分离的完整参照。
- **数据模型 + 状态机前置**：订单（Draft→Confirmed→Delivered→Invoiced→Closed）、发票（Unpaid→Partly Paid→Paid→Overdue）状态流转在 `fasterp/` 各域内定义。
- **会计引擎** `fasterp/accounting.py`：过账、冲销、期间校验、借贷平衡校验。
- **库存 FIFO** `fasterp/inventory.py`：数量与价值双轨消耗。
- **SAP 迁移管道** `FastERP/migration/`（staging→mapping→apply→reconcile→validation→tracking）：老系统数据迁入的结构化全链路，含对账与追溯。
- **双应用** `web_app.py` + `api_app.py`：业务域同时供给页面与 API。

### FastFPA

> 财务规划与分析：预算、滚动预测、现金流、差异归因。

- **预算与预测数据模型** `FastFPA/db.py` + `seed.py`：版本化预算、滚动预测的存储设计。
- **分析视图** `FastFPA/web/views.py`：预算 vs 实际差异、现金流预测的页面呈现。
- **数据集成** `FastFPA/web/integrations.py`：外部财务数据接入的适配层。
- **AI 分析** `FastFPA/web/ai.py`：自然语言问数、差异解读。

### FastHRM

> 人力资源：员工、考勤、薪酬、招聘 ATS、人才平台。

- **大域顶层拆包**：`benefits.py` / `people.py` / `talent.py` / `learning.py` / `recruitment*.py`（6 个招聘模块）——人力资源这一超大业务域按子域拆文件的组织方式。
- **ATS 招聘流程** `web/ats.py` + `web/cv_extract.py`（简历解析）+ `web/ranking.py`（候选人排序）+ `web/recruiting_platform.py`。
- **员工生命周期** `web/lifecycle.py`：入职到离职的状态视图。
- **绩效与福利** `web/performance.py` + `benefits.py`。
- **LLM 抽象** `web/llm.py`：AI 功能统一走这一层，换厂商不动业务。
- **多语言** `web/i18n.py`：界面国际化。

### FastLegal

> 法务 AI：项目、文档审阅、可复用工作流。

- **LLM 厂商抽象** `llm.py`：基于 LangChain 的 OpenAI/Anthropic/Google 多厂商适配，自带 Key 配置——AI 应用的极简抽象样板。
- **可复用审阅组件** `components.py`：表格化审阅、工作流拆成可组装组件。
- **单入口极简** `main.py` + `web/landing.py`：轻量 AI 应用的最小可运行结构。

### FastMail

> 邮件客户端：收发、标签、联系人、AI 摘要。

- **套件同构骨架**：与 FastDocs 同构（见上），业务换成邮件域。
- **邮件域模型** `web/views.py`：文件夹/标签、会话列表、联系人。
- **AI 摘要** `web/ai.py`：邮件摘要与起草。

### FastMeet

> 会议协作：日程、会议室、纪要、AI 议程。

- **套件同构骨架**：与 FastDocs 同构（见上）。
- **媒体模块** `web/media.py`：会议相关音视频素材处理。
- **会议对象模型** `db.py`：会议、日程、纪要与参会人关系。

### FastOffice

> 办公套件门户：应用注册表、统一入口。

- **应用注册表** `products.py`：套件成员应用登记与发现——门户聚合的核心数据模型。
- **适配器衔接** `adapters.py`：各套件登录态、跳转、徽标的统一适配。
- **门户安全** `security.py` + `account_email.py`：统一认证与账号邮件。
- **门户 AI** `ai.py`：跨应用助手入口。


### FastSheets

> 电子表格：公式引擎、多工作表、单元格寻址。

- **公式引擎** `engine.py`：前端公式解析、依赖重算——把 Excel 公式引擎做进 FastHTML 的核心文件。
- **工作表模型** `db.py`：工作簿→工作表→单元格的存储设计。
- **套件同构骨架**：同 FastDocs（见上）。

### FastShop

> 电商：商品、购物车、订单、店铺构建器、AI copilot。

- **订单链路** `app/commerce.py` + `checkout_services.py` + `checkout_payments.py`：商品→购物车→结算→支付的状态机。
- **支付与平台适配** `app/integrations/`（stripe_paypal/woocommerce/carrier/fasterp）：支付、物流、外部电商平台、ERP 的集成层。
- **店铺构建器** `app/site_builder_*`：模板 + AI 生成整站。
- **Webhooks** `app/commerce_webhooks.py`：外部事件回调解耦。
- **自定义域名** `app/coolify_domains.py` + Domains 流程：DNS 校验、重定向与按域名接收 provider webhook。
- **店铺 AI Assistant** `app/assistant_*` + `app/agent_*`：按店铺解析模型、工具调用、审核、审计与文档提取。
- **导入与 SEO** `app/importer_credential_routes.py` + SEO 设置：Shopify / WooCommerce / WordPress 接入与 storefront head。
- **合规与调度** `app/compliance.py` + `app/scheduler.py`。
- **与 FastERP 集成** `app/integrations/fasterp.py`：电商订单同步进 ERP 的桥接。

### FastSlides

> 演示文稿：幻灯片编辑器、演示模式、AI 生成。

- **套件同构骨架**：同 FastDocs（见上）。
- **幻灯片对象模型** `db.py`：页、元素、主题的序列化。
- **AI 生成** `web/ai.py`：大纲→成片的生成流程。

### FastSurvey

> 问卷：创建、发布、回收、统计分析。

- **极简全栈** `main.py` / `ui.py` / `auth.py` / `ai.py` / `db.py` / `web_app.py`：6 个文件撑起一个完整问卷应用——小应用的体积参照。
- **三阶段** `ui.py`：问卷定义→作答→统计的界面流转。
- **AI 分析** `ai.py`：开放题归类、趋势解读。

### FastVC

> 风投工作台：项目管道、估值、备忘录、数据室。

- **agent 体系** `agents/`（registry/router/base 三件套）：注册表登记、路由器分发、基类统一行为。
- **专属 agent** `agents/diligence/super_analyst.py`、`agents/underwriting/t12_normalizer.py`（T12 归一）。
- **数据室交互** `chat/dataroom.py` + `chat/companies.py`：尽调数据室的多轮问答。
- **导出层** `chat/exports.py`：估值报告、备忘录导出。

### FastWiki

> 知识库：空间、页面、权限、附件、AI 问答。

- **极简知识库** `fastwiki/` 7 文件（api/assistant/db/pdf/security/storage/version/views）：小型知识库的完整参考。
- **PDF 解析** `fastwiki/pdf.py`：附件入库前的解析与分块。
- **存储抽象** `fastwiki/storage.py`：本地/S3 切换。
- **AI 问答** `fastwiki/assistant.py`：基于库内内容的问答。
- **版本追踪** `fastwiki/version.py`。

### FastPassword

> 私密密码与凭据管理器：保险库、信封加密、SSO 自动解锁、Bearer-token REST API。

- **信封加密** `fastpassword/crypto.py`：每保险库随机 AES-256-GCM 密钥 + X25519 密封盒，机密字段密文存储、元数据明文可检索。
- **保险库模型** `fastpassword/db.py` + `database.py`：private/share 保险库、条目与字段结构。
- **SSO 自动解锁** `fastpassword/account_auth.py`：Google OIDC（Authlib）登录后用部署恢复密钥解封保险库，无独立主密码。
- **REST API** `fastpassword/api.py`：仿 1Password Connect 的 `/api/v1`（Swagger/ReDoc/OpenAPI），`fpw_` 前缀 token 的 read/write 作用域。
- **双数据库** PostgreSQL（`fast_password` schema）/ SQLite（`DB_TYPE` 切换）。

### FastSkills

> Agent 技能目录：分类浏览、检索、投稿，skill 公开/私有，Tiptap 编辑与 seed 引导。

- **技能目录** `fastskills/views.py` + `db.py`：分类（Finance/Trading/Legal/Marketing）、筛选、投稿。
- **富文本编辑器** `fastskills/views.py`：FastWiki 式 Tiptap（rich/block/Markdown、自动保存、版本历史、乐观锁 409）。
- **seed 引导** `seed/` + `fastskills/seed.py`：启动时幂等导入目录种子数据。
- **Markdown 转换** `fastskills/mdconvert.py`：技能内容 Markdown↔HTML 处理。
- **只读子应用** `fastskills/api.py`：FastAPI 挂载在 `/api`（含 `/api/docs`）；Google SSO + 本地账号双登录。

### AdvancedDiskCleaner（套件外 · FastHTML+pywebview 桌面对照）

> 上游 [`Asform-Dev/Advanced-Disk-Cleaner`](https://github.com/Asform-Dev/Advanced-Disk-Cleaner) @ `b228d16`、`main`；**无 License 声明**，仅作对照参考，**勿直接复用代码**。与上面 26 个 FastOffice Web 应用不同，这是本例库里唯一的 **FastHTML + pywebview 桌面形态**：单文件 `app.py` + `disk_cleaner.spec` + `Build-Exe.bat`。

**可借鉴点（FastHTML 桌面壳写法）**：
- **双形态入口** `app.py:main()`：默认起本地 uvicorn（`127.0.0.1`，`_find_free_port` 自动避让）+ `webview.create_window` 加载；`--web` 走浏览器兜底——对应本技能 [08-delivery](../references/08-delivery.md) 的"EXE 交付/套 pywebview"形态。
- **服务就绪门** `_wait_until_up()`：`socket.connect_ex` 轮询后再开窗，避免白屏。
- **`pico=False` + `Style(CSS)`**：`fast_app(pico=False, hdrs=(Meta, Title, Style(CSS)))`，内联设计令牌与 SVG 图标集（`Icon()` + `NotStr`），零外部资源。
- **HTMX OOB 局部刷新**：`/scan` 返回 `dynamic()` + `status_pill(oob=True)` + `scan_meta(oob=True)`，`hx_swap_oob` 同步多区域。
- **原生文件夹对话框** `pick_folder_native()`：`create_file_dialog(FileDialog.FOLDER)`，含 `>=5.4` 与旧 `FOLDER_DIALOG` 双版本兼容。
- **安全交互**：危险目录检测（`RISKY_DIR_NAMES`）、逐文件 KEEP/DELETE、`/confirm` 必须手输 `DELETE` 才启用删除按钮（`oninput` 门控）——"零自动删除"的产品设计。
- **打包** `disk_cleaner.spec`：`collect_all` 收集 fasthtml/starlette/uvicorn/webview/pythonnet 等，`upx=False`（防杀软误报）。

**反模式清单（明确不要照抄）**：单文件 778 行（应将 UI/业务/平台拆开）；全局可变 `STATE` dict；硬编码开发者私有路径（`C:\Users\chafn\Downloads`）；`run_scan` 同步 `os.walk` 阻塞 GUI 线程（业务应进后台线程，见 [08-delivery](../references/08-delivery.md)）；页面无 `pywebviewready` 处理；spec 缺 `webview.platforms.winforms/edgechromium` 显式 hidden-import；onefile 交付（本技能约定 onedir + 安装包）。


## 总览

| 项目 | 业务路线 | 入口（端口） | 依赖 / Key |
|------|---------|------------|-----------|
| `AdvancedDiskCleaner/` | 磁盘清理（FastHTML+pywebview 桌面形态） | `app.py`（`--web` 浏览器兜底） | 无 License；含若干反模式，仅作对照参考（见下「可借鉴要点」） |
| `FastAccounts/` | 财务总账：凭证、分录、复式记账与银行对账。 | 启动-FastAccounts.bat（5026） | SQLite/PG 双模式（psycopg） |
| `FastBI/` | BI 分析平台：多数据源、看板图表与检索问答。 | 启动-FastBI.bat（5027） | PostgreSQL（pgvector/neo4j）；AI 问答需 LLM Key |
| `FastBot/` | AI 机器人：多轮 agent、工具调用与浏览器自动化。 | 启动-FastBot.bat（5028） | AI 需 LLM Key；浏览器自动化需 playwright |
| `FastCLM/` | 合同生命周期管理：起草、审批、签署、归档、提醒。 | 启动-FastCLM.bat（5029） | PostgreSQL；S3 可选 |
| `FastCMS/` | 轻量 CMS：页面树、富文本、媒体库、版本、动态表单。 | 启动-FastCMS.bat（5042） | 离线可用（SQLite） |
| `FastCRM/` | 销售 CRM：线索、看板管道、联系人、任务、AI 助手。 | 启动-FastCRM.bat（5006） | 离线可用（SQLite）；AI 需 LLM Key（BYOK） |
| `FastDataGov/` | 数据治理：统一目录、血缘、质量、认证、访问申请。 | 启动-FastDataGov.bat（5062） | 默认演示模式；PostgreSQL 需配 DB_URL / REPOSITORY_MODE=postgres |
| `FastCal/` | 团队日历：轮询调度、时区安全、冲突预防。 | 无启动脚本，见项目 README | PostgreSQL（SQLAlchemy）；Google 日历集成 |
| `FastDPS/` | 文档处理服务：上传、转换、分发、审批管道。 | 启动-FastDPS.bat（5030） | PostgreSQL |
| `FastDocs/` | 文档编辑器：文档库、块编辑、模板、版本历史、AI 写作。 | 启动-FastDocs.bat（5016） | 离线可用；AI 写作需 LLM Key |
| `FastDrive/` | 文件管理：文件树、分享链接、权限、AI 助手。 | 启动-FastDrive.bat（5012） | 离线可用；AI 助手需 LLM Key |
| `FastERP/` | ERP：订单到收款、采购到付款、库存、会计引擎。 | 启动-FastERP.bat（5011） | 离线可用（SQLite）；PG 可选 |
| `FastFPA/` | 财务规划与分析：预算、滚动预测、现金流、差异归因。 | 启动-FastFPA.bat（5031） | 离线可用 |
| `FastHRM/` | 人力资源：员工、考勤、薪酬、招聘 ATS、人才平台。 | 启动-FastHRM.bat（5032） | AI 功能需 LLM Key |
| `FastLegal/` | 法务 AI：项目、文档审阅、可复用工作流。 | 无启动脚本，见项目 README | AI 审阅需任一 LLM Key；PostgreSQL |
| `FastMail/` | 邮件客户端：收发、标签、联系人、AI 摘要。 | 启动-FastMail.bat（5009） | 收发需邮件账号；AI 摘要需 LLM Key |
| `FastMeet/` | 会议协作：日程、会议室、纪要、AI 议程。 | 启动-FastMeet.bat（5015） | 离线可用；AI 议程需 LLM Key |
| `FastOffice/` | 办公套件门户：应用注册表、统一入口。 | 启动-FastOffice.bat（5020） | 离线可用 |
| `FastSheets/` | 电子表格：公式引擎、多工作表、单元格寻址。 | 启动-FastSheets.bat（5014） | 离线可用；AI 助手需 LLM Key |
| `FastShop/` | 电商：商品、购物车、订单、店铺构建器、AI copilot。 | 启动-FastShop.bat（5025） | PostgreSQL（无服务回落 SQLite）；AI 需 LLM Key |
| `FastSlides/` | 演示文稿：幻灯片编辑器、演示模式、AI 生成。 | 启动-FastSlides.bat（5013） | 离线可用；AI 生成需 LLM Key |
| `FastSurvey/` | 问卷：创建、发布、回收、统计分析。 | 启动-FastSurvey.bat（5035） | 离线可用 |
| `FastVC/` | 风投工作台：项目管道、估值、备忘录、数据室。 | 启动-FastVC.bat（5036） | AI 需 LLM Key（BYOK）；PostgreSQL |
| `FastWiki/` | 知识库：空间、页面、权限、附件、AI 问答。 | 启动-FastWiki.bat（5022） | AI 问答需 LLM Key |
| `FastPassword/` | 密码与凭据管理：保险库、信封加密、SSO 解锁、REST API。 | 启动-FastPassword.bat（默认 5000） | PostgreSQL（DB_TYPE 可切 SQLite）；Google SSO；Apache-2.0 |
| `FastSkills/` | Agent 技能目录：分类检索、投稿、Tiptap 编辑、seed 引导。 | 启动-FastSkills.bat（默认 5000） | PostgreSQL（DB_TYPE 可切 SQLite）；Google SSO |


> 变更历史见技能根 `CHANGELOG.md`。