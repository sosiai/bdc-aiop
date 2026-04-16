/**
 * 字段配置组件
 * 配置业务字段与 OCR 返回字段的映射关系
 *
 * @module systems/data_governance/template/components/FieldConfiguration
 */

import {
  ArrowDown,
  ArrowUp,
  ChevronDown,
  Eye,
  GripVertical,
  Layers2,
  Plus,
  Sparkles,
  Trash2,
  RotateCw,
} from "lucide-react"
import { useMemo, useState } from "react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import { ScrollArea } from "@/components/ui/scroll-area"
import type { BusinessField, OcrReturnField } from "../types"
import { SchemaPreviewSheet } from "./SchemaPreviewSheet"

export interface FieldConfigurationProps {
  /** 业务字段列表 */
  businessFields: BusinessField[]
  /** 已选字段ID列表 */
  selectedFieldIds: string[]
  /** 字段映射配置 */
  fieldMappings: Record<string, OcrReturnField[]>
  /** 展开的字段ID集合 */
  expandedFieldIds: Set<string>
  /** 选择/取消选择字段回调 */
  onToggleField: (fieldId: string) => void
  /** 添加 OCR 字段回调 */
  onAddMapping: (fieldId: string) => void
  /** 删除 OCR 字段回调 */
  onRemoveMapping: (fieldId: string, mappingId: string) => void
  /** 移动 OCR 字段回调 */
  onMoveMapping: (
    fieldId: string,
    mappingId: string,
    direction: "up" | "down",
  ) => void
  /** 拖拽重排 OCR 字段回调 */
  onReorderMapping: (
    fieldId: string,
    fromMappingId: string,
    toMappingId: string,
  ) => void
  /** 更新 OCR 字段回调 */
  onUpdateMapping: (
    fieldId: string,
    mappingId: string,
    patch: Partial<OcrReturnField>,
  ) => void
  /** 重新生成 JSON Key 回调 */
  onRegenerateJsonKey?: (
    fieldId: string,
    mappingId: string,
  ) => void
  /** 展开/折叠字段回调 */
  onToggleExpand: (fieldId: string) => void
}

/**
 * 字段配置组件
 */
export function FieldConfiguration({
  businessFields,
  selectedFieldIds,
  fieldMappings,
  expandedFieldIds,
  onToggleField,
  onAddMapping,
  onRemoveMapping,
  onMoveMapping,
  onReorderMapping,
  onUpdateMapping,
  onRegenerateJsonKey,
  onToggleExpand,
}: FieldConfigurationProps) {
  const [searchKeyword, setSearchKeyword] = useState("")
  const [schemaPreviewOpen, setSchemaPreviewOpen] = useState(false)
  const [draggingMapping, setDraggingMapping] = useState<{
    fieldId: string
    mappingId: string
  } | null>(null)

  /** 过滤后的字段列表 */
  const filteredFields = useMemo(() => {
    if (!searchKeyword) return businessFields
    return businessFields.filter((f) =>
      f.name.toLowerCase().includes(searchKeyword.toLowerCase()),
    )
  }, [businessFields, searchKeyword])

  const selectedFields = useMemo(
    () => businessFields.filter((field) => selectedFieldIds.includes(field.id)),
    [businessFields, selectedFieldIds],
  )

  const recommendedFields = useMemo(
    () =>
      businessFields
        .filter((field) => !selectedFieldIds.includes(field.id))
        .slice(0, 6),
    [businessFields, selectedFieldIds],
  )

  const schemaPreview = useMemo(
    () =>
      selectedFields.reduce<Record<string, unknown>>((acc, field) => {
        const mappings = fieldMappings[field.id] ?? []
        acc[field.id] = {
          label: field.name,
          type: field.type,
          description: field.description,
          enum: field.enumValues,
          extractionChain: mappings.map((mapping) => ({
            label: mapping.label,
            jsonKey: mapping.jsonKey,
            description: mapping.description,
          })),
        }
        return acc
      }, {}),
    [fieldMappings, selectedFields],
  )

  /** 生成赋值逻辑说明 */
  const getAssignmentLogic = (fieldId: string): string => {
    const mappings = fieldMappings[fieldId] || []
    if (mappings.length === 0) return ""
    return mappings.map((m) => m.label).join(" > ")
  }

  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 shadow-sm">
      {/* 标题 */}
      <div className="flex items-center gap-2 mb-4 border-b border-slate-50 dark:border-slate-700 pb-2">
        <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
          2
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          字段设置
        </h3>
      </div>

      <div className="space-y-4">
        <div className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50/80 p-3 dark:border-slate-700 dark:bg-slate-900/30 md:grid-cols-[1.2fr_0.8fr]">
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-700 dark:text-slate-200">
              <Layers2 className="h-3.5 w-3.5 text-primary" />
              已选字段 {selectedFieldIds.length} 个
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              先选业务字段，再为每个字段配置提取关键字链。优先级越靠前，命中后越先参与赋值。
            </p>
            {selectedFields.length > 0 ? (
              <div className="flex flex-wrap gap-1.5">
                {selectedFields.map((field) => (
                  <Badge
                    key={field.id}
                    variant="secondary"
                    className="text-[11px]"
                  >
                    {field.name}
                  </Badge>
                ))}
              </div>
            ) : null}
          </div>
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-700 dark:text-slate-200">
              <Sparkles className="h-3.5 w-3.5 text-amber-500" />
              推荐字段
            </div>
            <div className="flex flex-wrap gap-1.5">
              {recommendedFields.length > 0 ? (
                recommendedFields.map((field) => (
                  <Button
                    key={field.id}
                    type="button"
                    size="sm"
                    variant="outline"
                    className="h-7 rounded-full px-3 text-[11px]"
                    onClick={() => onToggleField(field.id)}
                  >
                    {field.name}
                  </Button>
                ))
              ) : (
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  已选择全部业务字段。
                </p>
              )}
            </div>
          </div>
        </div>

        {/* 字段选择器 */}
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-2">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              Step1: 选择业务字段
            </Label>
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="h-7 text-xs"
              onClick={() => setSchemaPreviewOpen(true)}
            >
              <Eye className="mr-1 h-3.5 w-3.5" />
              查看 Schema
            </Button>
          </div>
          <div className="flex gap-2">
            <Popover>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className="w-full justify-between text-xs"
                  size="sm"
                >
                  <span>
                    {selectedFieldIds.length > 0
                      ? `已选择 ${selectedFieldIds.length} 个字段`
                      : "点击选择字段..."}
                  </span>
                  <ChevronDown className="h-3 w-3 opacity-50" />
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-[320px] p-2" align="start">
                <div className="mb-2">
                  <Input
                    placeholder="搜索字段..."
                    value={searchKeyword}
                    onChange={(e) => setSearchKeyword(e.target.value)}
                    className="text-xs"
                  />
                </div>
                <ScrollArea className="h-[240px]">
                  <div className="space-y-1">
                    {filteredFields.map((field) => (
                      <button
                        type="button"
                        key={field.id}
                        className="flex w-full items-center gap-2 rounded-md p-2 text-left hover:bg-slate-50 dark:hover:bg-slate-700"
                        onClick={() => onToggleField(field.id)}
                      >
                        <Checkbox
                          checked={selectedFieldIds.includes(field.id)}
                          onCheckedChange={() => onToggleField(field.id)}
                        />
                        <div className="min-w-0 flex-1">
                          <div className="truncate text-xs font-medium">
                            {field.name}
                          </div>
                          <div className="truncate text-[11px] text-slate-500 dark:text-slate-400">
                            {field.description || "未填写字段说明"}
                          </div>
                        </div>
                        <Badge variant="outline" className="text-[10px]">
                          {field.type}
                        </Badge>
                        {field.isEnum ? (
                          <Badge variant="outline" className="text-[10px]">
                            枚举
                          </Badge>
                        ) : null}
                      </button>
                    ))}
                  </div>
                </ScrollArea>
              </PopoverContent>
            </Popover>
          </div>

          {/* 已选字段标签 */}
          {selectedFieldIds.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {selectedFieldIds.map((fieldId) => {
                const field = businessFields.find((f) => f.id === fieldId)
                if (!field) return null
                return (
                  <Badge
                    key={fieldId}
                    variant="secondary"
                    className="cursor-pointer text-xs"
                    onClick={() => onToggleField(fieldId)}
                  >
                    {field.name}
                    <span className="ml-1">×</span>
                  </Badge>
                )
              })}
            </div>
          )}
        </div>

        {/* 字段映射配置 */}
        {selectedFieldIds.length > 0 && (
          <div className="space-y-3">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              Step2: 配置提取关键字
            </Label>
            {selectedFieldIds.map((fieldId) => {
              const field = businessFields.find((f) => f.id === fieldId)
              if (!field) return null

              const mappings = fieldMappings[fieldId] || []
              const isExpanded = expandedFieldIds.has(fieldId)
              const assignmentLogic = getAssignmentLogic(fieldId)

              return (
                <Card
                  key={fieldId}
                  className="gap-0 border-slate-200 bg-slate-50 py-1 dark:border-slate-700 dark:bg-slate-700"
                >
                  <CardHeader className="p-1 px-1 pb-0">
                    <div className="flex items-start justify-between gap-3 rounded-lg border border-transparent px-2 py-2 hover:border-slate-200 hover:bg-white/70 dark:hover:border-slate-600 dark:hover:bg-slate-800/50">
                      <button
                        type="button"
                        className="min-w-0 flex-1 text-left"
                        onClick={() => onToggleExpand(fieldId)}
                      >
                        <div className="min-w-0 space-y-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <CardTitle className="text-xs font-bold">
                              {field.name}
                            </CardTitle>
                            <Badge variant="outline" className="text-[10px]">
                              {field.type}
                            </Badge>
                            {field.isEnum ? (
                              <Badge variant="outline" className="text-[10px]">
                                枚举
                              </Badge>
                            ) : null}
                            <Badge variant="secondary" className="text-[10px]">
                              {mappings.length} 条映射
                            </Badge>
                          </div>
                          <div className="text-[11px] text-slate-500 dark:text-slate-400">
                            {field.description || "未填写字段说明"}
                          </div>
                          <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400">
                            <span>
                              优先级链:
                              {assignmentLogic
                                ? ` ${assignmentLogic}`
                                : " 尚未配置提取关键字"}
                            </span>
                          </div>
                        </div>
                      </button>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-7 w-7 shrink-0"
                        onClick={() => onAddMapping(fieldId)}
                      >
                        <Plus className="h-3.5 w-3.5" />
                      </Button>
                    </div>
                  </CardHeader>
                  {isExpanded && (
                    <CardContent className="space-y-2 p-2 pt-0">
                      {/* 字段映射列表 */}
                      {mappings.map((mapping, index) => (
                        <div
                          key={mapping.id}
                          className="flex items-start gap-2 rounded-lg border border-slate-200 bg-white p-2 dark:border-slate-600 dark:bg-slate-800"
                        >
                          <button
                            type="button"
                            className="mt-5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-dashed border-slate-300 text-slate-400"
                            title="拖拽调整优先级"
                            draggable
                            onDragStart={() =>
                              setDraggingMapping({
                                fieldId,
                                mappingId: mapping.id,
                              })
                            }
                            onDragOver={(event) => event.preventDefault()}
                            onDrop={() => {
                              if (
                                draggingMapping &&
                                draggingMapping.fieldId === fieldId
                              ) {
                                onReorderMapping(
                                  fieldId,
                                  draggingMapping.mappingId,
                                  mapping.id,
                                )
                              }
                              setDraggingMapping(null)
                            }}
                            onDragEnd={() => setDraggingMapping(null)}
                          >
                            <GripVertical className="h-3.5 w-3.5" />
                          </button>
                          <div className="flex-1 grid grid-cols-2 gap-1">
                            <div>
                              <Label className="text-[10px] text-slate-500">
                                提取关键字
                              </Label>
                              <Input
                                value={mapping.label}
                                onChange={(e) =>
                                  onUpdateMapping(fieldId, mapping.id, {
                                    label: e.target.value,
                                  })
                                }
                                className="text-xs h-6"
                              />
                            </div>
                            <div>
                              <Label className="text-[10px] text-slate-500">
                                JSON Key
                              </Label>
                              <div className="flex items-center gap-1">
                                <Input
                                  value={mapping.jsonKey}
                                  onChange={(e) =>
                                    onUpdateMapping(fieldId, mapping.id, {
                                      jsonKey: e.target.value,
                                    })
                                  }
                                  className="text-xs h-6 flex-1"
                                />
                                {onRegenerateJsonKey && (
                                  <Button
                                    type="button"
                                    variant="ghost"
                                    size="sm"
                                    className="h-6 w-6 p-0"
                                    onClick={() =>
                                      onRegenerateJsonKey(fieldId, mapping.id)
                                    }
                                    title="重新生成 JSON Key"
                                  >
                                    <RotateCw className="h-3 w-3" />
                                  </Button>
                                )}
                              </div>
                            </div>
                          </div>
                          <div className="flex flex-col gap-0.5 self-end pt-4">
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-4 w-4"
                              disabled={index === 0}
                              onClick={() =>
                                onMoveMapping(fieldId, mapping.id, "up")
                              }
                            >
                              <ArrowUp className="h-2.5 w-2.5" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-4 w-4"
                              disabled={index === mappings.length - 1}
                              onClick={() =>
                                onMoveMapping(fieldId, mapping.id, "down")
                              }
                            >
                              <ArrowDown className="h-2.5 w-2.5" />
                            </Button>
                          </div>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 self-end pt-0 text-red-500"
                            onClick={() => onRemoveMapping(fieldId, mapping.id)}
                          >
                            <Trash2 className="h-3 w-3" />
                          </Button>
                        </div>
                      ))}

                      {/* 赋值逻辑说明 */}
                      {mappings.length > 1 && (
                        <div className="rounded-lg bg-slate-100 p-2 text-[11px] text-slate-500 dark:bg-slate-700">
                          <span className="font-medium">赋值逻辑：</span>
                          {assignmentLogic}
                        </div>
                      )}

                      {/* 枚举值显示 */}
                      {field.isEnum && field.enumValues && (
                        <div className="p-1 text-[10px] text-slate-500">
                          <span className="font-medium">可选值：</span>
                          {field.enumValues.join("、")}
                        </div>
                      )}
                    </CardContent>
                  )}
                </Card>
              )
            })}
          </div>
        )}
      </div>

      <SchemaPreviewSheet
        open={schemaPreviewOpen}
        onOpenChange={setSchemaPreviewOpen}
        schema={schemaPreview}
      />
    </div>
  )
}
