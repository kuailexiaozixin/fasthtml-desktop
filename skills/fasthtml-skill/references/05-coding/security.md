# Web 应用安全（认证 / 会话 / CSRF / XSS）

> 本专题覆盖 fasthtml-skill 应用的 **Web 层安全**，与 `02-architecture/16-non-functional.md` 的本地文件/日志脱敏、`05-coding/fasthtml-fastapi.md` 的 API 认证、`05-coding/pywebview-shell.md` 的 `webview.token` 禁令协同，构成完整安全视图。
> 适用前提：本技能默认是**本地桌面 EXE**（单用户、本机 uvicorn）；**带登录/多人访问/公网部署**时才需要本文大部分内容。纯本地单用户工具至少遵守 §7「密钥管理」与 §6「输入与 XSS」。
> 权威来源：FastHTML 官方文档 [OAuth](https://www.fastht.ml/docs/explains/oauth.html)、官方示例库 [AnswerDotAI/fasthtml-example](https://github.com/AnswerDotAI/fasthtml-example)（`oauth_example/`、`passkey/`、`image_app_session_credits/`），本机核对日期 2026-12-12。

---

## 1. 安全设计工作流（先判场景，再逐层落实）

带认证的 FastHTML 应用按下列顺序建立防线，每一步都是下一步的前置：

```
① 判场景 → ② 密钥外置(env) → ③ 选认证方式 → ④ 会话与鉴权门禁
   → ⑤ CSRF/XSS 防护 → ⑥ 行级隔离 → ⑦ 回归验证
```

1. **判场景**：本地单用户工具（安全从简）vs 带登录/公网（完整防线）——决定投入级别。
2. **密钥外置**：所有 client_id/secret/API Key 走环境变量或 config，fail-fast（见 §7）。
3. **选认证方式**：OAuth 社交登录 / passkey(WebAuthn) / 自建账号（见 §2、§5）。
4. **会话与鉴权门禁**：`secret_key` + `Beforeware` 未登录拦截（见 §3、§4）。
5. **CSRF/XSS 防护**：OAuth `state` + FT 组件自动转义（见 §5、§6）。
6. **行级隔离**：`xtra()` 把数据访问绑到当前身份，防越权（见 §4）。
7. **回归验证**：登录/登出/越权/伪造 state 四类用例写进 pytest（见 §8）。

---

## 2. OAuth 社交登录（推荐，免自管密码）

FastHTML 内置 `fasthtml.oauth`，支持 `GoogleAppClient` / `GitHubAppClient` / `HuggingFaceClient` / `DiscordAppClient`。**优先用它而非自建用户名密码**——省去密码存储、找回、爆破防护等负担。

### 2.1 两条路线（按复杂度的决策树）

```
只是拿到用户资料？ → 直接用 Client：login_link() → 回调 retr_info()
需要"登录态 + 路由鉴权 + 数据库用户"？ → 用 OAuth 类 + 自定义 Auth 子类
```

### 2.2 推荐写法：`OAuth` 类 + `Auth` 子类（官方 `oa.py`）

```python
import os
from fasthtml.common import *
from fasthtml.oauth import GoogleAppClient, OAuth

client = GoogleAppClient(os.environ["AUTH_CLIENT_ID"], os.environ["AUTH_CLIENT_SECRET"])

class Auth(OAuth):
    def get_auth(self, info, ident, session, state):
        # 授权决策：只有验证过的 answer.ai 邮箱放行；返回 False/None → 打回 /login
        email = info.email or ''
        if info.email_verified and email.split('@')[-1] == 'answer.ai':
            return RedirectResponse('/', status_code=303)

app, rt = fast_app()
oauth = Auth(app, client)   # 自动注册 /redirect /logout + beforeware

@rt
def index(auth): return P('Logged in!'), A('Log out', href='/logout')

@rt
def login(req): return Div(P("Not logged in"), A('Log in', href=oauth.login_link(req)))
```

**`OAuth(app, client)` 自动做的事**（理解它才能正确配置）：
- 注册回调 `/redirect`、登出 `/logout`；开发者自己实现 `/login` 和 `/error`（OAuth 失败时错误体在 `session['oauth_error']`）。
- 注册 **beforeware**：未登录访问受保护路由 → 重定向 `/login`；已登录则调用 `check_invalid()`（默认 `False`，可覆盖为「封禁用户强制登出」）。
- 回调里把用户信息交给 `get_auth(self, info, ident, session, state)`，成功则写入 `session['auth']`（含 `ident` 身份），此后路由可用 `auth` 参数取身份。
- **登出**：`session.pop('auth', None)` 或直接跳 `/logout`。

### 2.3 极简写法（只需资料，官方 `minimal.py`）

```python
from fasthtml.oauth import GitHubAppClient
client = GitHubAppClient(os.getenv("AUTH_CLIENT_ID"), os.getenv("AUTH_CLIENT_SECRET"))
@app.get            # 或 @rt
def index(): return A("Login", href=client.login_link("/redirect"))
@app.get('/redirect')
def redirect(code: str, request, session):
    info = client.retr_info(code, "/redirect")   # auth code 一次性，立即换资料
    return P(json.dumps(info))
```

### 2.4 OAuth 落地五条铁律（实测/官方文档要点）

1. **密钥外置**：`client_id`/`client_secret` 从环境变量读，禁止硬编码（见 §7）。
2. **回调只存 path**：保存 `"/auth_redirect"` 而非完整 URL——部署时 host/port 从 `localhost:8000` 变正式域名时无需改代码（用 `redir_url(request, path)` 生成完整回调）。
3. **auth code 一次性**：回调里**立即** `retr_info(code, ...)` 换 token/资料，不要缓存复用 code。
4. **token 撤销可选**：登出只清本地 session；要真正撤销授权需存 `client.token["access_token"]` 并 POST provider 的 revoke URL（如 Google `https://accounts.google.com/o/oauth2/revoke`），并非所有 provider 支持、FastHTML 未内置。
5. **legacy 示例警示**：官方 `oauth_example/database.py` 明确标注 **"legacy example, not recommended for use"**——不要把它当安全范例照抄；用 §2.2 的 `OAuth` 类方案。这点二手文章常搞错。

---

## 3. 会话（session）安全：签名语义与正确用法

### 3.1 session 是什么（关键认知，别搞错）

FastHTML 的 `session` 来自 **签名 cookie**：
- **cryptographically signed**：内容带 HMAC 签名，用户**改不了**（篡改即失效）——所以能安全存放 `user_id` 等不想暴露的值；
- **但不加密**：签名只防篡改、**不防查看**（机制等价于 Starlette 的 `itsdangerous`）——**不要把密码、token 明文塞进 session**；
- 用 `fast_app(secret_key=...)` 指定签名密钥；**省略时**首次运行生成 `.sesskey` 文件，正式部署/只读文件系统必须显式提供（见 §7、云部署专题）。

### 3.2 存什么、不存什么

| 存 session ✅ | 不存 session ❌ |
|---|---|
| `user_id` / `ident` 身份键 | 密码、明文 token、PIN |
| `auth` 身份标记（`OAuth` 自动写） | 大量业务数据（应存 DB，session 只留 key） |
| `oauth_state`（CSRF，见 §5） | 敏感到"不能被用户看到"的内容（签名不加密） |
| 一次性 challenge（passkey，见 §5.3） | —— |

> 大量数据正确做法：`gens` 表按 `session_id` 存记录，session 只持 `session_id = str(uuid.uuid4())`（官方 `image_app_session_credits` 范例）。

---

## 4. 鉴权门禁与行级隔离（防未授权访问 / 越权）

### 4.1 Beforeware 全局门禁

未登录访问即拦截，skip 掉登录与回调路径（官方 from-scratch 范例）：

```python
def before(req, session):
    auth = req.scope['auth'] = session.get('user_id', None)
    if not auth: return RedirectResponse('/login', status_code=303)

bware = Beforeware(before, skip=['/login', '/auth_redirect'])
app, rt = fast_app(before=bware)
```

> 用 `OAuth` 类时这段已内置（§2.2），无需手写；自建认证时才需要。

### 4.2 行级隔离 `xtra()`（防越权的利器）

```python
counts.xtra(name=auth)   # 绑定：当前请求只能访问 name==auth 的那一行
```

**价值**：把数据访问范围绑到当前身份，而不是每个路由手写 `where user_id==auth`——既省事又降低"漏过滤导致数据泄露"的风险。多用户应用**强烈建议**采用。路由函数用 `auth` 参数拿身份（`def increment(auth)`），配合 `xtra()` 做到"只碰自己的数据"。

---

## 5. CSRF 防护（OAuth state + passkey challenge）

### 5.1 OAuth `state` 双重用途

`state` 随登录链接发出、OAuth 流程原样带回，官方明确两大用途：
1. **回到原页面**：放 `state='current_prompt: ...'`，回调读回继续之前的编辑；
2. **防 CSRF**（更重要的安全用途）：`oauth.login_link(state=<随机串>)`，回调校验 `state` 与 session 中存的是否一致——不一致即拒绝（OWASP 标准做法）。

```python
# 登录：生成随机 state 并存 session
state = secrets.token_urlsafe(32); session['oauth_state'] = state
link = client.login_link(state=state)

# 回调：先验 state 再换资料
@app.get('/auth_redirect')
def auth_redirect(code: str, session, state: str = None):
    if not state or state != session.pop('oauth_state', None):
        return Response('invalid state', status_code=400)
    ...
```

> 用 `OAuth` 类时，`oauth.login_link(req)` 内部已处理 state 的传递与校验，回调 `get_auth(..., state)` 能拿到它——优先用内置方案。

### 5.2 为什么本地桌面 EXE 一般不需要额外 CSRF

技能默认 EXE 是**单用户本机 uvicorn**（`127.0.0.1`），没有第三方站点诱导已登录浏览器的场景；CSRF 主要针对**公网多用户 + cookie 自动携带**。所以纯本地工具不必强加 state，但**一旦走 OAuth/公网部署，state 必须有**（与 `vercel-cloud-deploy.md` 协同）。

### 5.3 passkey / WebAuthn（无密码认证，最高安全档）

官方 `passkey/main.py` 演示 WebAuthn 无密码登录，要点（若项目要最强认证可参考）：
- **challenge 存 session、一次性消费**：注册 `session['uid']`、`challenges[uid]`；验证时 `session.pop('auth_challenge')` / `challenges.pop(uid)`——防重放。
- **校验来源**：`expected_origin`（http 仅 localhost/127.0.0.1，其余强制 https）+ `expected_rp_id=request.url.hostname`——防钓鱼。
- **`require_user_verification=True`** + 校验并更新 `sign_count`（`verification.new_sign_count`）——防签名重放。
- 依赖第三方 `webauthn` 包；FastHTML 只负责路由与 session，密码学由该库完成。

---

## 6. 输入与 XSS 防护

### 6.1 FT 组件默认转义（第一道防线）

FastHTML 的 FT 组件（FastTags）对文本子节点**自动 HTML 转义**：`P("<script>...")` 会输出 `&lt;script&gt;...`，不会执行。所以**正常用 `Div/P/Span(...)` 拼装内容就是 XSS 安全的**——这也是"界面即 Python 函数"的红利。

### 6.2 `NotStr`：谨慎使用的"逃生舱"

`NotStr("...")` 告诉 FastHTML **不要转义**、原样输出 HTML。它是必要的（渲染可信 HTML 片段、内联样式脚本），但也是最危险的 XSS 入口：
- **只对你自己构造的、或已 sanitize 的可信内容用** `NotStr`；
- **永远不要把用户输入 / 外部数据直接包进 `NotStr`**；
- 用户提供的富文本（Markdown/HTML）→ 先过 sanitize 库（如 bleach/nh3），再输出；
- 实测教训（见 `single-file-html-export.md`）：富文本片段想保留 `<b>` 标签才用 `NotStr`，且内容来自应用自身渲染。

### 6.3 其他 XSS 相关纪律

| 场景 | 做法 |
|---|---|
| 内联 JS 传数据 | 用 `json.dumps()` 序列化，别手拼字符串进 `<script>` |
| `hx-*` 属性带动态 URL | 用 `.to()` 生成（见 `ft-handlers-typing.md`），避免注入 |
| 文件名/路径回显 | 限制在用户选定目录内（见 `16-non-functional.md` 路径穿越） |
| 第三方 CDN 脚本 | 有 CSP 需求时自托管（见 `vercel-cloud-deploy.md` CDN/CSP 段） |

---

## 7. 密钥与配置管理（本地/云通用）

1. **环境变量优先**：`AUTH_CLIENT_ID` / `AUTH_CLIENT_SECRET` / `SESSKEY` / `*_API_KEY` 一律从 `os.environ` 读；缺失即 fail-fast（`os.environ["KEY"]` 而非 `.get()`），让错误在启动期暴露。
2. **不硬编码**：API Key、数据库口令、token、签名密钥都不写进源码（协同 `16-non-functional.md`「API Key 环境变量」）。
3. **`.sesskey` 处理**：本地首次运行可自动生成；**只读文件系统/云部署**必须 `fast_app(secret_key=os.environ["SESSKEY"])` 显式注入，且同部署所有实例共用一把（见 `vercel-cloud-deploy.md`）。
4. **日志脱敏**：不记录密钥、token、用户敏感参数（协同 `16-non-functional.md`）。
5. **pywebview 场景**：`webview.token` 是 JS↔Python 桥接内部密钥，**禁止业务读取/依赖**（见 `pywebview-shell.md`）。

---

## 8. 安全回归验证（pytest 四类用例）

带认证的交付前，除常规冒烟（见 `07-quality-gate/`）外补四类安全用例：

1. **未登录拦截**：未带 `auth`/`user_id` 访问受保护路由 → 303 跳 `/login`。
2. **登出生效**：`session.pop('auth')` 后 → 再访问受保护路由被拦截。
3. **越权隔离**：用户 A 的 `auth` 访问 B 的数据行 → `xtra()` 下拿不到（`counts.xtra(name=auth)` 断言）。
4. **伪造 state**：回调 `state` 与 session 不符 → 400 拒绝（OAuth 场景）。

> 这些用例与业务测试同仓维护（Red-Green-Refactor），是"认证功能"交付的必备门禁。

---

## 9. 速查：场景 → 必做安全项

| 场景 | 必做 |
|---|---|
| 纯本地单用户 EXE | §7 密钥外置 + §6.1 依赖 FT 转义；其余可简述 |
| + 数据库多用户（本机） | §3 session 语义 + §4 `xtra()` 行级隔离 |
| + OAuth 登录 | §2 OAuth 类 + §5.1 state 防 CSRF + §2.4 五铁律 |
| + 公网/Vercel | 上述全部 + §7.3 SESSKEY 注入 + `vercel-cloud-deploy.md` |
| 最强认证需求 | §5.3 passkey/WebAuthn |
