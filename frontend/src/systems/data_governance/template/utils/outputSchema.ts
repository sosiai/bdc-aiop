import type { BusinessField, FieldMappingConfig } from "../types"

export function buildTemplateOutputSchema(
  businessFields: BusinessField[],
  selectedFieldIds: string[],
  fieldMappings: FieldMappingConfig,
): Record<string, unknown> {
  const selectedFields = businessFields.filter((field) =>
    selectedFieldIds.includes(field.id),
  )

  return selectedFields.reduce<Record<string, unknown>>((schema, field) => {
    const mappings = fieldMappings[field.id] ?? []
    schema[field.id] = {
      type: field.type,
      description: field.description,
      enum: field.enumValues,
      mappings: mappings.map((mapping) => ({
        label: mapping.label,
        json_key: mapping.jsonKey,
        description: mapping.description,
        extraction_result: {
          field_name: field.name,
          keyword_name: mapping.label,
          recognized_value: "",
          bbox: null,
          page: null,
        },
      })),
    }
    return schema
  }, {})
}
