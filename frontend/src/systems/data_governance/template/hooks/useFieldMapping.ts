/**
 * 字段映射 Hook
 * 管理字段选择、映射配置和优先级调整
 *
 * @module systems/data_governance/template/hooks/useFieldMapping
 */

import { useCallback } from "react"
import { useTemplateStore } from "../stores/templateStore"
import type { OcrReturnField } from "../types"
import { toPinyin } from "../utils/pinyin"

/**
 * 字段映射 Hook
 *
 * @example
 * ```tsx
 * function FieldSection() {
 *   const {
 *     selectedFieldIds,
 *     fieldMappings,
 *     expandedFieldIds,
 *     toggleField,
 *     addMapping,
 *     removeMapping,
 *     updateMapping,
 *     moveMapping,
 *     toggleExpand,
 *   } = useFieldMapping()
 *
 *   return <FieldConfiguration {...} />
 * }
 * ```
 */
export function useFieldMapping() {
  const store = useTemplateStore()

  const {
    selectedFieldIds,
    fieldMappings,
    expandedFieldIds,
    businessFields,
    toggleFieldSelection,
    setFieldMappings,
    addMapping,
    removeMapping,
    moveMapping,
    reorderMapping,
    updateMapping,
    toggleExpand,
    setExpandedFieldIds,
  } = store

  /** 获取已选字段 */
  const selectedFields = businessFields.filter((f) =>
    selectedFieldIds.includes(f.id),
  )

  /** 切换字段选择 - 选择时自动添加映射并展开 */
  const toggleField = useCallback(
    (fieldId: string) => {
      const isCurrentlySelected = selectedFieldIds.includes(fieldId)
      toggleFieldSelection(fieldId)

      // 如果是选中操作，自动添加一个默认映射并展开
      if (!isCurrentlySelected) {
        addMapping(fieldId)
        // 展开该字段的卡片
        const businessField = businessFields.find((f) => f.id === fieldId)
        if (businessField && !expandedFieldIds.has(fieldId)) {
          toggleExpand(fieldId)
        }
      }
    },
    [
      toggleFieldSelection,
      addMapping,
      toggleExpand,
      selectedFieldIds,
      businessFields,
      expandedFieldIds,
    ],
  )

  /** 生成赋值逻辑说明 */
  const getAssignmentLogic = useCallback(
    (fieldId: string): string => {
      const mappings = fieldMappings[fieldId] || []
      if (mappings.length === 0) return ""
      return mappings.map((m) => m.label).join(" > ")
    },
    [fieldMappings],
  )

  /** 新增映射项（使用默认值） */
  const handleAddMapping = useCallback(
    (fieldId: string) => {
      addMapping(fieldId)
    },
    [addMapping],
  )

  /** 删除映射项 */
  const handleRemoveMapping = useCallback(
    (fieldId: string, mappingId: string) => {
      removeMapping(fieldId, mappingId)
    },
    [removeMapping],
  )

  /** 移动映射项（上下优先级调整） */
  const handleMoveMapping = useCallback(
    (fieldId: string, mappingId: string, direction: "up" | "down") => {
      moveMapping(fieldId, mappingId, direction)
    },
    [moveMapping],
  )

  /** 拖拽重排映射项 */
  const handleReorderMapping = useCallback(
    (fieldId: string, fromMappingId: string, toMappingId: string) => {
      reorderMapping(fieldId, fromMappingId, toMappingId)
    },
    [reorderMapping],
  )

  /** 更新映射项（label/jsonKey/description 变化时） */
  const handleUpdateMapping = useCallback(
    (fieldId: string, mappingId: string, patch: Partial<OcrReturnField>) => {
      // 不再自动同步 jsonKey，用户可以独立编辑
      updateMapping(fieldId, mappingId, patch)
    },
    [updateMapping],
  )

  /** 重新生成 jsonKey（基于 label 的拼音） */
  const handleRegenerateJsonKey = useCallback(
    (fieldId: string, mappingId: string) => {
      const mappings = fieldMappings[fieldId] || []
      const mapping = mappings.find((m) => m.id === mappingId)
      if (mapping) {
        const newJsonKey = toPinyin(mapping.label)
        updateMapping(fieldId, mappingId, { jsonKey: newJsonKey })
      }
    },
    [fieldMappings, updateMapping],
  )

  /** 切换字段展开状态 */
  const handleToggleExpand = useCallback(
    (fieldId: string) => {
      toggleExpand(fieldId)
    },
    [toggleExpand],
  )

  /** 全选/取消全选 */
  const toggleAllFields = useCallback(
    (select: boolean) => {
      if (select) {
        setFieldMappings(
          businessFields.reduce<Record<string, OcrReturnField[]>>(
            (acc, field) => {
              acc[field.id] = [
                {
                  id: `${field.id}-1`,
                  label: field.name,
                  jsonKey: toPinyin(field.name),
                  description: field.description,
                },
              ]
              return acc
            },
            {},
          ),
        )
      } else {
        setFieldMappings({})
      }
    },
    [setFieldMappings, businessFields],
  )

  /** 展开所有字段 */
  const expandAll = useCallback(() => {
    setExpandedFieldIds(new Set(businessFields.map((f) => f.id)))
  }, [setExpandedFieldIds, businessFields])

  /** 折叠所有字段 */
  const collapseAll = useCallback(() => {
    setExpandedFieldIds(new Set())
  }, [setExpandedFieldIds])

  return {
    // State
    selectedFieldIds,
    fieldMappings,
    expandedFieldIds,
    businessFields,
    selectedFields,
    // Actions
    toggleField,
    handleAddMapping,
    handleRemoveMapping,
    handleMoveMapping,
    handleReorderMapping,
    handleUpdateMapping,
    handleRegenerateJsonKey,
    handleToggleExpand,
    toggleAllFields,
    expandAll,
    collapseAll,
    getAssignmentLogic,
  }
}
