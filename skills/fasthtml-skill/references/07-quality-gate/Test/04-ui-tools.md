# 实测要点

> 架构约束与质量检查相关的实测要点汇总。

---

## 一、HTML 结构审计脚本

| 脚本 | 用途 |
|------|------|
| `scripts/ui_audit.py` | 纯 HTTP + bs4 结构审计 |
| `scripts/ui_headless_verify.py` | HTML 结构验证 |

## 二、DOM 断言检查能力

DOM 断言式检查（图标名当文本 / 几何重叠 / WCAG 对比度 / 横向溢出 / 空白页）是可靠且独立于显示器的核心能力。对运行中的本地 HTTP 服务做 HTML 解析与计算样式推断即可覆盖结构层问题。

### 重叠检测

可滚动容器（`overflow:auto/hidden`）内被滚出可视区的子元素，其 `getBoundingClientRect` 仍落在容器坐标内，会与底部固定元素算出假重叠。须用 `isClipped()` 守卫沿祖先链检查是否越出任一 `overflow` 非 `visible` 祖先的可视边界，裁剪元素不参与计算。

### 对比度

浅色主题的文字颜色须确保与背景比值 ≥ 4.5:1（WCAG 2.1 AA）。DOM 断言可自动检出此类缺陷。

### 溢出

可滚动容器必须设为 `overflow:auto` 或 `overflow-y:auto`，禁止 `overflow:visible`（否则底部元素可能被裁切不可达）。

## 三、边界

- 机器检查只能覆盖可判定问题；纯主观审美按需人工判断，但不把人工截图当自动化验收。
