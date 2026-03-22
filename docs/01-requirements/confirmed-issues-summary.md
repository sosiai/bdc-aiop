# 需求确认问题汇总

> **文档版本**: v1.0
> **创建日期**: 2026-03-22
> **文档类型**: 需求确认记录
> **目标读者**: 设计开发团队

---

## 一、高优先级（🔴 影响 MVP 核心设计）

### 1. 档案获取接口（#1）

**问题描述**：1100/2020/1910 三类数据源的接口定义已确定，有可复用的现有代码，但可能要把其中的 SQL 做成自定义可配置的。

**确认结论**：
- ✅ 三类数据源的现有接口代码可直接复用
- ✅ SQL 查询语句需要支持自定义配置化
- ✅ 在 `bdc_data_source_sql` 表的 `sql_template` 字段存储可配置 SQL
- ✅ 支持不同区县对同一数据源类型有不同的 SQL 配置

**涉及文档**：
- 数据模型：已更新 `bdc_data_source_sql.sql_template` 字段
- 接口设计：`archive-api` 档案获取接口需支持动态 SQL

---

### 2. 业务字段清单（#2）

**问题描述**：32 个业务字段需要在后续不断调整维护，每个区县的定义规则可能不一样，可能字段更多，需要根据情况动态增加或者调整。

**确认结论**：
- ✅ 业务字段采用动态管理，不固化在代码中
- ✅ 提供业务字段管理界面，支持 CRUD 操作
- ✅ 字段支持区县级别私有配置（`division_id` + `is_public`）
- ✅ 字段属性包括：字段编码、字段名称、字段类型、枚举值、验证规则等
- ✅ 后续可根据实际情况动态增加或调整字段

**涉及文档**：
- 数据模型：`bdc_business_field` 表已支持
- 界面设计：需新增「业务字段管理」界面

---

### 3. 档案类别枚举（#3）

**问题描述**：档案类型需要进行自定义维护和管理，需要有界面支持手动创建档案类型，定义模糊匹配档案的关键字，比如"买卖合同"这个档案类型，需要输入"房屋买卖合同"、"购房契约"及"补充协议"跟档案名称进行模糊匹配。

**确认结论**：
- ✅ 档案类型支持界面手动创建和管理
- ✅ 每个档案类型支持配置模糊匹配关键字
- ✅ 匹配逻辑支持 `any`（匹配任意关键字）和 `all`（匹配全部关键字）
- ✅ 示例：买卖合同配置 `["合同", "契约", "补充协议"]`，匹配逻辑 `any`
  - 档案名称包含"房屋买卖合同" → 匹配为"买卖合同"
  - 档案名称包含"购房契约" → 匹配为"买卖合同"
  - 档案名称包含"补充协议" → 匹配为"买卖合同"

**涉及文档**：
- 数据模型：`bdc_archive_type.match_keywords` + `match_logic` 字段已支持
- 界面设计：需新增「档案类型管理」界面
- 附录：已更新档案类型关键字匹配逻辑代码示例

---

### 4. OCR 返回格式（#4）

**问题描述**：bbox 的具体格式和坐标系统是怎样的，这块后面再补充细化吧，不是当前重点。

**确认结论**：
- ⏸️ 暂不细化 OCR 返回的 bbox 格式和坐标系统
- ⏸️ 当前仅记录 `bdc_ocr_result.field_bbox` JSON 字段预留
- ⏸️ 待后续与 OCR Worker 团队确认具体格式后补充

**涉及文档**：
- 数据模型：`bdc_ocr_result.field_bbox` 字段已预留

---

### 5. 模板与档案类别关系（#5）

**问题描述**：确认模板通过档案选择隐式关联档案类别，保存时不需要再选择。

**确认结论**：
- ✅ 模板与档案类别通过「档案选择」步骤隐式关联
- ✅ 用户在模板验证界面选择档案后，档案类型自动确定
- ✅ 保存模板时无需再次选择档案类型
- ✅ 模板的 `archive_type` 字段在选择档案后自动填充

**涉及文档**：
- 界面设计：模板验证界面 Step 1「档案选择」流程确认

---

## 二、中优先级（🟡 影响实现细节）

### 6. 预处理触发方式（#6）

**问题描述**：预处理触发方式需要确认。

**确认结论**：
- ✅ MVP 采用两种预处理触发方式并存：
  1. **创建任务时自动触发**：用户创建 OCR 任务时，系统自动判断是否需要预处理，未预处理的档案自动触发预处理
  2. **单独触发**：支持用户单独进入预处理流程，手动触发档案预处理
- ✅ 两种方式可独立使用，也可配合使用

**涉及文档**：
- 流程设计：OCR 任务创建流程、预处理流程

---

### 7. 字段优先级层级（#7）

**问题描述**：MVP 要实现"关键字优先级"和"档案类型优先级"两层优先级。

**确认结论**：
- ✅ **关键字优先级**（字段内优先级）：
  - 同一业务字段可配置多个 OCR 返回字段
  - 按 priority 字段排序，数字越小优先级越高
  - 赋值逻辑：按优先级依次尝试，取第一个有值的字段
- ✅ **档案类型优先级**（字段间优先级）：
  - 不同档案类型的可信度和重要程度不同
  - 当同一业务下多份档案对同一字段有识别结果时，优先采用高优先级档案的数据
- ✅ 两层优先级协同工作：
  1. 先按档案类型优先级选择档案来源
  2. 再在选中的档案内按关键字优先级选择字段值

**涉及文档**：
- 数据模型：`bdc_template_field.field_priority`、`bdc_ocr_return_field.priority`
- 业务逻辑：字段映射与优先级赋值逻辑（见附录）

---

### 8. 重复任务检测（#8）

**问题描述**：重复任务检测是否纳入 MVP。

**确认结论**：
- ❌ MVP 暂不纳入重复任务检测功能
- ⏸️ 后续版本根据实际需求决定是否实现

**涉及文档**：
- 需求分析：OCR 任务模块相关章节

---

### 9. 区县切换体验（#9）

**问题描述**：切换区县时要有确认提示，刷新页面。

**确认结论**：
- ✅ 用户切换区县时弹出确认对话框
- ✅ 确认后刷新页面，数据按新区县过滤
- ✅ 切换后清除相关缓存

**涉及文档**：
- 界面设计：顶部工具栏区县切换组件

---

## 三、低优先级（🟢 可后续细化）

### 10. 数据保留策略（#10）

**问题描述**：处理完的 OCR 任务超过 1 个月后最好是转移到历史任务表里，避免数据量太大影响正常任务执行效率。

**确认结论**：
- ⏸️ 低优先级，后续版本实现
- ⏸️ 建议方案：
  - OCR 任务表按时间分区
  - 超过 1 个月的任务归档到历史表
  - 历史表可定期清理或导出存档

**涉及文档**：
- 数据模型：OCR 任务表分区策略（待补充）
- 运维手册：数据归档策略（待补充）

---

### 11. Worker 并发上限（#11）

**问题描述**：需要在创建 OCR 任务时可以根据档案类型自定义，比如买卖合同页数比较多，处理效率很慢，可能并发量设置为每分钟 6 笔业务。

**确认结论**：
- ⏸️ 低优先级，后续版本实现
- ⏸️ 建议方案：
  - 在档案类型配置中增加「处理速率」参数
  - 支持按档案类型配置不同的限速值
  - 示例：买卖合同每分钟 6 笔，登记申请书每分钟 30 笔

**涉及文档**：
- 数据模型：档案类型表增加 `speed_limit` 字段（待补充）
- 配置管理：Worker 并发配置（待补充）

---

## 四、附录

### A. 档案类型关键字匹配逻辑

```python
def match_archive_type(archive_name, archive_types):
    """
    根据档案名称匹配档案类型

    Args:
        archive_name: 档案名称
        archive_types: 档案类型列表（含 match_keywords 和 match_logic）

    Returns:
        匹配的档案类型，未匹配返回 None
    """
    for archive_type in archive_types:
        if not archive_type['is_active']:
            continue

        keywords = archive_type.get('match_keywords', [])
        match_logic = archive_type.get('match_logic', 'any')

        if match_logic == 'any':
            # 匹配任意一个关键字
            for keyword in keywords:
                if keyword in archive_name:
                    return archive_type
        else:
            # 匹配全部关键字
            if all(keyword in archive_name for keyword in keywords):
                return archive_type

    return None

# 示例
archive_types = [
    {
        "type_code": "MAINTENANCE_CONTRACT",
        "type_name": "买卖合同",
        "match_keywords": ["合同", "契约", "补充协议"],
        "match_logic": "any"
    }
]

# 匹配示例
match_archive_type("北京市房屋买卖合同", archive_types)  # → 买卖合同
match_archive_type("购房契约", archive_types)             # → 买卖合同
match_archive_type("补充协议", archive_types)            # → 买卖合同
```

### B. 字段优先级赋值逻辑

```python
def map_ocr_fields_to_business(ocr_result, field_mappings):
    """
    将 OCR 返回字段映射到业务字段（按优先级）

    Args:
        ocr_result: OCR 直接返回的 JSON 结果
        field_mappings: 字段映射配置（含关键字优先级）

    Returns:
        映射后的业务字段值
    """
    result = {}

    for mapping in field_mappings:
        business_field = mapping["business_field"]
        ocr_fields = sorted(mapping["ocr_fields"], key=lambda x: x["priority"])

        # 按优先级依次尝试，取第一个有值的
        mapped_value = None
        mapped_source = None

        for ocr_field in ocr_fields:
            json_key = ocr_field["json_key"]
            if json_key in ocr_result:
                value = ocr_result[json_key]
                if value and str(value).strip():
                    mapped_value = value
                    mapped_source = json_key
                    break

        result[business_field] = {
            "value": mapped_value or "",
            "source": mapped_source,
            "priority": ocr_fields[0]["priority"] if ocr_fields else None
        }

    return result
```

---

**文档状态**：已确认
**下一步行动**：根据本汇总更新相关设计和实现文档
