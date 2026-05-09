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
  Plus,
  Trash2,
} from "lucide-react"
import { useEffect, useMemo, useRef, useState } from "react"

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
import { cn } from "@/lib/utils"
import type { BusinessField, OcrReturnField } from "../types"
import { SchemaPreviewSheet } from "./SchemaPreviewSheet"

const CATEGORY_ORDER = ["房屋", "土地", "权利人", "权证及业务"] as const

function normalizeCategory(raw?: string): (typeof CATEGORY_ORDER)[number] {
  const value = (raw || "").trim().toLowerCase()
  if (["房屋", "house"].includes(value)) return "房屋"
  if (["土地", "宗地", "parcel", "land"].includes(value)) return "土地"
  if (["权利人", "obligee"].includes(value)) return "权利人"
  return "权证及业务"
}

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
  onToggleExpand,
}: FieldConfigurationProps) {
  const [searchKeyword, setSearchKeyword] = useState("")
  const [schemaPreviewOpen, setSchemaPreviewOpen] = useState(false)
  const [contentWidth, setContentWidth] = useState<string | undefined>(
    undefined,
  )
  const triggerRef = useRef<HTMLButtonElement | null>(null)
  const [popoverOpen, setPopoverOpen] = useState(false)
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

  useEffect(() => {
    if (popoverOpen && triggerRef.current) {
      setContentWidth(`${triggerRef.current.offsetWidth}px`)
    }
  }, [popoverOpen])

  const selectedFieldMap = useMemo(
    () =>
      new Map(
        businessFields
          .filter((field) => selectedFieldIds.includes(field.id))
          .map((field) => [field.id, field]),
      ),
    [businessFields, selectedFieldIds],
  )

  const groupedSelectedFieldIds = useMemo(() => {
    const groups: Record<(typeof CATEGORY_ORDER)[number], string[]> = {
      房屋: [],
      土地: [],
      权利人: [],
      权证及业务: [],
    }
    for (const fieldId of selectedFieldIds) {
      const field = selectedFieldMap.get(fieldId)
      if (!field) continue
      groups[normalizeCategory(field.category)].push(fieldId)
    }
    return groups
  }, [selectedFieldIds, selectedFieldMap])

  const schemaPreview = useMemo(() => {
    const schema: Record<string, unknown> = {
      房屋: [],
      土地: {},
      权利人: [],
      权证及业务: {},
    }

    for (const fieldId of selectedFieldIds) {
      const field = selectedFieldMap.get(fieldId)
      if (!field) continue
      const mappings = fieldMappings[field.id] ?? []
      const node = {
        字段名: field.name,
        类型: field.type,
        枚举: field.enumValues,
        提取链: mappings.map((mapping) => ({
          提取关键字: mapping.label,
          路径键: mapping.jsonKey,
          描述: mapping.description,
          识别结果: {
            字段名称: field.name,
            提示关键字名称: mapping.label,
            识别值: "",
            bbox: null,
            page: null,
          },
        })),
      }
      const category = normalizeCategory(field.category)

      if (category === "房屋" || category === "权利人") {
        const arr = schema[category] as Array<Record<string, unknown>>
        if (!arr[0]) arr[0] = {}
        arr[0][field.id] = node
      } else {
        const obj = schema[category] as Record<string, unknown>
        obj[field.id] = node
      }
    }

    return schema
  }, [fieldMappings, selectedFieldIds, selectedFieldMap])

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-3 shadow-sm dark:border-slate-700 dark:bg-slate-800">
      {/* 标题 */}
      <div className="mb-3 flex items-center gap-2 border-b border-slate-100 pb-2 dark:border-slate-700">
        <span className="flex h-5 w-5 items-center justify-center rounded-full bg-primary text-[10px] font-black text-primary-foreground">
          2
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          字段设置
        </h3>
      </div>

      <div className="space-y-2.5">
        {/* 字段选择器 */}
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-2">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              步骤 1：选择业务字段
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
            <Popover open={popoverOpen} onOpenChange={setPopoverOpen}>
              <PopoverTrigger asChild>
                <Button
                  ref={triggerRef}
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
              <PopoverContent
                className="p-2"
                align="start"
                style={{ width: contentWidth }}
              >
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
              步骤 2：配置提取关键字
            </Label>
            {CATEGORY_ORDER.map((category) => (
              <div key={category} className="space-y-2">
                <div className="px-1 text-xs font-semibold text-slate-600 dark:text-slate-300">
                  {category}
                </div>
                {(groupedSelectedFieldIds[category] || []).map((fieldId) => {
                  const field = selectedFieldMap.get(fieldId)
                  if (!field) return null

                  const mappings = fieldMappings[fieldId] || []
                  const isExpanded = expandedFieldIds.has(fieldId)

                  return (
                    <Card
                      key={fieldId}
                      className="gap-0 border-slate-200 bg-slate-50 py-0.5 dark:border-slate-700 dark:bg-slate-700"
                    >
                      <CardHeader className="p-1 px-1 pb-0">
                        <div className="flex items-start justify-between gap-2 rounded-lg border border-transparent px-2 py-1.5 hover:border-slate-200 hover:bg-white/70 dark:hover:border-slate-600 dark:hover:bg-slate-800/50">
                          <button
                            type="button"
                            className="min-w-0 flex-1 text-left"
                            onClick={() => onToggleExpand(fieldId)}
                          >
                            <div className="min-w-0">
                              <div className="flex flex-wrap items-center gap-1.5">
                                <CardTitle className="text-xs font-bold">
                                  {field.name}
                                </CardTitle>
                                <Badge
                                  variant="outline"
                                  className="text-[10px]"
                                >
                                  {field.type}
                                </Badge>
                                {field.isEnum ? (
                                  <Badge
                                    variant="outline"
                                    className="text-[10px]"
                                  >
                                    枚举
                                  </Badge>
                                ) : null}
                                <Badge
                                  variant="secondary"
                                  className="text-[10px]"
                                >
                                  {mappings.length} 条映射
                                </Badge>
                                <ChevronDown
                                  className={cn(
                                    "h-3 w-3 shrink-0 text-slate-400 transition-transform duration-200",
                                    isExpanded && "rotate-180",
                                  )}
                                />
                              </div>
                            </div>
                          </button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-6 w-6 shrink-0"
                            onClick={() => onAddMapping(fieldId)}
                          >
                            <Plus className="h-3.5 w-3.5" />
                          </Button>
                        </div>
                      </CardHeader>
                      {isExpanded && (
                        <CardContent className="space-y-1.5 p-1.5 pt-0">
                          {/* 字段映射列表 */}
                          {mappings.map((mapping, index) => (
                            <div
                              key={mapping.id}
                              className="flex items-start gap-1.5 rounded-lg border border-slate-200 bg-white p-1.5 dark:border-slate-600 dark:bg-slate-800"
                            >
                              <button
                                type="button"
                                className="mt-4 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-dashed border-slate-300 text-slate-400"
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
                              <div className="grid flex-1 grid-cols-1 gap-1 min-[880px]:grid-cols-2">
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
                                    className="h-6 text-xs"
                                  />
                                </div>
                                <div>
                                  <Label className="text-[10px] text-slate-500">
                                    描述
                                  </Label>
                                  <Input
                                    value={mapping.description ?? ""}
                                    onChange={(e) =>
                                      onUpdateMapping(fieldId, mapping.id, {
                                        description: e.target.value,
                                      })
                                    }
                                    className="h-6 text-xs"
                                    placeholder="可选"
                                  />
                                </div>
                              </div>
                              <div className="flex flex-col gap-0.5 self-end pt-3">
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
                                className="h-6 w-6 self-end pt-0 text-red-500"
                                onClick={() =>
                                  onRemoveMapping(fieldId, mapping.id)
                                }
                              >
                                <Trash2 className="h-3 w-3" />
                              </Button>
                            </div>
                          ))}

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
            ))}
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
