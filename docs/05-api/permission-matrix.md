# 权限矩阵

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 2.0 |
| **创建时间** | 2026-03-16 |
| **更新时间** | 2026-03-23 |
| **适用范围** | 数据治理模块 OCR 平台 |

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
| dg | template | publish | 发布正式模板 |
| dg | datasource | read | 查看公用数据源 |
| dg | model | read | 查看 OCR 模型配置 |
| dg | field | read | 查看业务字段 |
| dg | archiveType | read | 查看档案类型 |
| mon | dashboard | read | 查看全市统计 |
| mon | alerts | read | 查看全市告警 |
| sys | user | read | 查看用户列表 |
| sys | division | manage | 管理区县配置 |

### 2.3 区县管理员

| 子系统 | 资源 | 操作 | 说明 | 对应接口 |
|--------|------|------|------|----------|
| dg | archive | manage | 管理本区县档案 | 档案 CRUD、上传 |
| dg | template | manage | 管理本区县模板 | 模板 CRUD |
| dg | template | create | 创建模板 | POST /templates |
| dg | template | update | 更新模板 | PUT /templates/{id} |
| dg | template | delete | 删除模板 | DELETE /templates/{id} |
| dg | template | publish | 发布模板 | POST /templates/{id}/publish |
| dg | template | validate | 验证模板 | POST /templates/{id}/validate |
| dg | field | manage | 管理业务字段 | 字段 CRUD |
| dg | field | create | 创建业务字段 | POST /business-fields |
| dg | field | update | 更新业务字段 | PUT /business-fields/{id} |
| dg | task | manage | 管理 OCR 任务 | 任务管理 |
| dg | task | create | 创建任务 | POST /tasks |
| dg | task | execute | 执行任务 | POST /tasks/{id}/execute |
| dg | task | cancel | 取消任务 | POST /tasks/{id}/cancel |
| dg | task | pause | 暂停任务 | POST /tasks/{id}/pause |
| dg | task | resume | 恢复任务 | POST /tasks/{id}/resume |
| dg | datasource | manage | 管理本区县数据源 | 数据源 CRUD |
| dg | result | read | 查看识别结果 | GET /results |
| dg | result | verify | 校验识别结果 | POST /results/{id}/verify |
| dg | result | export | 导出识别结果 | POST /results/export |
| mon | dashboard | read | 查看本区县统计 | GET /dashboard |
| sys | user | manage | 管理本区县用户 | 用户 CRUD |

### 2.4 区县数据治理人员

| 子系统 | 资源 | 操作 | 说明 | 对应接口 |
|--------|------|------|------|----------|
| dg | archive | read | 查看档案 | GET /archives |
| dg | archive | upload | 上传档案 | POST /archives/upload |
| dg | archive | download | 下载档案 | GET /files/{id}/download |
| dg | template | read | 查看模板 | GET /templates |
| dg | template | validate | 验证模板 | POST /templates/{id}/validate |
| dg | field | read | 查看业务字段 | GET /business-fields |
| dg | task | read | 查看任务 | GET /tasks |
| dg | task | create | 创建任务 | POST /tasks |
| dg | result | read | 查看识别结果 | GET /results |
| dg | result | verify | 校验识别结果 | POST /results/{id}/verify |
| dg | prompt | read | 查看提示词模板 | GET /prompt-templates |

### 2.5 系统审计员（新增）

| 子系统 | 资源 | 操作 | 说明 |
|--------|------|------|------|
| dg | archive | read | 查看档案（只读） |
| dg | task | read | 查看任务（只读） |
| dg | result | read | 查看结果（只读） |
| sys | audit | read | 查看审计日志 |
| sys | log | read | 查看操作日志 |

---

## 3. 数据治理模块详细权限

### 3.1 档案管理权限

| 权限编码 | 权限名称 | 说明 |
|----------|----------|------|
| dg:archive:read | 查看档案 | 查看档案列表和详情 |
| dg:archive:create | 创建档案 | 从数据源导入档案 |
| dg:archive:update | 更新档案 | 修改档案信息 |
| dg:archive:delete | 删除档案 | 删除档案记录 |
| dg:archive:upload | 上传档案 | 上传本地档案文件 |
| dg:archive:download | 下载档案 | 下载档案文件 |
| dg:archive:manage | 管理档案 | 包含所有档案操作 |

### 3.2 OCR 模板权限

| 权限编码 | 权限名称 | 说明 |
|----------|----------|------|
| dg:template:read | 查看模板 | 查看模板列表和详情 |
| dg:template:create | 创建模板 | 创建新模板 |
| dg:template:update | 更新模板 | 修改模板配置 |
| dg:template:delete | 删除模板 | 删除模板 |
| dg:template:publish | 发布模板 | 将草稿转为正式 |
| dg:template:copy | 复制模板 | 复制已有模板 |
| dg:template:validate | 验证模板 | 执行模板验证 |
| dg:template:manage | 管理模板 | 包含所有模板操作 |

### 3.3 字段映射权限

| 权限编码 | 权限名称 | 说明 |
|----------|----------|------|
| dg:field:read | 查看字段 | 查看业务字段 |
| dg:field:create | 创建字段 | 创建业务字段 |
| dg:field:update | 更新字段 | 修改业务字段 |
| dg:field:delete | 删除字段 | 删除业务字段 |
| dg:field:manage | 管理字段 | 包含所有字段操作 |

### 3.4 OCR 任务权限

| 权限编码 | 权限名称 | 说明 |
|----------|----------|------|
| dg:task:read | 查看任务 | 查看任务列表和详情 |
| dg:task:create | 创建任务 | 创建 OCR 任务 |
| dg:task:execute | 执行任务 | 启动任务执行 |
| dg:task:cancel | 取消任务 | 取消进行中任务 |
| dg:task:pause | 暂停任务 | 暂停任务执行 |
| dg:task:resume | 恢复任务 | 恢复暂停任务 |
| dg:task:delete | 删除任务 | 删除任务记录 |
| dg:task:manage | 管理任务 | 包含所有任务操作 |

### 3.5 识别结果权限

| 权限编码 | 权限名称 | 说明 |
|----------|----------|------|
| dg:result:read | 查看结果 | 查看识别结果 |
| dg:result:verify | 校验结果 | 人工校验结果 |
| dg:result:export | 导出结果 | 导出识别结果 |
| dg:result:manage | 管理结果 | 包含所有结果操作 |

---

## 4. API 接口权限映射

### 4.1 main-api 接口权限

| 接口 | 请求方式 | 所需权限 |
|------|----------|----------|
| /api/v1/dg/business-fields | GET | dg:field:read |
| /api/v1/dg/business-fields | POST | dg:field:create |
| /api/v1/dg/business-fields/{id} | PUT | dg:field:update |
| /api/v1/dg/business-fields/{id} | DELETE | dg:field:delete |
| /api/v1/dg/archive-types | GET | dg:archive:read |
| /api/v1/dg/ocr-models | GET | dg:model:read |
| /api/v1/dg/prompt-templates | GET | dg:prompt:read |

### 4.2 archive-api 接口权限

| 接口 | 请求方式 | 所需权限 |
|------|----------|----------|
| /api/v1/dg/archive/batches | GET | dg:archive:read |
| /api/v1/dg/archive/archives | GET | dg:archive:read |
| /api/v1/dg/archive/archives/{id} | GET | dg:archive:read |
| /api/v1/dg/archive/archives/{id}/files | GET | dg:archive:read |
| /api/v1/dg/archive/archives/upload | POST | dg:archive:upload |
| /api/v1/dg/archive/files/{id}/download | GET | dg:archive:download |

### 4.3 ocr-api 接口权限

| 接口 | 请求方式 | 所需权限 |
|------|----------|----------|
| /api/v1/dg/ocr/templates | GET | dg:template:read |
| /api/v1/dg/ocr/templates | POST | dg:template:create |
| /api/v1/dg/ocr/templates/{id} | PUT | dg:template:update |
| /api/v1/dg/ocr/templates/{id} | DELETE | dg:template:delete |
| /api/v1/dg/ocr/templates/{id}/publish | POST | dg:template:publish |
| /api/v1/dg/ocr/templates/{id}/validate | POST | dg:template:validate |
| /api/v1/dg/ocr/templates/{id}/fields | GET | dg:template:read |
| /api/v1/dg/ocr/templates/{id}/fields | POST | dg:template:update |
| /api/v1/dg/ocr/tasks | GET | dg:task:read |
| /api/v1/dg/ocr/tasks | POST | dg:task:create |
| /api/v1/dg/ocr/tasks/{id} | GET | dg:task:read |
| /api/v1/dg/ocr/tasks/{id}/cancel | POST | dg:task:cancel |
| /api/v1/dg/ocr/tasks/{id}/pause | POST | dg:task:pause |
| /api/v1/dg/ocr/tasks/{id}/resume | POST | dg:task:resume |
| /api/v1/dg/ocr/validations/{id} | GET | dg:template:validate |
| /api/v1/dg/ocr/validations/{id}/feedback | POST | dg:template:validate |

---

## 5. 权限校验规则

### 5.1 数据隔离规则

1. **超级管理员**: 可访问所有区县数据
2. **市级管理员**: 可查看所有区县数据，但只能修改市级配置
3. **区县管理员**: 只能访问本区县数据
4. **区县数据治理人员**: 只能访问本区县数据

### 5.2 公共资源规则

- `is_public = true` 的业务字段、档案类型、提示词模板：所有用户可读
- `is_public = false` 的资源：仅创建者所在区县可访问

### 5.3 模板状态规则

- **草稿模板**: 仅创建者可编辑，区县管理员可查看
- **正式模板**: 同区县所有用户可查看和使用

---

## 6. 子系统编码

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
| sys | 系统管理 | 用户、角色、审计 |

---

## 7. 操作编码

| 操作编码 | 说明 |
|----------|------|
| read | 查看 |
| create | 创建 |
| update | 更新 |
| delete | 删除 |
| manage | 管理（含 read/create/update/delete） |
| execute | 执行 |
| cancel | 取消 |
| pause | 暂停 |
| resume | 恢复 |
| verify | 校验 |
| export | 导出 |
| import | 导入 |
| publish | 发布 |
| copy | 复制 |

---

## 8. 权限配置示例

### 8.1 数据库表结构

```sql
-- 权限表
CREATE TABLE bdc_permission (
    id BIGINT PRIMARY KEY,
    perm_code VARCHAR(100) UNIQUE NOT NULL,  -- 如: dg:template:create
    perm_name VARCHAR(100) NOT NULL,          -- 如: 创建模板
    resource_type VARCHAR(50) NOT NULL,       -- 如: template
    action VARCHAR(50) NOT NULL,              -- 如: create
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 角色权限关联表
CREATE TABLE bdc_role_permission (
    id BIGINT PRIMARY KEY,
    role_id BIGINT NOT NULL REFERENCES bdc_role(id),
    permission_id BIGINT NOT NULL REFERENCES bdc_permission(id),
    UNIQUE(role_id, permission_id)
);
```

### 8.2 初始化权限数据

```sql
-- 插入数据治理模块权限
INSERT INTO bdc_permission (perm_code, perm_name, resource_type, action) VALUES
('dg:archive:read', '查看档案', 'archive', 'read'),
('dg:archive:create', '创建档案', 'archive', 'create'),
('dg:archive:update', '更新档案', 'archive', 'update'),
('dg:archive:delete', '删除档案', 'archive', 'delete'),
('dg:archive:upload', '上传档案', 'archive', 'upload'),
('dg:archive:manage', '管理档案', 'archive', 'manage'),
('dg:template:read', '查看模板', 'template', 'read'),
('dg:template:create', '创建模板', 'template', 'create'),
('dg:template:update', '更新模板', 'template', 'update'),
('dg:template:delete', '删除模板', 'template', 'delete'),
('dg:template:publish', '发布模板', 'template', 'publish'),
('dg:template:validate', '验证模板', 'template', 'validate'),
('dg:template:manage', '管理模板', 'template', 'manage'),
('dg:task:read', '查看任务', 'task', 'read'),
('dg:task:create', '创建任务', 'task', 'create'),
('dg:task:execute', '执行任务', 'task', 'execute'),
('dg:task:cancel', '取消任务', 'task', 'cancel'),
('dg:task:manage', '管理任务', 'task', 'manage'),
('dg:result:read', '查看结果', 'result', 'read'),
('dg:result:verify', '校验结果', 'result', 'verify'),
('dg:field:read', '查看字段', 'field', 'read'),
('dg:field:create', '创建字段', 'field', 'create'),
('dg:field:update', '更新字段', 'field', 'update'),
('dg:field:delete', '删除字段', 'field', 'delete'),
('dg:field:manage', '管理字段', 'field', 'manage');
```

---

## 9. 相关文档

| 文档 | 路径 |
|------|------|
| 数据治理 API 文档 | `docs/05-api/data-governance-api.md` |
| 需求规格说明书 | `docs/01-requirements/srs.md` |
| API 概述 | `docs/05-api/overview.md` |
| OCR 流程设计 | `docs/06-detail-design/ocr-workflow.md` |

---

**文档版本**: 2.0
**创建时间**: 2026-03-16
**更新时间**: 2026-03-23
