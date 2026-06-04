import type { BusinessField, FieldMappingConfig } from "../types"

/** 标准字段属性：name + value + bbox + page */
function buildFieldProperties(
  field: BusinessField,
  description: string,
): Record<string, unknown> {
  const valueProps: Record<string, unknown> = { type: "string" }
  if (field.type === "date") {
    valueProps.pattern = "^\\d{4}-\\d{2}-\\d{2}$"
  }

  return {
    type: ["object", "null"],
    description,
    properties: {
      name: {
        type: "string",
        description: "字段在图像中的内容",
      },
      value: valueProps,
      bbox: {
        type: "array",
        items: { type: "number" },
        minItems: 4,
        maxItems: 4,
      },
      page: {
        type: "number",
        minimum: 1,
      },
    },
    required: ["name", "value", "bbox", "page"],
    additionalProperties: false,
  }
}

export function buildTemplateOutputSchema(
  businessFields: BusinessField[],
  selectedFieldIds: string[],
  fieldMappings: FieldMappingConfig,
): Record<string, unknown> {
  const selectedFields = businessFields.filter((field) =>
    selectedFieldIds.includes(field.id),
  )

  // 按 category 分组
  const groups = new Map<string, BusinessField[]>()
  for (const field of selectedFields) {
    const category = field.category || "基本信息"
    if (!groups.has(category)) {
      groups.set(category, [])
    }
    groups.get(category)!.push(field)
  }

  // 构建分组 properties
  const groupProperties: Record<string, unknown> = {}
  const requiredGroups: string[] = []

  for (const [groupName, fields] of groups) {
    const fieldProperties: Record<string, unknown> = {}
    const requiredFields: string[] = []

    for (const field of fields) {
      const mappings = fieldMappings[field.id] ?? []
      // 优先使用映射描述，回退到字段描述
      const description =
        mappings[0]?.description || field.description || field.name
      fieldProperties[field.name] = buildFieldProperties(field, description)
      requiredFields.push(field.name)
    }

    groupProperties[groupName] = {
      type: ["array", "null"],
      description: `提取表格中${groupName}相关的一条或多条记录中的字段信息`,
      items: {
        type: "object",
        additionalProperties: false,
        properties: fieldProperties,
        required: requiredFields,
      },
    }
    requiredGroups.push(groupName)
  }

  return {
    type: "object",
    properties: groupProperties,
    required: requiredGroups,
    additionalProperties: false,
  }
}
