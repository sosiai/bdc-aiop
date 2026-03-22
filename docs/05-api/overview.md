# API 设计概述

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-22 |

---

## 1. API 设计原则

- RESTful 风格
- API 版本通过 URL 前缀管理（`/api/v1/`）
- 认证方式：JWT Token
- 所有接口需携带认证信息

---

## 2. 统一响应格式

```json
{
  "success": true,
  "data": {},
  "message": "操作成功",
  "code": 0
}
```

**错误响应**：

```json
{
  "success": false,
  "data": null,
  "message": "错误描述",
  "code": 1001
}
```

---

## 3. 路由前缀

| 前缀 | 服务 | 说明 |
|------|------|------|
| `/api/v1/auth` | main-api | 认证接口 |
| `/api/v1/admin` | main-api | 管理接口 |
| `/api/v1/dg/archive` | archive-api | 档案接口 |
| `/api/v1/dg/ocr` | ocr-api | OCR 任务接口 |
| `/dg/template` | ocr-api | 模板接口 |
| `/dg/property` | ocr-api | 主数据接口 |
| `/api/v1/mon` | main-api | 监控接口 |
| `/wo` | main-api | 工单接口 |
| `/kb` | main-api | 知识库接口 |
| `/bi` | main-api | 智能分析接口 |
| `/hm` | main-api | 主机管理接口 |
| `/dp` | main-api | 数据处理接口 |
| `/wf` | main-api | 流程编排接口 |
| `/tk` | main-api | 效率工具接口 |

---

## 4. 核心接口

### 4.1 档案接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/dg/archive` | 档案列表 |
| GET | `/api/v1/dg/archive/{id}` | 档案详情 |
| POST | `/api/v1/dg/archive/upload` | 上传档案 |
| POST | `/api/v1/dg/archive/preprocess` | 预处理档案 |

### 4.2 模板接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/dg/template` | 模板列表 |
| GET | `/dg/template/{id}` | 模板详情 |
| POST | `/dg/template` | 创建模板 |
| PUT | `/dg/template/{id}` | 更新模板 |
| DELETE | `/dg/template/{id}` | 删除模板 |
| POST | `/dg/template/{id}/verify` | 验证模板 |

### 4.3 任务接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/dg/ocr/task` | 任务列表 |
| GET | `/api/v1/dg/ocr/task/{id}` | 任务详情 |
| POST | `/api/v1/dg/ocr/task` | 创建任务 |
| POST | `/api/v1/dg/ocr/task/{id}/execute` | 执行任务 |
| POST | `/api/v1/dg/ocr/task/{id}/pause` | 暂停任务 |
| POST | `/api/v1/dg/ocr/task/{id}/cancel` | 取消任务 |

### 4.4 结果接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/dg/ocr/result` | 结果列表 |
| GET | `/api/v1/dg/ocr/result/{id}` | 结果详情 |
| POST | `/api/v1/dg/ocr/result/{id}/verify` | 校验结果 |

### 4.5 统计接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/mon/dashboard` | 仪表盘数据 |
| GET | `/api/v1/mon/stats` | 统计指标 |

---

## 5. 相关文档

| 文档 | 路径 |
|------|------|
| 权限矩阵 | `docs/05-api/permission-matrix.md` |
| 需求规格说明书 | `docs/01-requirements/srs.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
