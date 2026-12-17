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

## 解读文档集（入口）

本目录的可借鉴点已按专题重组为[解读文档集](解读/README.md)——含专题导航、逐项目速查、总览与 methodological 索引，机制级展开在 8 篇专题 + 方法论对照篇。按问题快速定位请进[解读总索引](解读/README.md)。
