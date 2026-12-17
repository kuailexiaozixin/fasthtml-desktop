# fasthtml-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![skills.sh](https://skills.sh/b/kuailexiaozixin/fasthtml-skill)](https://skills.sh/kuailexiaozixin/fasthtml-skill)

**FastHTML** Web 应用开发 **Agent Skill**——从需求澄清、架构设计、FastHTML Web 开发到源代码一键启动（本地 HTTP 服务）。默认交付源代码项目 + 一键启动器；用户明确要脱离 Python 环境分发时，另有 EXE 安装包等备选形态（详见 `references/08-delivery.md`）。

> **Agent Skill 是什么？** Skill 是「指令 + 脚本 + 资源」的文件夹，AI Agent 会动态发现并加载它，以在特定任务上表现得更好。本仓库遵循 [Agent Skills 开放标准](https://agentskills.io)——**一次编写，处处使用**，可被 Claude、灵犀、Codex 等支持该标准的助手直接读取。

---

## 这是什么

本技能为 AI Agent 提供一套**标准化、可复现**的 FastHTML Web 应用开发流程，用 Python 技术栈构建可本地运行、可部署的 Web 应用：

- **服务端渲染界面**：FastHTML + HTMX 构建界面，本地 uvicorn 提供 HTTP 服务
- **权威文档 HARD-GATE**：官方 `references/05-coding/fasthtml/fasthtml-llms.txt` 与 pyskills `doc(fasthtml.skill)` 是优先入口，但索引/指南不是全文，必须按链接抓取正文
- **成套参考实现**：`examples/` 为 FastOffice 套件（ERP、财务、HRM、BI、文档、表格、法务、CRM、数据治理等真实业务场景），另含 1 个 FastHTML+pywebview 桌面对照示例
- **完整质量门禁**：路由联动检查、引用检查、HTML 结构验证、release gate
- **一键源代码启动**：项目内 `.venv`、依赖预检与本地服务启动由 `启动.bat` + `launcher.py` 管理（完整规则见 `references/08-delivery.md` §第一形态）

适合：需要现代 Web 界面、希望以**本地 Web 应用**交付的业务系统。

---

## 技术栈

| 层 | 选型 | 说明 |
|----|------|------|
| Web 框架 | **FastHTML** | 基于 Starlette + HTMX 的 Python Web 框架 |
| 交互 | **HTMX** | 服务端驱动的前端交互 |
| 运行时 | Python 3.11+ | 项目依赖安装在本地 `.venv` |
| 一键启动 | `启动.bat` + `launcher.py` | 创建项目环境并启动源代码应用 |

---

## 安装 / 使用

本仓库遵循 [Agent Skills 开放标准](https://agentskills.io)，根目录是 `fasthtml-skill` 的单一源码位置，包含入口 `SKILL.md` 及其 references、scripts、templates 和 examples。支持 Agent Skills 的工具可直接读取该目录；dsh 用户可按下方 Cordis 插件说明安装。

Agent Skills 通常已内置在支持该标准的助手中（Claude、Codex、灵犀、DeepSeek Harness 等原生支持，可直接读取本仓库）；也可将本仓库显式添加为 **Skill / Plugin**：

```bash
# 以支持 AgentSkills 的助手为例（如 Claude Code）
/plugin marketplace add kuailexiaozixin/fasthtml-skill
```

本仓库同时已打包为**可分发 dsh 插件**（DeepSeek Harness，Cordis Bundle）发布到 npm，在 Harness 中可用一条命令安装：

```bash
dsh plugin --profile web add dsh-fasthtml-desktop
```

> 也可从 [GitHub Release](https://github.com/kuailexiaozixin/fasthtml-skill/releases) 下载源码归档离线安装。详见下方「作为 dsh 插件使用」章节。

---

## 作为 dsh 插件使用

本技能已发布为 [DeepSeek Harness (dsh)](https://deepseek-ai.github.io/deepseek-harness/) 的 **Cordis Bundle** 插件 **`dsh-fasthtml-desktop`**（npm 包，网络上的任何人均可在其 dsh 中直接安装）。插件把技能注册进 dsh 的 `ctx.skills`，让 dsh Agent 在会话中通过 `skill` 工具加载使用。**形态**为 Cordis Bundle（Host 侧），**类型**为 skill 插件（嵌入式提供方，参照官方 `dsh-skill-badge`）。

本插件为**自包含**的可分发 npm 包：npm 包根 = 技能仓库根，`resourceBase` 指向包根，SKILL.md 及其引用的 references/、examples/ 等资源全部随包安装，不依赖发布者的机器或仓库位置。

### 安装（命令行，从 npm 分发）

**前置**：已安装 `dsh` CLI（与 `pnpm`）。从 npm 安装插件并装入任意 profile（如 `web`）：

```bash
dsh plugin --profile web add dsh-fasthtml-desktop
```

验证配置层并启动：

```bash
dsh --profile web --dump-config   # 应看到 "# == dsh-fasthtml-desktop" 层
dsh web
```

### 从 GitHub Release 下载安装

不依赖 npm，可直接从 GitHub Releases 页面下载源码归档离线安装：

```bash
# 下载源码归档（zip 或 tar.gz），以下载最新 Release 为例
curl -L -o fasthtml-skill.zip \
  https://github.com/kuailexiaozixin/fasthtml-skill/archive/refs/heads/main.zip
unzip fasthtml-skill.zip      # 得到 fasthtml-skill-main/（根目录即技能源码）
```

解压后有两种安装方式：

**方式一：放入 dsh 技能发现目录（推荐，最简单）**

把解压出的源码目录重命名为技能名（kebab-case，不含版本号）后放进用户技能目录，dsh 启动时即自动发现：

```bash
mkdir -p ~/.dsh/skills
mv fasthtml-skill-main ~/.dsh/skills/fasthtml-skill
dsh web    # 重启后即可通过 skill 工具加载
```

> 用户技能目录默认 `<dshHome>/skills`，Windows 下为 `C:\Users\<用户名>\.dsh\skills\`。

**方式二：作为 dsh 插件从本地目录安装**

```bash
dsh plugin --profile web add /绝对路径/fasthtml-skill-main
```

> `dsh plugin add` 支持本地目录路径（pnpm 语义），与从 npm 安装等价。

### 使用

启动 dsh Web UI 后，对 Agent 说一句即可触发，例如：

> 「用 fasthtml-skill 技能，帮我做一个带 Web 界面的客户管理系统，并配置好源代码一键启动。」

Agent 会调用 `skill` 工具加载本技能，按 `SKILL.md` 的工作流完成从脚手架到源代码运行与交付的链路。

### 移除

```bash
dsh plugin --profile web remove dsh-fasthtml-desktop
```

---

## 目录结构

仓库根目录是 FastHTML 技能唯一的源码位置；`package.json`、`.npmignore`、`cordis.patch.yml` 与插件工作流继续在此维护。npm/Cordis 插件从仓库根目录打包技能文件。

```text
fasthtml-skill/
├── SKILL.md                    # 技能主入口与源代码工作流
├── references/                 # 环境、架构、编码、质量门禁与交付参考
│   ├── 02-architecture/
│   ├── 05-coding/
│   ├── 07-quality-gate/
│   └── ...
├── templates/                  # 源代码项目脚手架与共享启动器
│   ├── shared/launcher.py
│   └── project-blueprints/web-source/
├── scripts/                    # 源代码启动、同步与质量检查工具
├── examples/                   # FastHTML 示例与启动策略
├── docs/                       # 交付清单、术语表与排障
├── package.json                # dsh-fasthtml-desktop Cordis Bundle
├── index.js                    # 嵌入式 Agent Skill 提供方
├── cordis.patch.yml            # dsh bundle 注册配置
├── .npmignore                  # npm 发布内容规则
└── manifest.json               # 示例来源与同步清单
```

---

## 快速开始（给 Agent）

1. **读取入口**：`SKILL.md` 定义完整工作流与铁律。
2. **写 FastHTML 代码前**：先读 `references/05-coding/fasthtml/fasthtml-llms.txt`（官方索引，HARD-GATE），再按链接抓取具体 API/教程页面；pyskills 环境先用 `doc(fasthtml.skill)`。
3. **生成项目**：用 `templates/` 脚手架（`bootstrap_project.sh` / `ensure_uv_env`）初始化。
4. **开发迭代**：FastHTML 路由 + HTMX 交互，参考 `examples/` 中与业务最接近的项目。
5. **质量门禁**：路由联动检查 + 引用检查 + HTML 结构验证 + `release_gate.py`。
6. **源代码启动**：使用项目的 `启动.bat` + `launcher.py`（规则见 `references/08-delivery.md` §第一形态）；需要 EXE 时走第四种交付形态。

---

## 贡献

欢迎提交 Issue 与 PR 完善工作流。请遵循：

- 改动技能核心逻辑时，同步更新 `SKILL.md`、`references/` 与 `CHANGELOG.md`
- 新增参考实现请放入 `examples/`，并登记到 `examples/README.md`
- 保持「权威文档 HARD-GATE + 质量门禁 + 源代码启动器」的铁律不被破坏

详见 [contributing.md](contributing.md)。

---

## 第三方内容与合规

`examples/` 目录下的参考实现为 **FastOffice 套件**（来自 Predictive Labs `predictivelabsai` 组织；FastERP 等 MIT、FastVC Apache-2.0、FastLegal AGPL-3.0、FastWiki 无声明）与 1 个桌面对照示例 **AdvancedDiskCleaner**（`Asform-Dev`，无 License 声明、仅作参考）。完整来源、许可证与使用注意详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

---

## 许可证

[MIT](LICENSE) © kuailexiaozixin

---

**相关**：同系列的 [tkinter-desktop](https://github.com/kuailexiaozixin/tkinter-desktop)（原生 Tkinter 方案，技术栈互斥，可作对比）。
