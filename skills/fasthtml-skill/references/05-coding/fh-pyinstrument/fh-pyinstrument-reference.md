# fh-pyinstrument 性能诊断（可选）

> **状态**：可选排障工具，不是应用运行时依赖。只有出现明确的慢请求/性能瓶颈时才使用。
>
> 上游：[AnswerDotAI/fh-pyinstrument](https://github.com/AnswerDotAI/fh-pyinstrument)；官方文档：https://AnswerDotAI.github.io/fh-pyinstrument/；许可证 Apache-2.0。
>
> 完整官方文档 = 文档站入口 + `index.md`（安装/配置/用法）+ `core.md`（API）。本技能同步 `index.md` 与 `core.md`：
> - 文档站入口：https://AnswerDotAI.github.io/fh-pyinstrument/
> - 本地首页镜像：`fh-pyinstrument-index.md`
> - 本地 API 页镜像：`fh-pyinstrument-core.md`
> 两者均由 `scripts/sync_upstream.py --ensure` 自动同步。

## 适用场景

FastHTML 应用的页面或接口明显变慢，且普通日志/计时无法定位到具体函数时：

- 定位响应时间花在哪个 handler、模板转换、数据库查询或异步等待；
- 分析 `ft_html` 等 fastcore/FastHTML 内部调用；
- 对比优化前后的函数级 self-time。

不要在正常开发/发布流程中默认启用：它会增加请求开销、暴露 profiling 结果，并可能写入包含源码路径和业务数据的配置文件。

## 安装与使用

只在项目自己的 venv（或临时排障 venv）安装：

```bash
python -m pip install fh-pyinstrument
```

最小中间件用法：

```python
from fasthtml.common import *
from fh_pyinstrument import ProfileMiddleware

app, rt = fast_app()
app.add_middleware(ProfileMiddleware, save_dir='profiles')
```

访问任意页面并追加 `?profile=1` 查看 HTML 火焰图；再追加 `term=1` 把终端摘要输出到控制台。触发参数可用环境变量改名：

```bash
PYINSTRUMENT_TRIGGER=instrument
```

局部路由可用装饰器：

```python
from fh_pyinstrument import instrument

@rt("/slow")
@instrument
def slow():
    ...
```

保存的 `.pkl` 会话可用 `load_session()` + `render_session()` 加载，`Session.flat()` / `callers()` / `callees()` / `hot_paths()` 可分别看热点函数、调用方、被调用方和调用栈。

## 安全与收尾

- **禁止**在生产、公开网络或交付给最终用户的项目中默认启用；
- `profiles/` 不能提交到仓库，加入 `.gitignore`；
- 排障完成后移除 middleware/装饰器，重新跑全量测试与冒烟；
- 将 `fh-pyinstrument` 保持为开发期诊断依赖，不要将它写进面向用户的运行时 `pyproject.toml`/requirements。本技能不构建冻结产物，运行时排障依赖只按源码运行需要管理。

## 同步与工作流

- 官方文档首页：`web_files` 条目 `fh-pyinstrument-docs-index`，源为 `https://AnswerDotAI.github.io/fh-pyinstrument/index.md`；
- 官方 API 页：`web_files` 条目 `fh-pyinstrument-docs-core`，源为 `https://AnswerDotAI.github.io/fh-pyinstrument/core.md`；
- 两者随 `python scripts/sync_upstream.py --check/--ensure` 更新；文档站入口：https://AnswerDotAI.github.io/fh-pyinstrument/；
- 工作流入口：`references/07-quality-gate/Debug/01-debug-discipline.md` 的“性能瓶颈”一节。