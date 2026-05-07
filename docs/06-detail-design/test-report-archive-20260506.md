# 档案治理功能测试报告

## 测试时间
2026-05-06

## 测试环境
| 服务 | 地址 | 状态 |
|------|------|------|
| main-api | http://localhost:8000 | 正常 |
| ocr-api | http://localhost:8001 | 正常 |
| archive-api | http://localhost:8002 | 正常 |
| frontend | http://localhost:5173 | 正常 |
| PostgreSQL | localhost:5432 | 正常 |
| Redis | localhost:6379 | 正常 |

## 数据库状态

### 档案批次 (bdc_archive_batch)
| 字段 | 值 |
|------|-----|
| 总记录数 | 3 |
| 分类分布 | registered: 3 |

### 档案类型 (bdc_archive_type)
| type_code | type_name | exclude_keywords |
|-----------|-----------|------------------|
| MAINTENANCE_CONTRACT | 维修合同 | - |
| SALES_CONTRACT | 买卖合同 | {"变更": 1, "补充": 0, "解除": 2} |
| MORTGAGE_CONTRACT | 抵押合同 | {"变更": 1, "补充": 0} |
| PROPERTY_CERTIFICATE | 房产证 | {"临时": 0} |
| ID_CARD | 身份证 | - |
| SUPPLEMENT_AGREEMENT | 补充协议 | - |

### 数据源 (bdc_data_source)
| id | name | db_type | is_active |
|----|------|---------|-----------|
| 1 | 海淀Oracle主库 | oracle | true |
| 2 | 朝阳Oracle备库 | oracle | true |
| 3 | 北京Oracle1100 | oracle | true |
| 4 | FTP档案服务器 | mysql | true |

### SQL模板 (bdc_data_source_sql)
| id | data_source_id | source_type | archive_type |
|----|----------------|-------------|--------------|
| 1 | 1 | 1100 | SALES_CONTRACT |
| 2 | 1 | 1100 | MAINTENANCE_CONTRACT |
| 3 | 2 | 2020 | ID_CARD |
| 4 | 3 | 1100 | MORTGAGE_CONTRACT |

### 业务数据源 (bdc_business_source)
| 字段 | 值 |
|------|-----|
| 总记录数 | 9 |

### 档案 (bdc_archive)
| 字段 | 值 |
|------|-----|
| 总记录数 | 13 |

### 档案文件 (bdc_archive_file)
| 字段 | 值 |
|------|-----|
| 总记录数 | 12 |

## API 测试结果

### 1. 认证 API
- **登录** `/api/v1/auth/login` ✅ 正常
  - 返回 access_token 和 refresh_token

### 2. 档案批次 API (archive-api)
- **列表查询** `GET /api/v1/dg/archive/batches` ✅ 正常
  - 返回分页数据，包含3条批次记录
- **档案列表** `GET /api/v1/dg/archive` ✅ 正常
  - 返回13条档案记录

### 3. 档案类型 API (main-api)
- **列表查询** `GET /api/v1/dg/archive-types` ✅ 正常
  - 返回6种档案类型
  - exclude_keywords 字段已正确返回

### 4. 业务字段 API (main-api)
- **列表查询** `GET /api/v1/dg/business-fields` ✅ 正常

### 5. 数据源 API (main-api)
- **列表查询** `GET /api/v1/dg/data-sources` ✅ 正常
  - 返回4条数据源配置
- **SQL模板** `GET /api/v1/dg/data-source-sqls` ✅ 正常
  - 返回4条SQL模板配置

## 前端界面测试

### 登录界面
- 访问地址: http://localhost:5173
- 页面标题: 不动产AIOP平台 ✅

### 档案批次界面
- 菜单路径: /data-governance/archive-batch
- 对应组件: BatchListPage ✅

### 档案管理界面
- 菜单路径: /data-governance/archive
- 对应组件: ArchiveListPage ✅

### 档案类型管理界面
- 菜单路径: /data-governance/archive-type
- 功能: exclude_keywords 已支持 ✅

## 总结

1. **数据库**: 所有表结构完整，测试数据已就绪
   - 数据源: 4条记录
   - SQL模板: 4条记录
   - 业务数据源: 9条记录
   - 档案批次: 3条记录
   - 档案类型: 6种(含 exclude_keywords)
   - 档案: 13条记录
   - 档案文件: 12条记录

2. **API**: 各接口功能正常，认证、查询均正常
   - exclude_keywords 字段已支持

3. **前端**: 页面可访问，路由配置正确

## 待完善项

1. 档案批次的前端界面尚未完全对接 archive-api
2. 档案类型的前端 exclude_keywords 编辑功能需进一步测试
3. OCR 任务与档案批次的联动流程需验证
