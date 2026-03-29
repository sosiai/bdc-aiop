/**
 * 结果查看组件
 * 显示 OCR 识别结果和满意度反馈
 *
 * @module systems/data_governance/template/components/ResultViewer
 */

import { Loader2, Play } from "lucide-react"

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
  /** 满意度评分 */
  satisfactionRating?: "satisfied" | "neutral" | "unsatisfied"
  /** 满意度反馈 */
  satisfactionFeedback?: string
  /** 执行 OCR 回调 */
  onExecute: () => void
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
  satisfactionRating,
  satisfactionFeedback = "",
  onExecute,
  onSetSatisfactionRating,
  onSetSatisfactionFeedback,
  onSubmitFeedback,
}: ResultViewerProps) {
  /** 格式化剩余时间 */
  const formatTime = (seconds: number): string => {
    if (seconds < 60) return `${seconds}秒`
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60
    return remainingSeconds > 0
      ? `${minutes}分${remainingSeconds}秒`
      : `${minutes}分钟`
  }

  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 shadow-sm">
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
        {/* 执行按钮 */}
        <Button
          onClick={onExecute}
          disabled={processState === "loading"}
          className="w-full bg-primary hover:bg-primary/90"
          size="lg"
        >
          {processState === "loading" ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              处理中...
            </>
          ) : (
            <>
              <Play className="mr-2 h-4 w-4" />
              执行提取
            </>
          )}
        </Button>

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
            <Tabs defaultValue="form" className="w-full">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="form">表单视图</TabsTrigger>
                <TabsTrigger value="json">原始 JSON</TabsTrigger>
              </TabsList>

              {/* 表单视图 */}
              <TabsContent value="form">
                <ScrollArea className="h-[200px] border rounded-lg">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="text-xs">字段名称</TableHead>
                        <TableHead className="text-xs">识别值</TableHead>
                        <TableHead className="text-xs text-right">
                          置信度
                        </TableHead>
                        <TableHead className="text-xs text-right">
                          状态
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {result.fields.map((field, index) => (
                        <TableRow
                          key={index}
                          className={
                            highlightedAnnotationId === field.name
                              ? "bg-yellow-100 dark:bg-yellow-900/30 transition-colors"
                              : ""
                          }
                        >
                          <TableCell className="text-xs font-medium">
                            {field.name}
                          </TableCell>
                          <TableCell className="text-xs">
                            {String(field.value)}
                          </TableCell>
                          <TableCell className="text-xs text-right">
                            {(field.confidence * 100).toFixed(1)}%
                          </TableCell>
                          <TableCell className="text-xs text-right">
                            <Badge
                              variant={
                                field.confidence >= 0.8
                                  ? "default"
                                  : "secondary"
                              }
                              className="text-[10px]"
                            >
                              {field.confidence >= 0.8 ? "成功" : "低置信度"}
                            </Badge>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </ScrollArea>
              </TabsContent>

              {/* JSON 视图 */}
              <TabsContent value="json">
                <ScrollArea className="h-[200px] border rounded-lg">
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
