/**
 * OCR 任务创建页面
 */
import { useNavigate } from "@tanstack/react-router"
import { ArrowLeft, Info } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { archiveApi, ocrApi } from "@/systems/data_governance/template/api"
import { systemApi } from "@/systems/data_governance/template/api/system-client"
import type { ArchiveTypeResponse } from "@/systems/data_governance/template/api/system-client"
import type {
  ArchiveBatchResponse,
} from "@/systems/data_governance/template/api/types"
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
  const [archiveTypes, setArchiveTypes] = useState<ArchiveTypeResponse[]>([])
  const [batches, setBatches] = useState<ArchiveBatchResponse[]>([])
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [previewInfo, setPreviewInfo] = useState<{ batchName?: string; archiveCount?: number } | null>(null)

  // Form state
  const [taskType, setTaskType] = useState<"batch" | "validation">("batch")
  const [priority, setPriority] = useState<"HIGH" | "NORMAL" | "LOW">("NORMAL")
  const [archiveType, setArchiveType] = useState<ArchiveTypeResponse | null>(null)
  const [batchId, setBatchId] = useState<string>("")
  const [templateId, setTemplateId] = useState<string | null>(null)
  const [description, setDescription] = useState("")
  const [concurrency, setConcurrency] = useState<string>("5")

  // Load archive types and batches on mount
  useEffect(() => {
    const loadInitialData = async () => {
      setLoading(true)
      try {
        // Load archive types
        const types = await systemApi.listArchiveTypes({ is_active: true })
        setArchiveTypes(types || [])

        // Load batches (no status filter to show all available)
        const batchResponse = await archiveApi.listBatches({ page_size: 100 })
        if (batchResponse.items) {
          setBatches(batchResponse.items)
        }
      } catch (error) {
        console.error("加载初始数据失败:", error)
        toast.error("加载初始数据失败")
      } finally {
        setLoading(false)
      }
    }
    loadInitialData()
  }, [])

  // Load templates when archive type changes
  useEffect(() => {
    const loadTemplates = async () => {
      if (!archiveType) {
        setTemplates([])
        return
      }
      setLoading(true)
      try {
        const response = await ocrApi.listTemplates({ page_size: 100, archive_type: archiveType.type_code })
        if (response.success && response.data) {
          const officialTemplates = response.data.filter((t) => t.status === "OFFICIAL")
          if (officialTemplates.length > 0) {
            setTemplates(officialTemplates)
          } else {
            const draftTemplates = response.data.filter((t) => t.status === "DRAFT")
            setTemplates(draftTemplates)
          }
        }
      } catch (error) {
        console.error("加载模板列表失败:", error)
      } finally {
        setLoading(false)
      }
    }
    loadTemplates()
  }, [archiveType])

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

      if (!archiveType) {
        toast.error("请选择档案类型")
        return
      }

      if (!batchId) {
        toast.error("请选择档案批次")
        return
      }

      if (!templateId) {
        toast.error("请选择OCR模板")
        return
      }

      setSubmitting(true)
      try {
        const taskData: OcrTaskCreate = {
          task_type: taskType,
          priority: priority,
          template_id: parseInt(templateId, 10),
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
      archiveType,
      batchId,
      templateId,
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
            <CardHeader className="pb-2">
              <CardTitle className="text-base">创建 OCR 任务</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  {/* 任务类型 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">任务类型</label>
                    <Select value={taskType} onValueChange={(v) => setTaskType(v as "batch" | "validation")}>
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder="选择任务类型" />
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

                  {/* 档案类型 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">
                      档案类型 <span className="text-red-500">*</span>
                    </label>
                    <Select
                      value={archiveType?.id?.toString() || ""}
                      onValueChange={(v) => {
                        const selected = archiveTypes.find((t) => t.id.toString() === v)
                        setArchiveType(selected || null)
                        setTemplateId(null)
                      }}
                      disabled={loading}
                    >
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder="选择档案类型" />
                      </SelectTrigger>
                      <SelectContent>
                        {archiveTypes.map((t) => (
                          <SelectItem key={t.id} value={t.id.toString()}>
                            {t.type_name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                {/* 档案批次 (批量任务) */}
                {taskType === "batch" && (
                  <div className="space-y-1">
                    <label className="text-xs font-medium">
                      档案批次 <span className="text-red-500">*</span>
                    </label>
                    <Select value={batchId} onValueChange={(v) => setBatchId(v)} disabled={loading}>
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder="选择档案批次" />
                      </SelectTrigger>
                      <SelectContent>
                        {batches.map((b) => (
                          <SelectItem key={b.id} value={b.id.toString()}>
                            {b.batch_name} ({b.batch_no})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    {previewInfo && (
                      <div className="flex items-center gap-2 py-1 px-2 bg-blue-50 dark:bg-blue-900/20 rounded text-xs text-blue-600 dark:text-blue-400">
                        <Info className="h-3 w-3" />
                        {previewInfo.batchName} · 约 {previewInfo.archiveCount} 个档案
                      </div>
                    )}
                  </div>
                )}

                <div className="grid grid-cols-2 gap-3">
                  {/* OCR 模板 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">
                      OCR 模板 <span className="text-red-500">*</span>
                    </label>
                    <Select
                      value={templateId || ""}
                      onValueChange={(v) => setTemplateId(v)}
                      disabled={loading || !archiveType}
                    >
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder={archiveType ? "选择模板" : "先选档案类型"} />
                      </SelectTrigger>
                      <SelectContent>
                        {templates.length > 0 ? (
                          templates.map((t) => (
                            <SelectItem key={t.id} value={t.id.toString()}>
                              {t.name}
                            </SelectItem>
                          ))
                        ) : (
                          <SelectItem value="empty" disabled>
                            {archiveType ? "该档案类型下无可用模板" : "先选档案类型"}
                          </SelectItem>
                        )}
                      </SelectContent>
                    </Select>
                  </div>

                  {/* 优先级 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">优先级</label>
                    <Select value={priority} onValueChange={(v) => setPriority(v as "HIGH" | "NORMAL" | "LOW")}>
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder="选择优先级" />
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
                </div>

                <div className="grid grid-cols-2 gap-3">
                  {/* 并发数 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">并发数</label>
                    <Select value={concurrency} onValueChange={(v) => setConcurrency(v)}>
                      <SelectTrigger className="w-full text-xs h-7">
                        <SelectValue placeholder="选择并发数" />
                      </SelectTrigger>
                      <SelectContent>
                        {CONCURRENCY_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            {opt.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  {/* 任务描述 */}
                  <div className="space-y-1">
                    <label className="text-xs font-medium">任务描述</label>
                    <Input
                      placeholder="选填"
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      className="w-full h-7 text-xs"
                    />
                  </div>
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
