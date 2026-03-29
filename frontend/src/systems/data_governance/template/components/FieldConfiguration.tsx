/**
 * 字段配置组件
 * 配置业务字段与 OCR 返回字段的映射关系
 *
 * @module systems/data_governance/template/components/FieldConfiguration
 */

import { ArrowDown, ArrowUp, ChevronDown, Plus, Trash2 } from "lucide-react"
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
import { toPinyin } from "../utils/pinyin"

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
  onUpdateMapping,
  onToggleExpand,
}: FieldConfigurationProps) {
  const [searchKeyword, setSearchKeyword] = useState("")

  /** 过滤后的字段列表 */
  const filteredFields = useMemo(() => {
    if (!searchKeyword) return businessFields
    return businessFields.filter((f) =>
      f.name.toLowerCase().includes(searchKeyword.toLowerCase()),
    )
  }, [businessFields, searchKeyword])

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
        {/* 字段选择器 */}
        <div className="space-y-2">
          <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
            Step1: 选择业务字段
          </Label>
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
            <PopoverContent className="w-[300px] p-2" align="start">
              {/* 搜索框 */}
              <div className="mb-2">
                <Input
                  placeholder="搜索字段..."
                  value={searchKeyword}
                  onChange={(e) => setSearchKeyword(e.target.value)}
                  className="text-xs"
                />
              </div>
              <ScrollArea className="h-[200px]">
                <div className="space-y-1">
                  {filteredFields.map((field) => (
                    <div
                      key={field.id}
                      className="flex items-center space-x-2 p-2 hover:bg-slate-50 dark:hover:bg-slate-700 rounded cursor-pointer"
                      onClick={(e) => {
                        e.stopPropagation()
                        onToggleField(field.id)
                      }}
                    >
                      <Checkbox
                        checked={selectedFieldIds.includes(field.id)}
                        onCheckedChange={() => onToggleField(field.id)}
                      />
                      <span className="text-xs">{field.name}</span>
                      {field.isEnum && (
                        <Badge variant="outline" className="text-[10px]">
                          枚举
                        </Badge>
                      )}
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </PopoverContent>
          </Popover>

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
                  className="border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-700 py-1 gap-0"
                >
                  <CardHeader className="p-1 px-1 pb-0">
                    <div
                      className="flex items-center justify-between cursor-pointer"
                      onClick={() => onToggleExpand(fieldId)}
                    >
                      <CardTitle className="text-xs font-bold flex items-center gap-2">
                        {field.name}
                        {field.isEnum && (
                          <Badge variant="outline" className="text-[10px]">
                            枚举
                          </Badge>
                        )}
                      </CardTitle>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-6 w-6"
                        onClick={(e) => {
                          e.stopPropagation()
                          onAddMapping(fieldId)
                        }}
                      >
                        <Plus className="h-3 w-3" />
                      </Button>
                    </div>
                  </CardHeader>
                  {isExpanded && (
                    <CardContent className="p-1 px-1 pt-0 space-y-1">
                      {/* 字段映射列表 */}
                      {mappings.map((mapping, index) => (
                        <div
                          key={mapping.id}
                          className="flex items-center gap-1 p-1 bg-slate-100 dark:bg-slate-700 rounded"
                        >
                          <div className="flex-1 grid grid-cols-2 gap-1">
                            <div>
                              <Label className="text-[10px] text-slate-500">
                                提取关键字
                              </Label>
                              <Input
                                value={mapping.label}
                                onChange={(e) => {
                                  const newLabel = e.target.value
                                  const newJsonKey = toPinyin(newLabel)
                                  onUpdateMapping(fieldId, mapping.id, {
                                    label: newLabel,
                                    jsonKey: newJsonKey,
                                  })
                                }}
                                className="text-xs h-6"
                              />
                            </div>
                            <div>
                              <Label className="text-[10px] text-slate-500">
                                提取关键字描述
                              </Label>
                              <Input
                                value={mapping.description ?? ""}
                                onChange={(e) =>
                                  onUpdateMapping(fieldId, mapping.id, {
                                    description: e.target.value,
                                  })
                                }
                                className="text-xs h-6"
                              />
                            </div>
                          </div>
                          {/* 优先级调整 */}
                          <div className="flex flex-col gap-0.5 self-end">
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
                            className="h-5 w-5 text-red-500 self-end"
                            onClick={() => onRemoveMapping(fieldId, mapping.id)}
                          >
                            <Trash2 className="h-2.5 w-2.5" />
                          </Button>
                        </div>
                      ))}

                      {/* 赋值逻辑说明 */}
                      {mappings.length > 1 && (
                        <div className="text-[10px] text-slate-500 bg-slate-100 dark:bg-slate-700 p-1 rounded">
                          <span className="font-medium">赋值逻辑：</span>
                          {assignmentLogic}
                        </div>
                      )}

                      {/* 枚举值显示 */}
                      {field.isEnum && field.enumValues && (
                        <div className="text-[10px] text-slate-500 p-1">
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
    </div>
  )
}
