# 术语表

> 面向零基础用户，解释本技能中出现的专业术语。

## A

### APP
Application 的缩写，即"应用程序"。

## C

### CLI
Command-Line Interface，命令行界面。需要用户在终端中输入命令来操作。

## D

## E

### EXE
Windows 可执行文件（`.exe`），双击即可运行，不需要安装 Python。

## F

### FastHTML
Python Web 框架。用 Python 写 HTML 页面，不需要写 JavaScript。

### Fastlite
FastHTML 自带的 SQLite 数据库工具，让数据存取变得简单。

### FT 组件
FastTags 的简称。用 Python 函数生成 HTML 标签的方式，如 `H1("标题")` 生成 `<h1>标题</h1>`。

## H

### HTMX
前端库。让 HTML 标签通过属性实现动态交互（局部刷新），无需写 JavaScript。

## I

### 内联
把 CSS 样式或 JavaScript 代码直接写在 HTML 中，而不是放在外部文件中。

## P

### EXE
Windows 可执行文件。本技能默认交付源代码项目；用户明确要脱离 Python 环境分发时，可走 `references/08-delivery.md` 的第四种交付形态「EXE 安装包」（PyInstaller 打包 + Inno Setup 制作安装包，要点见该节）。

### 源代码启动器
本技能使用 `启动.bat` 调用 `launcher.py`，按项目配置创建或复用 `.venv`、安装已声明的运行依赖并启动源代码应用。完整规则见 `references/08-delivery.md` §第一形态。

### 冒烟检查（Smoke Check）
源代码启动后的基础检查：确认本地 HTTP 服务、关键业务健康端点和页面可访问。

### pip
Python 的包安装工具，用于安装第三方库。

## S

### SQLite
轻量级本地数据库，数据存在一个文件中，无需安装数据库服务器。

### SSE
Server-Sent Events，服务器主动向前端推送数据的技术（如进度更新、实时消息）。

### static_path
FastHTML 中配置静态文件（CSS/JS/图片）目录的参数。源代码项目应按项目结构明确配置静态资源目录。

## U

### uv
新一代 Python 包管理器，比 pip 更快。本技能的默认包管理工具。

### uvicorn
Python 的 ASGI 服务器，用于运行 FastHTML 应用。

## V

### venv
Virtual Environment，虚拟环境。隔离项目依赖，避免不同项目依赖冲突。

## W

