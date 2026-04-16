/**
 * OCR 任务创建页面
 */
import { useNavigate } from "@tanstack/react-router"
import { ArrowLeft, Info } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { archiveApi, ocrApi } from "@/systems/data_governance/template/api"
import type {
  OcrTaskCreate,
  OcrTemplateResponse,
} from "@/systems/data_governance/template/api/ocr-types"

const PRIORITY_OPTIONS = [
  { value: "HIGH", label: "高优先级" },
  { value: "NORMAL", label: "普通优先级" },
  { value: "LOW", label: "低优先级" },
]

const TASK_TYPE_OPTIONS = [
  { value: "batch", label: "批量任务" },
  { value: "validation", label: "验证任务" },
]

const CONCURRENCY_OPTIONS = [
  { value: "1", label: "1（串行）" },
  { value: "3", label: "3" },
  { value: "5", label: "5（默认）" },
  { value: "10", label: "10" },
  { value: "20", label: "20" },
]

export function TaskCreatePage() {
  const navigate = useNavigate()

  const [templates, setTemplates] = useState<OcrTemplateResponse[]>([])
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [previewInfo, setPreviewInfo] = useState<{ batchName?: string; archiveCount?: number } | null>(null)

  // Form state
  const [taskType, setTaskType] = useState<"batch" | "validation">("batch")
  const [priority, setPriority] = useState<"HIGH" | "NORMAL" | "LOW">("NORMAL")
  const [templateId, setTemplateId] = useState<string | null>(null)
  const [batchId, setBatchId] = useState<string>("")
  const [description, setDescription] = useState("")
  const [concurrency, setConcurrency] = useState<string>("5")

  // Load templates on mount
  useEffect(() => {
    const loadTemplates = async () => {
      setLoading(true)
      try {
        const response = await ocrApi.listTemplates({ page_size: 100 })
        if (response.success && response.data) {
          // Filter only official templates
          const officialTemplates = response.data.filter(
            (t) => t.status === "official",
          )
          setTemplates(officialTemplates)
        }
      } catch (error) {
        console.error("加载模板列表失败:", error)
        toast.error("加载模板列表失败")
      } finally {
        setLoading(false)
      }
    }
    loadTemplates()
  }, [])

  // Load batch preview info when batchId changes
  useEffect(() => {
    const loadBatchPreview = async () => {
      if (taskType === "batch" && batchId && parseInt(batchId) > 0) {
        try {
          const batch = await archiveApi.getBatch(parseInt(batchId))
          setPreviewInfo({
            batchName: batch.batch_name || `批次 #${batchId}`,
            archiveCount: batch.total_count || 0,
          })
        } catch {
          setPreviewInfo({ batchName: `批次 #${batchId}`, archiveCount: 0 })
        }
      } else {
        setPreviewInfo(null)
      }
    }
    const debounce = setTimeout(loadBatchPreview, 500)
    return () => clearTimeout(debounce)
  }, [taskType, batchId])

  const handleSubmit = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault()

      if (!templateId) {
        toast.error("请选择模板")
        return
      }

      if (taskType === "batch" && !batchId) {
        toast.error("请输入批次ID")
        return
      }

      setSubmitting(true)
      try {
        const taskData: OcrTaskCreate = {
          task_type: taskType,
          priority: priority,
          template_id: parseInt(templateId!, 10),
          description: description || undefined,
          concurrency: parseInt(concurrency, 10),
        }

        if (taskType === "batch") {
          taskData.batch_id = parseInt(batchId, 10)
        }

        const response = await ocrApi.createTask(taskData)
        if (response.success) {
          toast.success("任务创建成功")
          navigate({ to: "/data-governance/ocr/tasks" })
        } else {
          toast.error(response.message || "创建失败")
        }
      } catch (error) {
        console.error("创建任务失败:", error)
        toast.error("创建任务失败，请重试")
      } finally {
        setSubmitting(false)
      }
    },
    [
      taskType,
      priority,
      templateId,
      batchId,
      description,
      concurrency,
      navigate,
    ],
  )

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
      <header className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-400 dark:text-slate-500 font-bold">
            业务治理
          </span>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">
            OCR 任务创建
          </span>
        </div>
        <Button
          variant="default"
          size="sm"
          onClick={() => navigate({ to: "/data-governance/ocr/tasks" })}
          className="text-xs gap-1"
        >
          <ArrowLeft className="h-4 w-4" />
          返回列表
        </Button>
      </header>

      {/* 主内容区 */}
      <div className="flex-1 overflow-auto p-6">
        <div className="max-w-2xl mx-auto">
          <Card>
            <CardHeader>
              <CardTitle>任务配置</CardTitle>
              <CardDescription>
                填写任务参数以创建新的 OCR 识别任务
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-6">
                {/* 任务类型 */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">任务类型</label>
                  <Select
                    value={taskType}
                    onValueChange={(v) =>
                      setTaskType(v as "batch" | "validation")
                    }
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {TASK_TYPE_OPTIONS.map((opt) => (
                        <SelectItem key={opt.value} value={opt.value}>
                          {opt.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* 模板选择 */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">
                    OCR 模板 <span className="text-red-500">*</span>
                  </label>
                  <Select
                    value={templateId || ""}
                    onValueChange={(v) => setTemplateId(v)}
                    disabled={loading}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="请选择模板" />
                    </SelectTrigger>
                    <SelectContent>
                      {templates.map((t) => (
                        <SelectItem key={t.id} value={t.id.toString()}>
                          {t.name} ({t.archive_type})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  {templates.length === 0 && !loading && (
                    <p className="text-sm text-muted-foreground">
                      暂无可用模板，请先创建并发布模板
                    </p>
                  )}
                </div>

                {/* 批次ID (批量任务) */}
                {taskType === "batch" && (
                  <div className="space-y-2">
                    <label className="text-sm font-medium">
                      批次 ID <span className="text-red-500">*</span>
                    </label>
                    <Input
                      type="number"
                      placeholder="请输入批次ID"
                      value={batchId}
                      onChange={(e) => setBatchId(e.target.value)}
                      min={1}
                    />
                    <p className="text-sm text-muted-foreground">
                      输入要处理的档案批次ID，系统将处理该批次下所有有文件的档案
                    </p>
                    {/* 批次预览信息 */}
                    {previewInfo && (
                      <div className="flex items-center gap-2 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200 dark:border-blue-800">
                        <Info className="h-4 w-4 text-blue-500 flex-shrink-0" />
                        <div className="flex-1">
                          <div className="text-sm font-medium text-blue-700 dark:text-blue-300">
                            {previewInfo.batchName}
                          </div>
                          <div className="text-xs text-blue-600 dark:text-blue-400">
                            预计处理 <Badge variant="secondary" className="text-xs">{previewInfo.archiveCount}</Badge> 个档案文件
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* 优先级 */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">优先级</label>
                  <Select
                    value={priority}
                    onValueChange={(v) =>
                      setPriority(v as "HIGH" | "NORMAL" | "LOW")
                    }
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {PRIORITY_OPTIONS.map((opt) => (
                        <SelectItem key={opt.value} value={opt.value}>
                          {opt.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* 并发数 */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">并发数</label>
                  <Select
                    value={concurrency}
                    onValueChange={(v) => setConcurrency(v)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {CONCURRENCY_OPTIONS.map((opt) => (
                        <SelectItem key={opt.value} value={opt.value}>
                          {opt.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <p className="text-sm text-muted-foreground">
                    同时处理的档案数量，默认 5
                  </p>
                </div>

                {/* 任务描述 */}
                <div className="space-y-2">
                  <label className="text-sm font-medium">任务描述</label>
                  <Textarea
                    placeholder="请输入任务描述（可选）"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={3}
                  />
                </div>

                {/* 提交按钮 */}
                <div className="flex justify-end gap-4">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() =>
                      navigate({ to: "/data-governance/ocr/tasks" })
                    }
                  >
                    取消
                  </Button>
                  <Button type="submit" disabled={submitting}>
                    {submitting ? "创建中..." : "创建任务"}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
