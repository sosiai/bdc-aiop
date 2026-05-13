# 前端样式规范

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.1 |
| **创建时间** | 2026-03-24 |

---

## 1. 颜色系统

颜色定义在 `src/index.css` 的 `:root` 和 `.dark` 中，通过 CSS 自定义属性（CSS Variables）管理。

### 主色（Primary）

| Token | 亮色模式 | 暗色模式 | Hex（近似） |
|-------|---------|---------|------------|
| `--primary` | `oklch(0.5982 0.10687 182.4689)` | `oklch(0.65 0.10687 182.4689)` | `#3B82F6` |
| `--primary-foreground` | `oklch(0.985 0 0)` | `oklch(0.985 0 0)` | `#FFFFFF` |

> **对应 Tailwind 类**：`bg-primary` / `text-primary` / `hover:bg-primary/90`

### 完整色彩 Token

| Token | 亮色模式 | 暗色模式 | 用途 |
|-------|---------|---------|------|
| `--background` | `oklch(1 0 0)` | `oklch(0.145 0 0)` | 页面背景 |
| `--foreground` | `oklch(0.145 0 0)` | `oklch(0.985 0 0)` | 正文文字 |
| `--primary` | `oklch(0.5982 0.10687 182.4689)` | `oklch(0.65 0.10687 182.4689)` | 主色 |
| `--secondary` | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` | 次要色 |
| `--muted` | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` | 弱化背景 |
| `--accent` | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` | 强调背景 |
| `--destructive` | `oklch(0.577 0.245 27.325)` | `oklch(0.704 0.191 22.216)` | 危险/错误 |
| `--border` | `oklch(0.922 0 0)` | `oklch(1 0 0 / 10%)` | 边框 |
| `--ring` | `oklch(0.708 0 0)` | `oklch(0.556 0 0)` | 焦点环 |

---

## 2. 按钮规范

### Button 组件（`src/components/ui/button.tsx`）

使用 `class-variance-authority` 管理按钮变体。

| 变体（variant） | CSS 类 | 用途 |
|---------------|--------|------|
| `default` | `bg-primary text-primary-foreground hover:bg-primary/90` | **操作类按钮（默认）** |
| `destructive` | `bg-destructive text-white hover:bg-destructive/90` | 危险操作（如删除） |
| `outline` | `border bg-background shadow-xs hover:bg-accent` | 次要操作 |
| `secondary` | `bg-secondary text-secondary-foreground hover:bg-secondary/80` | 次要操作 |
| `ghost` | `hover:bg-accent hover:text-accent-foreground` | 极简操作 |
| `link` | `text-primary underline-offset-4 hover:underline` | 链接样式 |

### 操作类按钮使用规则

**必须使用 `variant="default"`（即 Primary 色）的场景：**
- 执行 / 开始 / 提交 / 确认 / 保存
- 创建 / 新增 / 编辑
- 保存并测试 / 保存并发布
- 登录 / 注册

**不得使用 Primary 色的场景：**
- 重置 / 取消 / 返回 / 上一步
- 清空 / 关闭 / 取消操作
- 辅助性次要操作（用 `outline` / `secondary` / `ghost`）

### 代码示例

```tsx
// ✅ 正确：操作类按钮使用 default variant
<Button variant="default">保存模板</Button>
<Button variant="default">执行提取</Button>

// ✅ 正确：次要/消极操作使用对应变体
<Button variant="outline">取消</Button>
<Button variant="ghost">返回</Button>
<Button variant="secondary">重置</Button>

// ❌ 错误：避免直接使用硬编码颜色类
<Button className="bg-blue-600 hover:bg-blue-700">保存</Button>  // 错误
```

---

## 3. 表单与选择器规范

### 3.1 基础原则

- 表单控件统一使用 `src/components/ui/` 下的 shadcn/ui 封装组件。
- 禁止为了修复单页问题，将线上表单控件替换为原生 HTML `select`、`dialog`、`checkbox` 作为长期方案。
- 所有下拉、字典、业务枚举项必须来自 API 或配置源，禁止在页面组件中硬编码。

### 3.2 Select 组件规范

项目统一使用 `src/components/ui/select.tsx` 提供的 `Select`、`SelectTrigger`、`SelectValue`、`SelectContent`、`SelectItem` 组合。

#### 使用要求

- `Select` 必须是受控组件，`value` 和 `onValueChange` 必须绑定到同一状态源。
- 占位文案通过 `SelectValue placeholder` 提供，不通过额外的假文本节点拼接。
- 如果业务存在“全部/未选择”语义，使用显式占位值，例如 `__all__`，禁止把空字符串直接作为 `SelectItem value`。
- 选项的 `label/value`、`code/name` 映射在 hook 或 store 层完成，页面只使用稳定值。
- 显式查询页面中，选择下拉仅更新筛选状态，不自动发起查询。

#### 推荐示例

```tsx
<Select value={batchValue} onValueChange={setBatchValue}>
  <SelectTrigger>
    <SelectValue placeholder="请选择档案批次" />
  </SelectTrigger>
  <SelectContent position="item-aligned">
    <SelectItem value="__all__">请选择档案批次</SelectItem>
    {options.map((item) => (
      <SelectItem key={item.value} value={item.value}>
        {item.label}
      </SelectItem>
    ))}
  </SelectContent>
</Select>
```

#### 禁止示例

```tsx
// ❌ 禁止：为了规避组件问题切回原生控件
<select value={value} onChange={(e) => setValue(e.target.value)} />

// ❌ 禁止：页面组件内直接处理 code/name 双向映射
<SelectItem value={item.name}>{item.code}</SelectItem>
```

### 3.3 查询表单规范

- 筛选区优先使用 `grid` 或 `flex` 保持同一行紧凑布局。
- “查询”“执行”“保存”“提交”使用 `Button variant="default"`。
- “重置”“取消”“返回”使用 `outline` 或 `secondary`。
- 查询结果刷新只能由显式按钮、分页切换或明确的自动加载逻辑触发，不得由占位态回显副作用触发。

---

## 4. 圆角与间距

| Token | 值 | 用途 |
|-------|---|------|
| `--radius` | `0.625rem` | 默认圆角 |
| `--radius-sm` | `calc(var(--radius) - 4px)` | 小圆角 |
| `--radius-md` | `calc(var(--radius) - 2px)` | 中圆角 |
| `--radius-lg` | `var(--radius)` | 大圆角 |
| `--radius-xl` | `calc(var(--radius) + 4px)` | 特大圆角 |

间距遵循 4px 基准网格系统（Tailwind 默认）。

---

## 5. 暗色模式

暗色模式通过 `.dark` 类切换。所有颜色 Token 在 `.dark` 下均有对应值，组件无需额外处理。

---

## 6. 相关文档

| 文档 | 路径 |
|------|------|
| UI 设计原则与规范 | `docs/02-design/ui-design-principles.md` |
| 模板验证界面设计 | `docs/02-design/template-validation-ui.md` |
| 组件源代码 | `src/components/ui/` |
