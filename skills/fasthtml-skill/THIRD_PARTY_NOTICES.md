# Third-Party Notices

本仓库（`fasthtml-skill`）主仓库代码以 **MIT License** 发布（见根目录 `LICENSE`）。

`examples/` 目录下的参考实现为 **FastOffice 套件 23 个项目**，均来自 Predictive Labs（`predictivelabsai` 组织），各项目保留原始版权与许可证声明。对本仓库 MIT 许可而言，这些构成 **aggregate（聚合分发）**，不改变第三方代码自身许可证。

---

## 1. 项目许可证总表（2026-09-29 迁移后实测）

| 项目 | 许可证 | 说明 |
|------|--------|------|
| FastAccounts / FastBI / FastBot / FastCLM / FastCal / FastCRM / FastDataGov / FastDPS / FastDocs / FastDrive / FastHRM / FastMail / FastMeet / FastOffice / FastSheets / FastShop / FastSlides / FastSurvey | **MIT** | 项目根 `LICENSE` |
| FastERP / FastFPA | **MIT** | 许可证位于内层 `FastERP/FastERP/LICENSE`、`FastFPA/FastFPA/LICENSE`（嵌套布局） |
| FastVC | **Apache-2.0** | 项目根 `LICENSE` |
| FastLegal | **AGPL-3.0** | 项目根 `LICENSE`（GNU Affero GPL v3） |
| FastWiki | 无 LICENSE 文件 | 官方仓库未附许可证声明，使用前请自行确认上游授权 |
| AdvancedDiskCleaner | 无 LICENSE 文件 | `Asform-Dev` 组织的 FastHTML+pywebview 桌面对照示例，官方仓库未附许可证声明，仅作参考、勿直接复用代码 |

> 说明：各项目功能/概念多移植自 Frappe 生态（FastERP ← ERPNext、FastSheets ← Frappe Sheets 等，上游为 AGPL/GPL），或为 Predictive Labs 独立开发；**代码版权归 Predictive Labs Ltd**，以各自仓库许可证授权。直接使用 Frappe 上游代码时须遵循其 AGPL/GPL 许可。

---

## fh-pyinstrument 官方文档

`references/05-coding/fh-pyinstrument/fh-pyinstrument-index.md` 与 `fh-pyinstrument-core.md` 分别镜像自 [fh-pyinstrument 官方文档站](https://AnswerDotAI.github.io/fh-pyinstrument/) 的首页与 API 页；上游许可证为 **Apache-2.0**。manifest 记录源 URL 与内容 SHA。

## FastHTML LLM 文档索引

`references/05-coding/fasthtml/fasthtml-llms.txt` 派生自 FastHTML 官方 `llms.txt`，仅作文档索引；上游许可证为 **Apache-2.0**。本地副本按技能策略过滤不采用的行，manifest 记录源 URL 与内容 SHA。

## 使用注意

- **MIT 系列**：可自由使用、修改、再分发，需保留版权声明。
- **Apache-2.0（FastVC）**：使用须遵循 Apache 2.0 条款。
- **FastLegal（AGPL-3.0，copyleft）**：衍生作品须以 AGPL 发布。
- **FastWiki / AdvancedDiskCleaner（无声明）**：使用前确认上游授权；AdvancedDiskCleaner 另含多处反模式，仅作对照参考。

如有疑问，欢迎在 Issues 中指出，我们会及时修正标注。
