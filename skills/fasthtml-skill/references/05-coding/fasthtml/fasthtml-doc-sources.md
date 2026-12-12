# FastHTML 文档源与刷新策略

FastHTML 官方当前采用渐进披露：先给 LLM 一个索引和 compact guide，再按需读取具体文档页。本技能跟随这一方式，不保存全量文档镜像。

## 文档源

| 来源 | 本地文件 | 用途 | 更新方式 |
| --- | --- | --- | --- |
| 官方 LLM 索引 | `fasthtml-llms.txt` | 文档路由：Tutorials / Explanations / Reference / API / Examples / External 链接 | `sync_upstream.py --check/--ensure` 自动同步 |
| pyskill | `fasthtml.skill` | 当前安装版本的 compact guide 与文档链接 | 在 pyskills 内核中 `doc(fasthtml.skill)`，每次实时读取 |

### 上游关系

`AnswerDotAI/home-fasthtml` 是 FastHTML 官网/文档站仓库；其 `docs/` 保存页面内容、`docs/llms.txt` 是索引，内容和 `https://www.fastht.ml/docs/llms.txt` 一致。`AnswerDotAI/fasthtml` 是库仓库，包内 `fasthtml/skill.py` 是 pyskill；`doc(fasthtml.skill)` 读取的是已安装包，不读取 home-fasthtml 的 docs。

> **优先地位（强制）**：`fasthtml-llms.txt` 与 `doc(fasthtml.skill)` 是第一入口，写代码前优先读取；但前者只是索引、后者只是 compact guide，两者都不包含完整 API 正文。必须按索引链接抓取具体 `.md` 页面；只读索引/指南就开始编码属违规。

## 使用顺序

1. 写 FastHTML 代码前先读本地 `fasthtml-llms.txt`；
2. 需要具体 API、组件签名、教程或示例时，**按索引中的相对链接抓取对应的 `.md` 页面**；相对链接以文件头 `Base URL` 为基准；
3. 在支持 pyskills 的内核中执行：

```python
from pyskills import *
import fasthtml.skill

doc(fasthtml.skill)
```

这样拿到的是**当前已安装 FastHTML 版本**的 compact guide，而不是静态副本。

## 为什么不保留本地全量快照

FastHTML 官方已经不再发布原全量上下文文件，当前只维护：

- `llms.txt` 索引；
- 按页 `.md` 文档；
- `fasthtml.skill` pyskill。

官方 README 的 “Getting help from AI” 也只推荐索引与 pyskills 两条路径。保留旧全量快照会带来两个问题：它容易与当前文档/API 漂移，而且会让 Agent 误以为无需抓取链接页面。因此本技能不再保存全量文档镜像；开发环境按要求保持联网，按需抓取官方页面。

## 命令

```bash
python scripts/sync_upstream.py --check    # 检查索引是否变化
python scripts/sync_upstream.py --ensure   # 更新本地索引
```

本地 `fasthtml-llms.txt` 是派生索引：manifest 记录上游源与固定 SHA，**与官方原文逐字一致、不在本地过滤行**；相对链接以文件头 `Base URL` 为基准解析。

## 防过时维护纪律（避免硬编码）

本技能的文档分两类，用不同策略防止内容随时间失效：

1. **官方派生文件自动同步**：凡抄自官方的资料（`fasthtml-llms.txt`、`fh-pyinstrument-*`、`answerui-*`、`fastlite-llms.txt`），一律登记到 `manifest.json → web_files`，由 `sync_upstream.py --check/--ensure` 按 pinned SHA 自动追新；**不在本地改写、不过滤行**，要改上游变化只更新 manifest 条目。新增此类文件时必须同时登记 web_files，否则会像旧 `fastlite-llms.txt` 一样烂成死链无人察觉。
2. **手写文档用引用式表述替代硬编码现状**：版本号、包名、路径等**会随环境变化的值**，不写成"当前/基线是 X"的裸陈述，而改为"以 `manifest.json` 为准""以官方 `llms.txt` / `doc(fasthtml.skill)` 为准"，或标注**实测时点**（如"2026-12-12 实测 0.15.2"）表明这是记录而非永恒事实。
3. **最低兼容版本与历史实测保留**：依赖下限（如 `python-fasthtml>=0.12`）、"实证环境"、版本变更史实（如 Pico 来源 0.14.12→0.14.31）是设计决策或历史记录，**不是过时信息，不随升级改写**；改写它们反而会篡改事实。

**定期体检**：改动依赖或大版本后，跑一遍外链可达性与上述"现状陈述"核对，确认无死链、无过时的裸版本陈述。