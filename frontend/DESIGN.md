---
name: BDC-AIOP Design System
colors:
  # 亮色模式
  background: "#FFFFFF"
  foreground: "#252525"
  card: "#FFFFFF"
  card_foreground: "#252525"
  popover: "#FFFFFF"
  popover_foreground: "#252525"
  primary: "#5982E6"           # 主色 - 企业蓝
  primary_foreground: "#FAFAFA"
  secondary: "#F5F5F5"
  secondary_foreground: "#3451B2"
  muted: "#F5F5F5"
  muted_foreground: "#8C8C8C"
  accent: "#F5F5F5"
  accent_foreground: "#3451B2"
  destructive: "#D92D20"
  border: "#EBEBEB"
  input: "#EBEBEB"
  ring: "#B3B3B3"

  # 暗色模式
  "background-dark": "#252525"
  "foreground-dark": "#FAFAFA"
  "card-dark": "#3451B2"
  "card_foreground-dark": "#FAFAFA"
  "primary-dark": "#5982E6"
  "secondary-dark": "#3E3E3E"
  "muted-dark": "#3E3E3E"
  "muted_foreground-dark": "#A6A6A6"
  "border-dark": "#1A1A1A"
  "ring-dark": "#595959"

  # 语义化 Token
  workspace_bg: "#F5F5F5"
  workspace_bg_dark: "#252525"
  panel_bg: "#FFFFFF"
  panel_bg_dark: "#333333"
  panel_elevated: "#FAFAFA"
  panel_elevated_dark: "#3E3E3E"
  panel_muted: "#F0F0F0"
  panel_muted_dark: "#1A1A1A"

  # 状态色
  status_success: "#3BA55D"
  status_warning: "#FFC300"
  status_danger: "#D92D20"
  status_info: "#4A90D9"

  # 置信度
  confidence_high: "#3BA55D"
  confidence_medium: "#FFC300"
  confidence_low: "#D92D20"

  # 图表色
  chart_1: "#5982E6"
  chart_2: "#3BA55D"
  chart_3: "#665770"
  chart_4: "#D92D20"
  chart_5: "#FFC300"

typography:
  font_family: "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"
  h1:
    fontFamily: "Inter"
    fontSize: "1.875rem"
    fontWeight: "600"
    lineHeight: "1.2"
  h2:
    fontFamily: "Inter"
    fontSize: "1.5rem"
    fontWeight: "600"
    lineHeight: "1.3"
  h3:
    fontFamily: "Inter"
    fontSize: "1.25rem"
    fontWeight: "600"
    lineHeight: "1.4"
  body:
    fontFamily: "Inter"
    fontSize: "0.875rem"
    fontWeight: "400"
    lineHeight: "1.5"
  caption:
    fontFamily: "Inter"
    fontSize: "0.75rem"
    fontWeight: "400"
    lineHeight: "1.4"
  label:
    fontFamily: "Inter"
    fontSize: "0.875rem"
    fontWeight: "500"
    lineHeight: "1.4"

spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  "2xl": "48px"

border_radius:
  none: "0px"
  sm: "4px"
  md: "8px"
  lg: "12px"
  xl: "16px"
  full: "9999px"

shadows:
  sm: "0 1px 2px 0 rgb(0 0 0 / 0.05)"
  md: "0 4px 6px -1px rgb(0 0 0 / 0.1)"
  lg: "0 10px 15px -3px rgb(0 0 0 / 0.1)"
  xl: "0 20px 25px -5px rgb(0 0 0 / 0.1)"

z_index:
  dropdown: "1000"
  sticky: "1100"
  modal: "1300"
  popover: "1400"
  tooltip: "1500"

transitions:
  fast: "150ms"
  normal: "300ms"
  slow: "500ms"
  easing: "cubic-bezier(0.4, 0, 0.2, 1)"
---

# BDC-AIOP Design System

## Overview

BDC-AIOP（Business Data Center - AI Operation Platform）是一个企业级数据治理工作台，采用现代企业设计语言，专注于清晰、专业和高效的用户体验。

## Design Philosophy

### 1. 清晰优先（Clarity First）
界面元素有明确的层次结构，用户能快速定位关键信息和操作入口。减少视觉噪音，让数据和内容成为焦点。

### 2. 企业专业（Enterprise Professional）
采用蓝色主色调传递信任和专业感，配合中性色系营造稳重的工作氛围。避免过于花哨的设计，保持商务场景的适用性。

### 3. 高效操作（Efficient Operation）
工作台布局紧凑但不过密，操作路径短，常见任务一步直达。状态反馈及时，操作结果明确。

## Color System

### Primary Colors
- **Primary (#5982E6)**: 企业蓝，用于主要按钮、链接、焦点状态
- **Primary Foreground (#FAFAFA)**: 白色，用于 primary 背景上的文字

### Neutral Colors
- **Background (#FFFFFF)**: 页面背景，亮色模式下纯白
- **Foreground (#252525)**: 主文本色，深灰接近黑但不刺眼
- **Border (#EBEBEB)**: 分割线、输入框边框
- **Muted (#F5F5F5)**: 次要背景区域

### Semantic Colors
- **Success (#3BA55D)**: 操作成功、验证通过、高置信度
- **Warning (#FFC300)**: 警示、注意、中等置信度
- **Destructive (#D92D20)**: 危险操作、错误、低置信度
- **Info (#4A90D9)**: 信息提示

### Dark Mode
暗色模式使用深灰色系而非纯黑，降低对比度疲劳：
- 背景使用 #252525 而非 #000000
- 卡片使用 #333333 提供微弱层次
- 边框使用 #1A1A1A 几乎融入背景

## Typography

使用 **Inter** 作为主字体，这是一款专为屏幕阅读优化的现代无衬线字体。

| 层级 | 字号 | 字重 | 行高 | 用途 |
|------|------|------|------|------|
| H1 | 30px | 600 | 1.2 | 页面标题 |
| H2 | 24px | 600 | 1.3 | 区块标题 |
| H3 | 20px | 600 | 1.4 | 卡片标题 |
| Body | 14px | 400 | 1.5 | 正文内容 |
| Caption | 12px | 400 | 1.4 | 辅助说明 |
| Label | 14px | 500 | 1.4 | 表单标签 |

## Spacing System

采用 4px 基础单位的级数系统：

| Token | 值 | 用途 |
|-------|-----|------|
| xs | 4px | 图标与文字间距 |
| sm | 8px | 紧凑元素间距 |
| md | 16px | 标准间距 |
| lg | 24px | 区块间距 |
| xl | 32px | 大区块间距 |
| 2xl | 48px | 页面级间距 |

## Border Radius

| Token | 值 | 用途 |
|-------|-----|------|
| none | 0px | 输入框、严格对齐的场景 |
| sm | 4px | 小标签、小按钮 |
| md | 8px | 按钮、卡片（默认） |
| lg | 12px | 模态框、大卡片 |
| xl | 16px | 特殊强调元素 |
| full | 9999px | 圆形按钮、头像 |

## Shadows

| Token | 用途 |
|-------|------|
| sm | 输入框聚焦、可点击卡片 |
| md | 下拉菜单、浮层 |
| lg | 模态框、通知 |
| xl | 特殊强调的浮层 |

## Component Guidelines

### Buttons

**Primary Button**
- 背景: primary (#5982E6)
- 文字: primary-foreground (#FAFAFA)
- 圆角: md (8px)
- Hover: 亮度提升 10%
- Active: 亮度降低 5%

**Secondary Button**
- 背景: secondary (#F5F5F5)
- 文字: secondary-foreground (#3451B2)
- 边框: border (#EBEBEB)
- Hover: 背景变为 #EBEBEB

**Destructive Button**
- 背景: destructive (#D92D20)
- 文字: 白色
- 用于删除、取消等不可逆操作

### Cards
- 背景: card (#FFFFFF) / card-dark (#333333)
- 边框: border (#EBEBEB) / border-dark (#1A1A1A)
- 圆角: lg (12px)
- 内边距: 16px 或 24px
- 阴影: sm（默认）

### Form Inputs
- 背景: background (#FFFFFF)
- 边框: input (#EBEBEB)
- 圆角: md (8px)
- 内边距: 8px 12px
- Focus: ring (#B3B3B3) + 2px offset

### Status Indicators
- **高置信度**: status_success (#3BA55D) - 绿色
- **中置信度**: status_warning (#FFC300) - 黄色
- **低置信度**: status_danger (#D92D20) - 红色
- **信息**: status_info (#4A90D9) - 蓝色

## Dark Mode

暗色模式不是简单的颜色反转，而是经过精心调整的配色方案：

1. **背景层级**: 使用深灰（#252525, #333333, #3E3E3E）而非纯黑，保持层次感
2. **对比度控制**: 降低整体对比度，减少眼睛疲劳
3. **语义一致性**: 状态色在两种模式下保持相同色相，仅调整明度

切换方式：通过 Tailwind 的 `dark:` 变体自动应用

## Accessibility

- 所有颜色组合符合 WCAG 2.1 AA 标准
- 焦点状态使用 ring token 明确指示
- 交互元素最小点击区域 44x44px
- 支持键盘导航和屏幕阅读器

## Tailwind CSS Integration

这些设计 token 已集成到 Tailwind CSS 配置中：

```js
// tailwind.config.js 引用方式
// 颜色: bg-primary, text-primary, border-primary
// 间距: p-md, m-lg, gap-sm
// 圆角: rounded-md, rounded-lg
// 阴影: shadow-sm, shadow-md
```

直接在 HTML 中使用：
```html
<button class="bg-primary text-primary-foreground rounded-md px-4 py-2">
  主要操作
</button>
```
