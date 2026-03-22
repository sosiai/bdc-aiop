# 权限矩阵

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-16 |

---

## 1. 权限格式

**权限格式**: `{子系统}:{资源}:{操作}`

**示例**:
- `dg:ocr:submit` - 提交 OCR 任务
- `mon:alerts:manage` - 管理告警

---

## 2. 角色定义

### 2.1 超级管理员

| 权限 | 说明 |
|------|------|
| `*:*:*` | 所有权限 |

### 2.2 市级管理员

| 子系统 | 资源 | 操作 | 说明 |
|--------|------|------|------|
| dg | template | read | 查看公用模板 |
| dg | template | copy | 复制公用模板 |
| dg | datasource | read | 查看公用数据源 |
| mon | dashboard | read | 查看全市统计 |
| mon | alerts | read | 查看全市告警 |

### 2.3 区县管理员

| 子系统 | 资源 | 操作 | 说明 |
|--------|------|------|------|
| dg | archive | manage | 管理本区县档案 |
| dg | template | manage | 管理本区县模板 |
| dg | template | create | 创建模板 |
| dg | template | update | 更新模板 |
| dg | template | delete | 删除模板 |
| dg | field | manage | 管理业务字段 |
| dg | task | manage | 管理 OCR 任务 |
| dg | task | create | 创建任务 |
| dg | task | execute | 执行任务 |
| dg | task | cancel | 取消任务 |
| dg | datasource | manage | 管理本区县数据源 |
| dg | result | verify | 校验识别结果 |
| mon | dashboard | read | 查看本区县统计 |
| sys | user | manage | 管理本区县用户 |

### 2.4 区县数据治理人员

| 子系统 | 资源 | 操作 | 说明 |
|--------|------|------|------|
| dg | archive | read | 查看档案 |
| dg | archive | upload | 上传档案 |
| dg | template | read | 查看模板 |
| dg | field | read | 查看业务字段 |
| dg | task | read | 查看任务 |
| dg | task | create | 创建任务 |
| dg | result | read | 查看识别结果 |
| dg | result | verify | 校验识别结果 |

---

## 3. 子系统编码

| 子系统编码 | 子系统名称 | 说明 |
|------------|------------|------|
| dg | 数据治理 | OCR、模板、档案 |
| mon | 监控预警 | 统计、告警 |
| wo | 工单管理 | 工单处理 |
| kb | 知识库 | 知识文档 |
| bi | 智能分析 | 数据分析 |
| hm | 主机管理 | 主机监控 |
| dp | 数据处理 | ETL |
| wf | 流程编排 | 工作流 |
| tk | 效率工具 | 工具集 |
| sys | 系统管理 | 用户、角色 |

---

## 4. 操作编码

| 操作编码 | 说明 |
|----------|------|
| read | 查看 |
| create | 创建 |
| update | 更新 |
| delete | 删除 |
| manage | 管理（含 read/create/update/delete） |
| execute | 执行 |
| cancel | 取消 |
| verify | 校验 |
| export | 导出 |
| import | 导入 |

---

## 5. 相关文档

| 文档 | 路径 |
|------|------|
| 需求规格说明书 | `docs/01-requirements/srs.md` |
| API 概述 | `docs/05-api/overview.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-16
