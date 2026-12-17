# 专题五：AI 集成与 Agent

> 本篇汇总示例中的 LLM 厂商抽象、BYOK、RAG、agent 循环、工具注册与 AI 助手做法。这是 FastOffice 套件区别于普通 CRUD 应用的核心亮点。总索引见 [../README.md](../README.md)。

## 一、LLM 厂商抽象层（换厂商不动业务）

- [FastHRM](../FastHRM/) 的 `web/llm.py`：AI 功能统一走这一层，换厂商不动业务代码；
- [FastLegal](../FastLegal/) 的 `llm.py`：基于 LangChain 的 OpenAI/Anthropic/Google 多厂商适配，自带 Key 配置——"AI 应用的极简抽象样板"。

**教学要点**：业务代码只依赖统一的 LLM 接口（补全/嵌入/流式），厂商差异封装在适配层——这是依赖倒置原则的落地。

## 二、BYOK（自带密钥）

[FastCRM](../FastCRM/) 的 `byok/` 目录管理各家 LLM 的用户自带密钥；[FastShop](../FastShop/) 的店铺 AI 也按租户管理 Key。**模式**：用户填自己的 API Key，应用不托管密钥成本——既降本又合规。

## 三、RAG 与向量检索

- [FastBI](../FastBI/) 的 `rag.py` + `web/rag_views.py`：向量检索 + 生成，问答视图与数据看板并列；
- [FastWiki](../FastWiki/) 的 `assistant.py`：基于库内内容的问答，`pdf.py` 做附件解析与分块（入库前切分成可检索片段）。

**教学要点**：RAG = 文档切块 → 向量化入库 → 检索相关块 → 拼进 prompt → 生成。分块质量决定检索效果。

## 四、Agent 循环与工具注册

[FastBot](../FastBot/) 是 agent 内核的极简参照：
- `agent.py`：消息→工具→再推理的循环，无框架实现 agent 最小内核；
- `tools.py`：工具按名字注册、供模型调用的**契约设计**；
- `agui.py` + `supervisor_service.py`：agent 请求人工接管（human-in-the-loop）的交接协议；
- `computers.py` + `computer_service.py`：把浏览器当工具交给 agent 操作。

[FastVC](../FastVC/) 的 `agents/`（registry/router/base 三件套）：注册表登记、路由器分发、基类统一行为——生产级 agent 组织架构；专属 agent 如 `diligence/super_analyst.py`、`underwriting/t12_normalizer.py`（T12 财务归一）。

## 五、AI 助手与页面集成

套件项目普遍把 AI 助手嵌进业务页面：
- [FastDocs](../FastDocs/) `web/ai.py`：生成/续写/改写；
- [FastDrive](../FastDrive/) `web/ai.py`：文件检索、总结；
- [FastMail](../FastMail/) `web/ai.py`：邮件摘要与起草；
- [FastSlides](../FastSlides/) `web/ai.py`：大纲→成片生成；
- [FastSheets](../FastSheets/)：AI 公式/数据助手；
- [FastSurvey](../FastSurvey/) `ai.py`：开放题归类、趋势解读；
- [FastFPA](../FastFPA/) `web/ai.py`：自然语言问数、差异解读；
- [FastShop](../FastShop/) `assistant_*`/`agent_*`：按店铺解析模型、工具调用、审核、审计、文档提取；
- [FastOffice](../FastOffice/) `ai.py`：跨应用助手入口。

**模式**：AI 助手是与业务域并列的 `web/ai.py` 模块，读同一份业务数据（不是玩具 demo）。

## 六、人机协作与审计

[FastBot](../FastBot/) 的 human-in-the-loop 交接协议 + [FastShop](../FastShop/) 的 agent 审核/审计：AI 输出不直接生效，关键动作经人工确认并留审计轨迹。**教学要点**：Agent 涉及写操作（发邮件、改数据、下单）时必须有人类确认环节与可追溯日志。

## 与本技能其他部分的衔接

- 本文档集侧重 FastHTML Web 应用的 AI 集成；pywebview 桌面场景的桥接/线程见 pywebview 技能。
- UI 流式呈现（SSE）：见 [专题四](04-前端交互与UI.md)。
- 总索引：[../README.md](../README.md)。
