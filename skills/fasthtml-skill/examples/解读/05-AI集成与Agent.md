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

## 机制深潜：LLM 抽象层与 agent 循环的可靠性设计

**为什么必须有 LLM 抽象层**。FastLegal 用 LangChain 适配 OpenAI/Anthropic/Google,FastHRM 的 `web/llm.py` 统一 AI 入口。原因有三:1厂商 API 频繁变化,适配层隔离变更;2不同厂商能力差异(上下文长度/函数调用格式)在一层内抹平;3BYOK 场景下用户密钥管理集中在一层。**判据**：业务模块里搜不到 `openai`/`anthropic` 等厂商名，只看到统一接口调用——本库多数项目成立。**教学要点**：这是依赖倒置原则（SOLID-D）在 AI 域的直接应用（见下文[方法论视角](#方法论视角本篇体现的设计原则)）。

**agent 循环为什么是"消息→工具→再推理"**。FastBot 的 `agent.py`：模型输出要调用工具时，不直接执行业务，而是返回工具调用意图 → 框架按 `tools.py` 注册表找到实现 → 执行结果作为新消息喂回模型 → 模型再决定下一步。这个循环是 LLM agent 的最小内核（ReAct 模式）。**可靠性要点**：必须有最大迭代次数上限（防无限循环）、工具白名单（防模型调用危险操作）、结果结构化校验。

**human-in-the-loop 为什么不是可选项**。FastBot 的 `agui.py` + `supervisor_service.py`：agent 涉及写操作（发邮件、改数据）时请求人工接管。**判据**：agent 的"写类工具"是否都经人工确认？FastShop 的 agent 审核/审计也印证这点。LLM 输出有概率性，让它自主执行不可逆操作是重大风险——这是 AI 应用的安全底线。

**RAG 的分块为什么决定质量**。FastWiki 的 `pdf.py` 在入库前解析 PDF 并分块。分块太大→检索命中不精确（一个块里信息太杂）；太小→上下文割裂（答案跨块）。**教学要点**：RAG 效果的上限由检索质量决定，而检索质量由分块策略与 embedding 质量决定，不在 LLM 本身。

## 方法论视角：本篇体现的设计原则

| 方法论 | 定义 | 本篇锚点 | 教学要点 |
|---|---|---|---|
| SOLID-DIP | 依赖抽象不依赖具体 | LLM 抽象层（FastHRM `web/llm.py`、FastLegal） | 厂商变更被隔离在适配层 |
| SOLID-SRP | 一模块一变化原因 | FastVC 每个专属 agent 一个目录（diligence/underwriting/sourcing…） | 新增领域能力=新增 agent，不改通用层 |
| OOP 封装 | 行为封在对象内 | FastBot `agent.py` 的 ReAct 图 + 审计脱敏 | 对外只暴露事件流，不暴露内部状态 |
| YAGNI | 需要时再做 | FastBI 图谱能力作可选增强而非硬依赖 | 先跑通主路径，可选能力后置 |
| 人机协作 | 写操作必须可确认可追溯 | FastBot human-in-the-loop、FastShop agent 审核/审计 | 不可逆动作不经人工确认不执行 |

读法：抄 AI 集成读正文机制链；学方法论读本表；标【教学补充】的内容（如完整 TDD 循环）本例库未覆盖。

## 源码级机制链：agent 循环的流式事件

沿 FastBot `fastbot/agent.py` 的真实行号，看 agent"消息→工具→再推理"如何流式化：

1. **图构建**（`agent.py:29-30`）：`graph(prompt, agent, channel_id)` 返回 `create_react_agent(model(), tools=tools_for(agent, channel_id), prompt=prompt, ...)`——用 LangGraph 的 ReAct agent，工具按 agent 配置动态注入。

2. **流式回合**（`agent.py:55-90`）：`async def stream_turn(...)` 是核心——先 yield `RUN_STARTED`/`STATE_SNAPSHOT`/`TEXT_MESSAGE_START` 事件（第 61-63 行），再 `async for item in graph(...).astream_events(...)`（第 78 行）逐个处理`：`

```python
# agent.py:78-90（结构摘录）
async for item in graph(prompt, agent, channel_id).astream_events(inputs, config=config, version="v2"):
    kind = item["event"]
    if kind == "on_chain_stream":
        ...  # 文本 delta
    elif kind == "on_tool_start":
        name = item.get("name", "tool")   # 工具调用事件
```

3. **审计安全**（`agent.py:42-50`）：`audit_safe`/`audit_result` 对工具参数/结果脱敏后再记日志——agent 可调用工具，但敏感信息不落审计日志。

**链条结论**：`stream_turn → ReAct graph.astream_events → 事件分类（文本/工具）→ yield 给前端 → audit 脱敏`。这是“agent 最小内核”的真实实现：无框架重复造轮子，用 LangGraph 的 ReAct + 事件流，自己只做编排与审计。

## 源码级机制链二：FastVC 的三级意图路由

[FastVC](../FastVC/) 在「一个通用 agent」之上长了「一群专属 agent」，关键在 `agents/router.py` 的三级分发（文件头注释即策略）：

```python
# FastVC/agents/router.py:1-5（真实摘录）
"""Intent-router wrapper — maps ordinary user language to a specialist.

Order of preference:
  1. Explicit prefix (`triage:`, `memo:`, etc.) — from AgentSpec.prefix
  2. Keyword heuristics per agent category
  3. LLM fallback classifier (cheap Grok call)
"""
```

1. **显式前缀最高优先**（来自 `AgentSpec.prefix`）：用户写 `triage: ...` 直接命中专属 agent——确定性路由零成本；
2. **关键词启发次之**：`router.py:19` 起的 `_LANG_NAMES` 等正则清单做轻量预分类，连用户语言（立陶宛语/英语/…）都能识别并路由——把“语言判断”也当路由信号；
3. **LLM 兜底分类最后**：前两级都未命中才发一次廉价 LLM 调用做意图分类。

**为什么顺序不能反**：LLM 分类又慢又贵且有概率性，能确定性解决就不用它——这是「确定性优先，概率性兜底」的调度原则，与 FastBot 的“工具白名单 + 最大迭代上限”同属可靠性设计。

**链条结论**：`用户消息 → 显式前缀 → 关键词启发 → LLM 兑底分类 → AGENTS 注册表路由到专属 agent（super_analyst / t12_normalizer / sourcing…）→ 结果汇回通用对话`。这是“生产级 agent 组织架构”（registry/router/base 三件套）的源码级证据：专属能力可插拔，通用层不动。

## 与本技能其他部分的衔接

- 本文档集侧重 FastHTML Web 应用的 AI 集成；pywebview 桌面场景的桥接/线程见 pywebview 技能。
- UI 流式呈现（SSE）：见 [专题四](04-前端交互与UI.md)。
- 总索引：[../README.md](../README.md)。
