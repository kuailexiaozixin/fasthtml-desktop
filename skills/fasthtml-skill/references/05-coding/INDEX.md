# 编码（目录）— ⑤

> 对应工作流 ⑤ 编码。界面与业务一体实现：按 ② 的分层骨架与接口契约编码，服务端渲染下"界面"即路由函数返回的 HTML 片段（如 `views.order_detail(oid)` 同时是界面与业务出口）。不制作独立纯界面原型文件。

## 必读（前置）

| 文件 | 内容 |
|------|------|
| `fasthtml/fasthtml-llms.txt` | FastHTML 官方 LLM 索引（自动同步；教程/API/示例链接；**必须按链接抓取正文**） |
| `fasthtml/fasthtml-doc-sources.md` | 文档源、pyskill 实时读取与刷新策略（索引/指南≠全文） |
| `fh-pyinstrument/fh-pyinstrument-reference.md` | 可选：慢请求/性能瓶颈的 pyinstrument 诊断与安全边界 |
| `execution-and-env.md` | 编码与执行规范：PowerShell 5.1 红线 / 源码编码铁律 / 命令执行与超时 / 修改后验证纪律 |
| `ft-handlers-typing.md` | FastHTML 参数绑定规则 |
| `integration-patterns.md` | FastHTML 源代码服务、pywebview 窗口与一键启动器协同模式 |
| `security.md` | Web 应用安全：OAuth 登录 / session 签名语义 / 鉴权门禁与 xtra 行级隔离 / CSRF state / passkey / XSS 转义 / 密钥管理（带登录或公网时必读） |

## 必读（按需）

| 文件 | 内容 |
|------|------|
| `project-structure.md` | 分层模块化标准结构（web/ + 业务域包 + db.py） |
| `ui-design.md` | 界面实现：布局模板、CSS 框架选型、交互位置标注、图标处理（②设计活动/⑤实现/⑥完善） |
| `pywebview-shell.md` | pywebview 桌面壳：后端矩阵 / 窗口控制 / JS 桥接 / 对话框 / 菜单 / DOM / 拖拽 / 系统托盘 |
| `fasthtml-fastapi.md` | FastAPI 集成（API 认证/JWT/Bearer Token 见其中「认证与授权」节；Web 登录态安全见 `security.md`） |
| `answerui/answerui-reference.md` | AnswerUI 可选接入、兼容门槛、源代码资产与 pyskills 实时阅读 |
| `fastlite/fastlite-llms.txt` | 数据库操作时 |

## 测试驱动

`references/07-quality-gate/Test/01-test-driven-development.md`（Red-Green-Refactor / 测试金字塔 / TestClient / 数据驱动 / Mock / 回归纪律）。每新增业务模块先写失败测试；修 bug 走 Prove-It；禁止「先实现后补测」。
