# 排障指南

> 聚焦 FastHTML + pywebview 桌面应用常见的组合场景排障，
> 以及本技能特有的源代码启动与运行问题。

---

## 一、环境与项目初始化

### `uv` 命令找不到

确保已运行 `./scripts/ensure_uv_env.ps1`。安装后需重启终端或手动刷新 PATH。

### `python -m venv .venv` 失败

确保 Python 已正确安装。运行 `python --version` 确认。

### `uv add` 慢或失败

设置中国镜像：
```bash
uv config set index-url https://mirrors.aliyun.com/pypi/simple/
```

---

## 二、编码与运行

### `SyntaxError: positional argument follows keyword argument`

FastHTML 组件中位置参数（子元素）必须在关键字参数（HTML 属性）之前：
```python
# 错误
Div(cls="box", H1("标题"))

# 正确
Div(H1("标题"), cls="box")
```

### 静态文件 404

**原因**：源代码服务配置的 `static_path` 与实际静态目录不一致。

**修复**：所有 CSS/JS 内联到 `Style()` / `Script()`：
```python
app, rt = fast_app(
    hdrs=(Style("body { margin:0; }"),)
)
```

### pywebview 窗口白屏

1. 检查 FastHTML 服务是否在运行：浏览器访问 `http://127.0.0.1:5001`
2. 如果浏览器能访问但窗口白屏 → 服务启动时序问题，添加 `wait_for_server()`
3. 如果都访问不了 → 端口被占用，使用 `find_free_port()` 自动探测

### HTMX 请求返回完整页面而非片段

**原因**：请求缺少 `HX-Request` 头。

**修复**：确认 HTMX 属性拼写正确（用下划线）：
```python
Button("加载", hx_get="/data", hx_target="#result")
```

---

## 三、源代码启动与依赖

### `启动.bat` 找不到 Python 或版本过低

项目模板要求 Python 3.11+。确认 Python 已加入 PATH；启动器会报告当前解释器版本。

### 启动时缺少依赖

真实项目应由 `launcher.json` 设置 `use_venv=true`。启动器会在项目目录创建 `.venv`，逐条检查 `requirements.txt` 并把缺失依赖安装到该环境。检查 `requirements.txt` 是否包含运行依赖，查看 `启动诊断.log` 获取 pip 的错误信息；不要改用用户全局 Python。

### pywebview 窗口白屏

1. 用浏览器打开 `http://127.0.0.1:<PORT>/healthz`，确认源代码服务有响应。
2. 若服务不可达，查看控制台与 `启动诊断.log` 中的启动错误，并确认端口可用。
3. 若服务可达但窗口白屏，检查入口是否在创建窗口前等待服务就绪，并使用 `127.0.0.1`。
4. Windows 桌面窗口还需要 Microsoft WebView2 Runtime；启动器会提示如何安装。

### HTMX 请求返回完整页面而非片段

**原因**：请求缺少 `HX-Request` 头。

**修复**：确认 HTMX 属性拼写正确（用下划线）：
```python
Button("加载", hx_get="/data", hx_target="#result")
```

---

## 四、组合场景排障（本技能特有）

### 窗口白屏但 HTTP 服务正常

**根因**：pywebview 加载 URL 时 FastHTML 服务尚未就绪。

**修复**：在开窗口前等待服务就绪：
```python
import requests
for _ in range(30):
    try:
        requests.get(f"http://127.0.0.1:{PORT}", timeout=1)
        break
    except:
        import time; time.sleep(1)
```

### 关闭窗口后进程不退出

**根因**：uvicorn 线程不是 daemon 线程。

**修复**：`threading.Thread(target=run_server, daemon=True)`

### 端口被占用

**根因**：固定端口冲突。

**修复**：使用 `find_free_port()` 自动探测空闲端口。

### 源代码窗口能打开但页面加载失败

**根因**：使用 `localhost` 而非 `127.0.0.1`，某些环境 localhost 解析被拦截。

**修复**：URL 中一律用 `http://127.0.0.1:{PORT}`。

### Windows 控制台中文乱码

**根因**：Windows 控制台默认 GBK 编码。

**修复**：
- 代码输出中不要使用 emoji
- 使用 `[OK]` / `[FAIL]` 替代 ✅ / ❌
- 必要时在入口设置 `sys.stdout.reconfigure(encoding='utf-8')`

### WebView2 运行时缺失

**根因**：用户电脑未安装 WebView2 Runtime（Windows 10/11 通常已内置）。

**修复**：提示用户下载安装 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。

### `run_command` 120s 超时导致项目操作中断

**现象**：Agent 用单条 shell 命令（heredoc / `echo >`）一次性创建十几个骨架文件，命令执行超过 `run_command` 工具默认的 120 秒超时 → 被强制中断 → 项目半成品、进程「已停止」，任务失败。

**根因**：`run_command` 工具默认超时 **120 秒**。单条 shell 命令批量造文件（`cat <<'EOF' > file`、`echo ... > file` 连写多个文件）耗时易超限，且超时后无法部分恢复。

**修复**：
1. **创建源码/配置/资源文件必须逐文件使用 Write/Edit 工具**（每个文件独立、可超时隔离、可并行）。严禁 `cat <<'EOF' > file`、`echo ... > file` 在一个命令里连写多个文件。
2. **`run_command` 只做真正需要 shell 的操作**：启动服务、同步依赖或运行质量检查。任何可能超过 120s 的操作都应设置更长超时（如 `timeout=600`），或后台运行并轮询确认完成。
3. **骨架用 bootstrap 脚本**：新建项目一律跑 `bootstrap_project.ps1`（或 `.sh`）生成骨架，禁止为「并行建骨架」而把多文件塞进一条终端命令。
4. **耗时操作必须带足超时**：依赖安装、环境同步或完整质量检查可能超过 120s，应显式延长超时或后台运行。
5. **失败即拆步**：一旦某命令超时，把它拆成更小的步骤（如先建目录 → 再逐文件 Write → 再单独 `uv sync` → 再单独启动源代码应用），每步独立可验证。

### HTTP 200 但后台业务子进程未就绪

**现象**：FastHTML 主服务返回 HTTP 200，但应用依赖的后台业务子进程（如 Hermes 网关、第三方 LLM 代理等）已崩溃或尚未就绪，导致相关功能不可用。

**根因**：只检查了 FastHTML 主服务，没有验证后台子进程的健康状态。子进程故障不影响主服务响应，但业务功能依赖子进程。

**修复**：
1. 单独检查每个业务健康端点（如 `http://127.0.0.1:8642/health`），并确认应用在依赖服务就绪后才提供相关功能。
2. 从 `启动.bat` 启动应用并查看控制台与 `启动诊断.log`，确认子进程启动日志没有错误。
3. 检查子进程监听端口是否可达（Windows 可用 `netstat -ano | findstr <port>`）。

---

### UI 视觉质检常见误报与修复

> 以下案例来自 `examples/01-hermes-desktop` 的 `ui_window_verify.py` 实际运行，2026-08-08 / 08-09 验证。

**现象**：脚本报告"几何重叠"或"对比度不达标"的缺陷，但人工视觉检查页面显示正常。

**根因 1：被裁剪元素产生假重叠**

可滚动容器（`overflow:auto/hidden`）内被滚出可视区的子元素，其 `getBoundingClientRect` 仍落在容器坐标内，会与底部固定元素算出「假重叠」。

**修复**：脚本已加 `isClipped()` 守卫（沿祖先链检查是否越出任一 `overflow` 非 `visible` 祖先的可视边界），裁剪元素不参与重叠与对比度计算。

**根因 2：浅色主题文字对比度不达标**

在 `examples/01-hermes-desktop` 上，浅色主题的 CSS 变量 `--text-faint`、`--text-dim`、`--accent` 在浅色背景上的对比度比值分别为 2.39、2.97、4.16，均低于 WCAG 2.1 AA 标准要求的 4.5:1。脚本正确检出这些缺陷，但人工视觉检查时因颜色"看起来还行"而容易忽略。

**修复**：将 `--text-faint` 从浅灰调深、`--text-dim` 从灰调深、`--accent` 从浅蓝调深，确保所有文字颜色与背景对比度 ≥ 4.5:1。共修复 **6 处**对比度问题。

**根因 3：侧边栏纵向溢出导致按钮不可达**

侧边栏容器 `overflow:visible`（默认值），内部 `conv-list` 设置了 `min-height` 导致内容超出容器高度，底部按钮被裁切且无法滚动到达。脚本正确检出了横向/纵向溢出。

**修复**：将侧边栏设为 `overflow-y:auto` 并移除 `conv-list` 的 `min-height`。

**验证结果**：修复后 `ui_window_verify.py` 复跑 **0 缺陷通过**。

**经验总结**：
- `isClipped()` 守卫是重叠检测的必备组件，否则可滚动容器内元素会产生大量假阳性。
- 浅色主题的文字颜色必须用工具验证对比度，人工视觉不可靠（人眼对低对比度不敏感）。
- 可滚动容器必须显式设置 `overflow:auto` 或 `overflow-y:auto`，禁止依赖 `visible` 默认值。

---

## 五、测试夹具与 db schema 对齐（防止 fixture rot）

> 由「测试夹具与 db schema 对齐」实战复盘沉淀。测试夹具的 `insert` 字段若与真实表 schema 不一致，会导致整批测试静默失败，且错误定位成本高。

### fixture 引用不存在的列，整批测试静默失败

**现象**：pytest fixture 凭印象写 `insert` 字典，引用了 db 模型**不存在的列**，例如：

- `Expense.subject_code` / `Expense.cost_element` / `Expense.batch_no` —— 真实模型只有 `subject_id / person_id / description / amount / phase / caliber ...`
- `Organization.code` / `Organization.is_rd_unit` / `Organization.district` —— 真实表只有 `id / level / name / parent_id`，上述字段均为凭记忆臆造

**后果**：整批测试在收集/运行时静默失败，且错误信息是"列不存在"而非"测试逻辑错"，排错成本高（曾因此导致 13 个新测试全挂）。

**根因**：测试用例不是由真实 db 模型**生成**的，而是 AI/人凭记忆构造；技能此前缺少"fixture 字段必须 1:1 对齐真实 schema"的约束，也没有任何自动化护栏。

**修复（强制规则）**：
1. 任何 fixture 的 `insert` 字典键，**必须**来自对应表真实列；禁止想象字段。
2. 新增/修改 db 模型列后，必须同步更新所有引用该表的 fixture（反之同理）。
3. 项目**必须**接入 `fixture_schema_helper.assert_fixture_matches_schema`，在 pytest 收集或测试内做契约校验，漂移即失败。

### 用 fixture_schema_helper 做契约校验

`scripts/fixture_schema_helper.py`（纯标准库，可复制到任意项目）：

```python
from fixture_schema_helper import assert_fixture_matches_schema

def test_expense_fixture_align(fresh_db):
    rows = [{"subject_id": 1, "person_id": 1, "amount": 100.0,
             "phase": "研究", "caliber": "高企认定"}]
    # 若 rows 出现 subject_code 等不存在的列，立即 AssertionError
    assert_fixture_matches_schema(fresh_db.t.expense, rows, "expense")
```

- 兼容 fastlite `Table.__columns__`、`dataclass.__dataclass_fields__`、`pydantic.model_fields`。
- 脚本自带自测：`python fixture_schema_helper.py` 能抓到故意构造的漂移并退出码 1。

**落地位置**：
- 在 `conftest.py` 或各 `test_*.py` 的顶部，用一条参数化测试覆盖所有表的 fixture 对齐，作为**第一道门禁**先于业务逻辑测试运行。
- 与 `09-Check&Test&Debug/Test/01-test-driven-development.md` 的"测试驱动门禁"互为补充：TDD 管逻辑，本规则管**数据契约**。

**关联门禁**（与 `release_gate.py` 叠加）：
- `release_gate.py` → 流程级门禁（pytest 全绿后继续源代码项目交付）
- `fixture_schema_helper` → 测试内契约（从根上不让漂移的 fixture 进绿）
