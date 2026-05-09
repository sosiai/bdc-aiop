/**
 * 结果查看组件
 * 显示 OCR 识别结果和满意度反馈
 *
 * @module systems/data_governance/template/components/ResultViewer
 */

import { useMemo, useState } from "react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Textarea } from "@/components/ui/textarea"
import type { OcrResult, ProcessState } from "../types"

export interface ResultViewerProps {
  /** 处理状态 */
  processState: ProcessState
  /** 任务进度（0-100） */
  progress?: number
  /** 当前步骤说明 */
  currentStep?: string
  /** 预计剩余时间（秒） */
  estimatedTime?: number
  /** OCR 结果 */
  result: OcrResult | null
  /** 当前高亮的标注ID（点击图片标注时设置） */
  highlightedAnnotationId?: string | null
  /** 点击结果字段回调 */
  onSelectField?: (fieldName: string, page?: number) => void
  /** 满意度评分 */
  satisfactionRating?: "satisfied" | "neutral" | "unsatisfied"
  /** 满意度反馈 */
  satisfactionFeedback?: string
  /** 设置满意度评分回调 */
  onSetSatisfactionRating: (
    rating: "satisfied" | "neutral" | "unsatisfied",
  ) => void
  /** 设置满意度反馈回调 */
  onSetSatisfactionFeedback: (feedback: string) => void
  /** 提交满意度反馈回调 */
  onSubmitFeedback: () => void
}

/**
 * 结果查看组件
 */
export function ResultViewer({
  processState,
  progress = 0,
  currentStep = "正在处理...",
  estimatedTime,
  result,
  highlightedAnnotationId,
  onSelectField,
  satisfactionRating,
  satisfactionFeedback = "",
  onSetSatisfactionRating,
  onSetSatisfactionFeedback,
  onSubmitFeedback,
}: ResultViewerProps) {
  const [fieldFilter, setFieldFilter] = useState<
    "all" | "low_confidence" | "empty"
  >("all")

  /** 格式化剩余时间 */
  const formatTime = (seconds: number): string => {
    if (seconds < 60) return `${seconds}秒`
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60
    return remainingSeconds > 0
      ? `${minutes}分${remainingSeconds}秒`
      : `${minutes}分钟`
  }

  const filteredFields = useMemo(() => {
    if (!result) return []
    if (fieldFilter === "all") return result.fields
    return result.fields.filter((field) => field.status === fieldFilter)
  }, [fieldFilter, result])

  return (
    <div className="!bg-white dark:!bg-slate-800 border !border-slate-200 dark:!border-slate-700 rounded-xl p-4 shadow-sm">
      {/* 标题 */}
      <div className="flex items-center gap-2 mb-4 border-b border-slate-50 dark:border-slate-700 pb-2">
        <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
          4
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          处理结果
        </h3>
      </div>

      <div className="space-y-4">
        {/* 处理中状态 */}
        {processState === "loading" && (
          <div className="space-y-3 p-4 bg-slate-50 dark:bg-slate-700/30 rounded-lg">
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-600 dark:text-slate-300">
                {currentStep}
              </span>
              <span className="font-bold text-blue-600">{progress}%</span>
            </div>
            <Progress value={progress} className="h-2" />
            {estimatedTime !== undefined && estimatedTime > 0 && (
              <p className="text-xs text-slate-500 dark:text-slate-400">
                预计剩余时间：{formatTime(estimatedTime)}
              </p>
            )}
          </div>
        )}

        {/* 处理完成结果 */}
        {processState === "success" && result && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center gap-2">
              <Button
                type="button"
                size="sm"
                variant={fieldFilter === "all" ? "default" : "outline"}
                className="h-7 text-xs"
                onClick={() => setFieldFilter("all")}
              >
                全部字段
              </Button>
              <Button
                type="button"
                size="sm"
                variant={
                  fieldFilter === "low_confidence" ? "default" : "outline"
                }
                className="h-7 text-xs"
                onClick={() => setFieldFilter("low_confidence")}
              >
                低置信度
              </Button>
              <Button
                type="button"
                size="sm"
                variant={fieldFilter === "empty" ? "default" : "outline"}
                className="h-7 text-xs"
                onClick={() => setFieldFilter("empty")}
              >
                空值
              </Button>
            </div>

            <Tabs defaultValue="form" className="w-full">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="form">表单视图</TabsTrigger>
                <TabsTrigger value="json">原始 JSON</TabsTrigger>
              </TabsList>

              {/* 表单视图 */}
              <TabsContent value="form">
                <ScrollArea className="h-[340px] border rounded-lg overflow-x-auto">
                  <Table className="w-full min-w-0" style={{ tableLayout: "fixed" }}>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="text-xs w-[120px]">字段名称</TableHead>
                        <TableHead className="text-xs" style={{ width: "1px", minWidth: "120px" }}>识别值</TableHead>
                        <TableHead className="text-xs w-[80px]">定位</TableHead>
                        <TableHead className="text-xs w-[70px]">
                          置信度
                        </TableHead>
                        <TableHead className="text-xs w-[60px]">
                          状态
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredFields.map((field, index) => (
                        <TableRow
                          key={index}
                          className={`cursor-pointer transition-colors ${
                            highlightedAnnotationId === field.name
                              ? "bg-yellow-100 dark:bg-yellow-900/30"
                              : field.status === "low_confidence"
                                ? "bg-amber-50/80 dark:bg-amber-950/20 border-l-4 border-amber-400"
                                : field.status === "empty"
                                  ? "bg-slate-50/50 dark:bg-slate-800/50"
                                  : ""
                          }`}
                          onClick={() =>
                            onSelectField?.(field.name, field.page)
                          }
                        >
                          <TableCell className="text-xs font-medium">
                            <div className="space-y-1">
                              <div>{field.name}</div>
                              {field.sourceFieldName ? (
                                <div className="text-[11px] text-slate-500 dark:text-slate-400">
                                  来源: {field.sourceFieldName}
                                </div>
                              ) : null}
                            </div>
                          </TableCell>
                          <TableCell className="text-xs" style={{ maxWidth: "240px" }}>
                            <div className="break-all leading-relaxed" title={String(field.value)}>
                              {String(field.value) || "-"}
                            </div>
                          </TableCell>
                          <TableCell className="text-xs">
                            {field.bbox ? (
                              <Badge variant="outline" className="text-[10px]">
                                第 {field.page ?? field.bbox.page ?? 1} 页
                              </Badge>
                            ) : (
                              <span className="text-slate-400 dark:text-slate-500">
                                无定位
                              </span>
                            )}
                          </TableCell>
                          <TableCell className="text-xs text-right">
                            <span
                              className={`font-mono px-1.5 py-0.5 rounded text-[11px] ${
                                field.confidence >= 0.8
                                  ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                                  : field.confidence >= 0.5
                                    ? "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400"
                                    : "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                              }`}
                            >
                              {(field.confidence * 100).toFixed(0)}%
                            </span>
                          </TableCell>
                          <TableCell className="text-xs text-right">
                            <Badge
                              variant={
                                field.status === "success"
                                  ? "default"
                                  : field.status === "empty"
                                    ? "outline"
                                    : "secondary"
                              }
                              className="text-[10px]"
                            >
                              {field.status === "success"
                                ? "成功"
                                : field.status === "empty"
                                  ? "空值"
                                  : "低置信度"}
                            </Badge>
                          </TableCell>
                        </TableRow>
                      ))}
                      {filteredFields.length === 0 ? (
                        <TableRow>
                          <TableCell
                            colSpan={5}
                            className="py-8 text-center text-xs text-slate-500"
                          >
                            当前筛选条件下没有字段。
                          </TableCell>
                        </TableRow>
                      ) : null}
                    </TableBody>
                  </Table>
                </ScrollArea>
              </TabsContent>

              {/* JSON 视图 */}
              <TabsContent value="json">
                <ScrollArea className="h-[340px] border rounded-lg">
                  <pre className="p-3 text-xs font-mono bg-slate-50 dark:bg-slate-800">
                    {JSON.stringify(result.rawJson, null, 2)}
                  </pre>
                </ScrollArea>
              </TabsContent>
            </Tabs>

            {/* 满意度反馈 */}
            <div className="space-y-3 pt-4 border-t border-slate-100 dark:border-slate-700">
              <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
                验证满意度
              </Label>
              <RadioGroup
                value={satisfactionRating}
                onValueChange={(value) =>
                  onSetSatisfactionRating(
                    value as "satisfied" | "neutral" | "unsatisfied",
                  )
                }
                className="flex gap-4"
              >
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="satisfied" id="satisfied" />
                  <Label htmlFor="satisfied" className="text-xs cursor-pointer">
                    满意
                  </Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="neutral" id="neutral" />
                  <Label htmlFor="neutral" className="text-xs cursor-pointer">
                    基本满意
                  </Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="unsatisfied" id="unsatisfied" />
                  <Label
                    htmlFor="unsatisfied"
                    className="text-xs cursor-pointer"
                  >
                    不满意
                  </Label>
                </div>
              </RadioGroup>

              {satisfactionRating && (
                <div className="space-y-2">
                  <Textarea
                    value={satisfactionFeedback}
                    onChange={(e) => onSetSatisfactionFeedback(e.target.value)}
                    placeholder="请输入修改意见..."
                    className="min-h-[60px] text-xs"
                  />
                  <Button
                    size="sm"
                    onClick={onSubmitFeedback}
                    className="text-xs"
                  >
                    提交反馈
                  </Button>
                </div>
              )}
            </div>
          </div>
        )}

        {/* 初始状态 */}
        {processState === "idle" && !result && (
          <div className="text-center py-8 text-slate-400 dark:text-slate-500">
            <p className="text-sm">点击上方按钮开始 OCR 识别</p>
            <p className="text-xs mt-1">配置完成后可查看识别结果</p>
          </div>
        )}
      </div>
    </div>
  )
}
