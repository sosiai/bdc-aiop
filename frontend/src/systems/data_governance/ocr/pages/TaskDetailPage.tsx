/**
 * OCR 任务详情页面
 *
 * 展示任务概览（批次/档案类型/模板）、处理进度统计、
 * 可折叠子任务列表（状态筛选 + 分页）及 OCR 结果 Sheet。
 */
import { useNavigate } from "@tanstack/react-router"
import {
  ArrowLeft,
  ChevronDown,
  ChevronRight,
  AlertCircle,
  Pause,
  Play,
  RotateCcw,
  XCircle,
  RefreshCw,
  ExternalLink,
  FileJson,
  ChevronLeft,
} from "lucide-react"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"
import { toast } from "sonner"

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet"
import { Skeleton } from "@/components/ui/skeleton"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { useTaskEvents, type TaskProgressEvent } from "@/hooks/useTaskEvents"
import { ocrApi } from "@/systems/data_governance/template/api"
import type {
  OcrSubtaskResponse,
  OcrTaskDetailResponse,
} from "@/systems/data_governance/template/api/ocr-types"
import { getOcrTaskStatusConfig } from "@/lib/status-config"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"
import { useTemplateStore } from "@/systems/data_governance/template/stores/templateStore"

// ---------- 常量 ----------


type StatusFilter = "all" | "pending" | "processing" | "completed" | "failed"

const STATUS_FILTERS: { key: StatusFilter; label: string }[] = [
  { key: "all", label: "全部" },
  { key: "pending", label: "待处理" },
  { key: "processing", label: "处理中" },
  { key: "completed", label: "已完成" },
  { key: "failed", label: "失败" },
]

const PAGE_SIZE = 20

// ---------- 组件 ----------

interface TaskDetailPageProps {
  taskId: string
}

export function TaskDetailPage({ taskId }: TaskDetailPageProps) {
  const navigate = useNavigate()

  // 加载业务字典
  useSystemData()
  const archiveTypeCodeToName = useTemplateStore(
    (s) => s.archiveTypeCodeToName,
  )

  const [task, setTask] = useState<OcrTaskDetailResponse | null>(null)
  const [subtasks, setSubtasks] = useState<OcrSubtaskResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [operating, setOperating] = useState(false)
  const [confirmState, setConfirmState] = useState<{
    title: string
    description: string
    onConfirm: () => void | Promise<void>
  } | null>(null)

  // 子任务列表状态
  const [subtaskExpanded, setSubtaskExpanded] = useState(false)
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all")
  const [currentPage, setCurrentPage] = useState(1)
  const [expandedErrorSubtaskId, setExpandedErrorSubtaskId] = useState<
    number | null
  >(null)

  // OCR 结果 Sheet
  const [resultSheetOpen, setResultSheetOpen] = useState(false)
  const [resultSubtask, setResultSubtask] =
    useState<OcrSubtaskResponse | null>(null)
  const [resultJson, setResultJson] = useState<Record<
    string,
    unknown
  > | null>(null)
  const [resultLoading, setResultLoading] = useState(false)

  // ---------- 数据加载 ----------

  const loadTaskDetail = useCallback(async () => {
    setLoading(true)
    try {
      const response = await ocrApi.getTask(taskId)
      setTask(response)
      setSubtasks(response.subtasks || [])
    } catch (error) {
      console.error("加载任务详情失败:", error)
      toast.error("加载任务详情失败")
    } finally {
      setLoading(false)
    }
  }, [taskId])

  useEffect(() => {
    loadTaskDetail()
  }, [loadTaskDetail])

  // SSE 实时进度更新
  useTaskEvents({
    taskId,
    onMessage: useCallback((event: TaskProgressEvent) => {
      setTask((prev) => {
        if (!prev) return null
        const next = {
          ...prev,
          progress: event.progress,
          completed_count: event.completed_count,
          failed_count: event.failed_count,
          total_count: event.total_count,
          status: event.status as OcrTaskDetailResponse["status"],
        }
        // 进入终态时刷新子任务列表以保持同步
        if (
          ["completed", "failed", "cancelled"].includes(event.status) &&
          prev.status?.toUpperCase() === "PROCESSING"
        ) {
          ocrApi
            .getTask(taskId)
            .then((r) => setSubtasks(r.subtasks || []))
            .catch(console.error)
        }
        return next
      })
    }, [taskId]),
    onError: useCallback((error: Event) => {
      console.error("SSE 连接错误:", error)
    }, []),
  })

  // 子任务轮询
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null)
  useEffect(() => {
    const currentStatus = task?.status?.toUpperCase()
    if (currentStatus === "PROCESSING") {
      pollingRef.current = setInterval(() => {
        void ocrApi
          .getTask(taskId)
          .then((response) => {
            setSubtasks(response.subtasks || [])
          })
          .catch(console.error)
      }, 5000)
    } else {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
    }
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current)
    }
  }, [task?.status, taskId])

  // ---------- 操作 ----------

  const handlePause = async () => {
    setOperating(true)
    try {
      const res = await ocrApi.pauseTask(taskId)
      if (res.success) {
        toast.success("任务已暂停")
        loadTaskDetail()
      } else {
        toast.error(res.message || "暂停失败")
      }
    } catch {
      toast.error("暂停任务失败")
    } finally {
      setOperating(false)
    }
  }

  const handleResume = async () => {
    setOperating(true)
    try {
      const res = await ocrApi.resumeTask(taskId)
      if (res.success) {
        toast.success("任务已恢复")
        loadTaskDetail()
      } else {
        toast.error(res.message || "恢复失败")
      }
    } catch {
      toast.error("恢复任务失败")
    } finally {
      setOperating(false)
    }
  }

  const handleCancel = () =>
    setConfirmState({
      title: "取消任务",
      description: "确定要取消该任务吗？取消后无法恢复。",
      onConfirm: doCancel,
    })

  const doCancel = async () => {
    setOperating(true)
    try {
      const res = await ocrApi.cancelTask(taskId)
      if (res.success) {
        toast.success("任务已取消")
        loadTaskDetail()
      } else {
        toast.error(res.message || "取消失败")
      }
    } catch {
      toast.error("取消任务失败")
    } finally {
      setOperating(false)
    }
  }

  const handleRetryTask = () =>
    setConfirmState({
      title: "重试失败子任务",
      description: "确定要重试该任务中所有失败的子任务吗？",
      onConfirm: doRetryTask,
    })

  const doRetryTask = async () => {
    setOperating(true)
    try {
      const res = await ocrApi.retryTask(taskId)
      if (res.success) {
        toast.success(res.message || "任务已重新开始")
        loadTaskDetail()
      } else {
        toast.error(res.message || "重试失败")
      }
    } catch {
      toast.error("重试任务失败")
    } finally {
      setOperating(false)
    }
  }

  const handleRetrySubtask = (subtaskId: string) =>
    setConfirmState({
      title: "重试子任务",
      description: "确定要重试该子任务吗？",
      onConfirm: () => doRetrySubtask(subtaskId),
    })

  const doRetrySubtask = async (subtaskId: string) => {
    setOperating(true)
    try {
      const res = await ocrApi.retrySubtask(subtaskId)
      if (res.success) {
        toast.success("子任务已重新加入队列")
        loadTaskDetail()
      } else {
        toast.error(res.message || "重试失败")
      }
    } catch {
      toast.error("重试失败")
    } finally {
      setOperating(false)
    }
  }

  const handleViewResult = async (subtask: OcrSubtaskResponse) => {
    setResultSubtask(subtask)
    setResultJson(null)
    setResultSheetOpen(true)
    setResultLoading(true)
    try {
      const res = await ocrApi.getSubtaskResult(subtask.id)
      setResultJson(res.ocr_result_json ?? null)
    } catch {
      toast.error("加载解析结果失败")
    } finally {
      setResultLoading(false)
    }
  }

  // ---------- 计算 ----------

  const taskStatus = task?.status?.toUpperCase()
  const canPause = taskStatus === "PENDING" || taskStatus === "PROCESSING"
  const canResume = taskStatus === "PAUSED"
  const canCancel =
    taskStatus && !["COMPLETED", "CANCELLED"].includes(taskStatus)
  const canRetry =
    (taskStatus === "COMPLETED" || taskStatus === "FAILED") &&
    (task?.failed_count ?? 0) > 0

  const pendingCount =
    (task?.total_count ?? 0) -
    (task?.completed_count ?? 0) -
    (task?.failed_count ?? 0)
  const successRate =
    task && task.total_count > 0
      ? ((task.completed_count / task.total_count) * 100).toFixed(1)
      : "0.0"

  // 子任务筛选与分页
  const filteredSubtasks = useMemo(() => {
    if (statusFilter === "all") return subtasks
    return subtasks.filter(
      (s) => s.status?.toUpperCase() === statusFilter.toUpperCase(),
    )
  }, [subtasks, statusFilter])

  const totalPages = Math.max(1, Math.ceil(filteredSubtasks.length / PAGE_SIZE))
  const pagedSubtasks = useMemo(() => {
    const start = (currentPage - 1) * PAGE_SIZE
    return filteredSubtasks.slice(start, start + PAGE_SIZE)
  }, [filteredSubtasks, currentPage])

  // 切换筛选时重置页码
  const handleStatusFilterChange = (filter: StatusFilter) => {
    setStatusFilter(filter)
    setCurrentPage(1)
  }

  // 状态计数
  const statusCounts = useMemo(() => {
    const counts: Record<string, number> = {}
    for (const s of subtasks) {
      const key = s.status?.toUpperCase() ?? "UNKNOWN"
      counts[key] = (counts[key] || 0) + 1
    }
    return counts
  }, [subtasks])

  const formatTime = (iso: string) => new Date(iso).toLocaleString()

  // ---------- 渲染 ----------

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* Header */}
      <header className="h-12 bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => navigate({ to: "/data-governance/ocr/tasks" })}
            className="text-xs gap-1"
          >
            <ArrowLeft className="h-4 w-4" />
            返回列表
          </Button>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">
            任务详情
          </span>
        </div>
        <div className="flex items-center gap-2">
          {canPause && (
            <Button
              size="sm"
              variant="outline"
              onClick={handlePause}
              disabled={operating}
              className="text-xs gap-1"
            >
              <Pause className="h-4 w-4" />
              暂停
            </Button>
          )}
          {canResume && (
            <Button
              size="sm"
              variant="outline"
              onClick={handleResume}
              disabled={operating}
              className="text-xs gap-1"
            >
              <Play className="h-4 w-4" />
              恢复
            </Button>
          )}
          {canCancel && (
            <Button
              size="sm"
              variant="destructive"
              onClick={handleCancel}
              disabled={operating}
              className="text-xs gap-1"
            >
              <XCircle className="h-4 w-4" />
              取消
            </Button>
          )}
          {canRetry && (
            <Button
              size="sm"
              variant="default"
              onClick={handleRetryTask}
              disabled={operating}
              className="text-xs gap-1 bg-amber-600 hover:bg-amber-700"
            >
              <RefreshCw className="h-4 w-4" />
              重试失败 ({task!.failed_count})
            </Button>
          )}
        </div>
      </header>

      {/* 主内容区 */}
      <div className="flex-1 p-[15px] overflow-auto space-y-4">
        {loading ? (
          <LoadingSkeleton />
        ) : !task ? (
          <Card>
            <CardContent className="p-8 text-center text-slate-500">
              任务不存在
            </CardContent>
          </Card>
        ) : (
          <>
            {/* A. 任务概览 */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base font-medium flex items-center gap-2">
                  任务概览
                  <Badge className={getOcrTaskStatusConfig(task.status).className}>
                    {getOcrTaskStatusConfig(task.status).label}
                  </Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-x-6 gap-y-3">
                  <InfoItem label="任务编号" value={task.task_no || `#${task.id}`} />
                  <InfoItem
                    label="任务类型"
                    value={task.task_type === "batch" ? "批量任务" : "验证任务"}
                  />
                  <InfoItem
                    label="档案批次"
                    value={task.batch_name || (task.batch_id ? `批次 #${task.batch_id}` : "-")}
                  />
                  <InfoItem
                    label="档案类型"
                    value={
                      task.archive_type_name ||
                      (task.archive_type
                        ? (archiveTypeCodeToName[task.archive_type] ?? task.archive_type)
                        : "-")
                    }
                  />
                  <div>
                    <div className="text-xs text-slate-500 mb-0.5">OCR 模板</div>
                    {task.template_name && task.template_id ? (
                      <button
                        type="button"
                        className="text-sm text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300 flex items-center gap-1 cursor-pointer"
                        onClick={() =>
                          navigate({
                            to: "/data-governance/template/$id/edit",
                            params: { id: String(task.template_id) },
                          })
                        }
                      >
                        {task.template_name}
                        <ExternalLink className="h-3 w-3" />
                      </button>
                    ) : (
                      <div className="text-sm">
                        {task.template_name || (task.template_id ? `模板 #${task.template_id}` : "-")}
                      </div>
                    )}
                  </div>
                  <InfoItem
                    label="优先级"
                    value={
                      task.priority === "HIGH"
                        ? "高"
                        : task.priority === "LOW"
                          ? "低"
                          : "普通"
                    }
                  />
                  <InfoItem label="并发数" value={String(task.concurrency ?? 5)} />
                  <InfoItem label="描述" value={task.description || "-"} />
                  <InfoItem
                    label="创建时间"
                    value={task.created_at ? formatTime(task.created_at) : "-"}
                  />
                  <InfoItem
                    label="开始时间"
                    value={task.started_at ? formatTime(task.started_at) : "-"}
                  />
                  <InfoItem
                    label="完成时间"
                    value={task.completed_at ? formatTime(task.completed_at) : "-"}
                  />
                </div>
              </CardContent>
            </Card>

            {/* B. 处理进度 */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base font-medium">处理进度</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* 进度百分比 + 进度条 */}
                <div className="text-center">
                  <div className="text-3xl font-bold text-slate-900 dark:text-slate-100">
                    {Math.round(task.progress)}%
                  </div>
                </div>
                <div className="w-full bg-slate-200 dark:bg-slate-600 rounded-full h-3">
                  <div
                    className="bg-blue-500 h-3 rounded-full transition-all duration-500"
                    style={{ width: `${Math.min(task.progress, 100)}%` }}
                  />
                </div>

                {/* 统计卡片 */}
                <div className="grid grid-cols-4 gap-3 text-center">
                  <StatCard label="总数" value={task.total_count} />
                  <StatCard
                    label="成功"
                    value={task.completed_count}
                    color="text-green-600 dark:text-green-400"
                    bg="bg-green-50 dark:bg-green-900/20"
                  />
                  <StatCard
                    label="失败"
                    value={task.failed_count}
                    color="text-red-600 dark:text-red-400"
                    bg="bg-red-50 dark:bg-red-900/20"
                  />
                  <StatCard label="成功率" value={`${successRate}%`} />
                </div>

                {/* 状态分布条 */}
                {task.total_count > 0 && (
                  <div className="space-y-1.5">
                    <StatusBar
                      label="成功"
                      count={task.completed_count}
                      total={task.total_count}
                      color="bg-green-500"
                    />
                    <StatusBar
                      label="待处理"
                      count={pendingCount}
                      total={task.total_count}
                      color="bg-slate-400"
                    />
                    <StatusBar
                      label="失败"
                      count={task.failed_count}
                      total={task.total_count}
                      color="bg-red-500"
                    />
                  </div>
                )}
              </CardContent>
            </Card>

            {/* C. 子任务列表（可折叠） */}
            <Card>
              <button
                type="button"
                className="w-full"
                onClick={() => setSubtaskExpanded(!subtaskExpanded)}
              >
                <CardHeader className="pb-3 flex-row items-center justify-between space-y-0">
                  <CardTitle className="text-base font-medium flex items-center gap-2">
                    {subtaskExpanded ? (
                      <ChevronDown className="h-4 w-4" />
                    ) : (
                      <ChevronRight className="h-4 w-4" />
                    )}
                    子任务
                  </CardTitle>
                  <span className="text-xs text-slate-500 font-normal">
                    {task.failed_count > 0 && (
                      <span className="text-red-500 mr-2">
                        失败 {task.failed_count}
                      </span>
                    )}
                    共 {task.total_count}
                  </span>
                </CardHeader>
              </button>

              {subtaskExpanded && (
                <CardContent className="p-0">
                  {/* 状态筛选 tabs */}
                  <div className="flex items-center gap-1 px-4 pb-3 border-b border-slate-100 dark:border-slate-700">
                    {STATUS_FILTERS.map(({ key, label }) => {
                      const count =
                        key === "all"
                          ? subtasks.length
                          : statusCounts[key.toUpperCase()] ?? 0
                      return (
                        <button
                          key={key}
                          type="button"
                          className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                            statusFilter === key
                              ? "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400"
                              : "text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-700"
                          }`}
                          onClick={() => handleStatusFilterChange(key)}
                        >
                          {label}
                          {count > 0 && (
                            <span className="ml-1 opacity-70">({count})</span>
                          )}
                        </button>
                      )
                    })}
                  </div>

                  {/* 表格 */}
                  <Table>
                    <TableHeader>
                      <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                        <TableHead className="p-3 text-xs font-bold w-16">
                          ID
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold">
                          档案类型
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold w-20">
                          状态
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold w-16 text-center">
                          重试
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold w-20">
                          处理时间
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold w-36">
                          创建时间
                        </TableHead>
                        <TableHead className="p-3 text-xs font-bold text-right w-32">
                          操作
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {pagedSubtasks.length === 0 ? (
                        <TableRow>
                          <TableCell
                            colSpan={7}
                            className="text-center p-8 text-slate-500"
                          >
                            {statusFilter === "all"
                              ? "暂无子任务"
                              : `没有${STATUS_FILTERS.find((f) => f.key === statusFilter)?.label || ""}状态的子任务`}
                          </TableCell>
                        </TableRow>
                      ) : (
                        pagedSubtasks.map((subtask) => (
                          <SubtaskRow
                            key={subtask.id}
                            subtask={subtask}
                            archiveTypeCodeToName={archiveTypeCodeToName}
                            expandedErrorId={expandedErrorSubtaskId}
                            onToggleError={(id) =>
                              setExpandedErrorSubtaskId(
                                expandedErrorSubtaskId === id ? null : id,
                              )
                            }
                            onRetry={handleRetrySubtask}
                            onViewResult={handleViewResult}
                          />
                        ))
                      )}
                    </TableBody>
                  </Table>

                  {/* 分页 */}
                  {totalPages > 1 && (
                    <div className="flex items-center justify-between px-4 py-3 border-t border-slate-100 dark:border-slate-700">
                      <span className="text-xs text-slate-500">
                        共 {filteredSubtasks.length} 条，第 {currentPage}/
                        {totalPages} 页
                      </span>
                      <div className="flex items-center gap-1">
                        <Button
                          variant="outline"
                          size="sm"
                          disabled={currentPage <= 1}
                          onClick={() => setCurrentPage((p) => p - 1)}
                          className="h-7 px-2"
                        >
                          <ChevronLeft className="h-3 w-3" />
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          disabled={currentPage >= totalPages}
                          onClick={() => setCurrentPage((p) => p + 1)}
                          className="h-7 px-2"
                        >
                          <ChevronRight className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  )}
                </CardContent>
              )}
            </Card>
          </>
        )}
      </div>

      {/* 操作确认对话框 */}
      <AlertDialog
        open={!!confirmState}
        onOpenChange={(open) => !open && setConfirmState(null)}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{confirmState?.title}</AlertDialogTitle>
            <AlertDialogDescription>
              {confirmState?.description}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>取消</AlertDialogCancel>
            <AlertDialogAction
              onClick={async () => {
                const fn = confirmState?.onConfirm
                setConfirmState(null)
                if (fn) await fn()
              }}
            >
              确认
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      {/* D. OCR 结果 Sheet */}
      <Sheet open={resultSheetOpen} onOpenChange={setResultSheetOpen}>
        <SheetContent className="sm:max-w-lg overflow-y-auto">
          <SheetHeader>
            <SheetTitle className="flex items-center gap-2 text-base">
              <FileJson className="h-5 w-5" />
              子任务 #{resultSubtask?.id} 解析结果
            </SheetTitle>
          </SheetHeader>
          <div className="mt-4 space-y-3">
            {resultSubtask && (
              <div className="grid grid-cols-2 gap-2 text-xs">
                <InfoItem
                  label="档案类型"
                  value={
                    resultSubtask.archive_type
                      ? (archiveTypeCodeToName[resultSubtask.archive_type] ??
                         resultSubtask.archive_type)
                      : "-"
                  }
                />
                <InfoItem
                  label="状态"
                  value={getOcrTaskStatusConfig(resultSubtask.status).label}
                />
              </div>
            )}
            {resultLoading ? (
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-5/6" />
              </div>
            ) : resultJson ? (
              <ResultFieldsView resultJson={resultJson} />
            ) : (
              <div className="text-sm text-slate-500 text-center py-8">
                暂无解析结果
              </div>
            )}
          </div>
        </SheetContent>
      </Sheet>
    </div>
  )
}

// ---------- 子组件 ----------

function ResultFieldsView({
  resultJson,
}: {
  resultJson: Record<string, unknown>
}) {
  // OCR 结果字段可能在顶层 fields，或嵌套在 raw_json.fields
  const rawFields =
    (Array.isArray((resultJson as { fields?: unknown }).fields)
      ? (resultJson as { fields: unknown[] }).fields
      : Array.isArray(
            (resultJson as { raw_json?: { fields?: unknown } }).raw_json?.fields,
          )
        ? ((resultJson as { raw_json: { fields: unknown[] } }).raw_json.fields)
        : []) as Array<Record<string, unknown>>

  const rows = rawFields.map((f) => ({
    name: String(f.field_name ?? f.name ?? f.key ?? "-"),
    value: String(f.field_value ?? f.value ?? ""),
    confidence:
      f.confidence != null && !Number.isNaN(Number(f.confidence))
        ? Number(f.confidence)
        : null,
  }))

  return (
    <div className="space-y-3">
      {rows.length > 0 ? (
        <div className="rounded border border-slate-200 dark:border-slate-700 overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                <TableHead className="p-2.5 text-xs font-bold">字段</TableHead>
                <TableHead className="p-2.5 text-xs font-bold">识别值</TableHead>
                <TableHead className="p-2.5 text-xs font-bold w-16 text-right">
                  置信度
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {rows.map((r, i) => (
                <TableRow key={`${r.name}-${i}`}>
                  <TableCell className="p-2.5 text-xs text-slate-500 align-top whitespace-nowrap">
                    {r.name}
                  </TableCell>
                  <TableCell className="p-2.5 text-xs align-top break-all">
                    {r.value || <span className="text-slate-400">—</span>}
                  </TableCell>
                  <TableCell className="p-2.5 text-xs text-right text-slate-400 align-top">
                    {r.confidence != null
                      ? `${Math.round(r.confidence * 100)}%`
                      : "—"}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      ) : (
        <div className="text-xs text-slate-500">未识别到结构化字段</div>
      )}

      <details className="text-xs">
        <summary className="cursor-pointer text-slate-500 hover:text-slate-700 dark:hover:text-slate-300 select-none">
          查看原始 JSON
        </summary>
        <pre className="mt-2 font-mono bg-slate-50 dark:bg-slate-800 p-3 rounded border border-slate-200 dark:border-slate-700 overflow-auto max-h-[50vh] whitespace-pre-wrap break-all">
          {JSON.stringify(resultJson, null, 2)}
        </pre>
      </details>
    </div>
  )
}

function InfoItem({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-xs text-slate-500 mb-0.5">{label}</div>
      <div className="text-sm">{value}</div>
    </div>
  )
}

function StatCard({
  label,
  value,
  color = "",
  bg = "bg-slate-50 dark:bg-slate-700/50",
}: {
  label: string
  value: number | string
  color?: string
  bg?: string
}) {
  return (
    <div className={`${bg} rounded p-2.5`}>
      <div className="text-xs text-slate-500">{label}</div>
      <div className={`text-lg font-bold ${color}`}>{value}</div>
    </div>
  )
}

function StatusBar({
  label,
  count,
  total,
  color,
}: {
  label: string
  count: number
  total: number
  color: string
}) {
  const pct = total > 0 ? (count / total) * 100 : 0
  return (
    <div className="flex items-center gap-2 text-xs">
      <span className="w-12 text-slate-500 shrink-0">{label}</span>
      <div className="flex-1 bg-slate-100 dark:bg-slate-700 rounded-full h-2">
        <div
          className={`${color} h-2 rounded-full transition-all`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <span className="w-24 text-right text-slate-500 shrink-0">
        {count} ({pct.toFixed(1)}%)
      </span>
    </div>
  )
}

function SubtaskRow({
  subtask,
  archiveTypeCodeToName,
  expandedErrorId,
  onToggleError,
  onRetry,
  onViewResult,
}: {
  subtask: OcrSubtaskResponse
  archiveTypeCodeToName: Record<string, string>
  expandedErrorId: number | null
  onToggleError: (id: number) => void
  onRetry: (id: string) => void
  onViewResult: (subtask: OcrSubtaskResponse) => void
}) {
  const isProcessing = subtask.status?.toUpperCase() === "PROCESSING"
  const isFailed = subtask.status?.toUpperCase() === "FAILED"
  const isCompleted = subtask.status?.toUpperCase() === "COMPLETED"
  const showError = expandedErrorId === subtask.id && subtask.error_message

  return (
    <>
      <TableRow className={isProcessing ? "animate-pulse bg-blue-50/50" : ""}>
        <TableCell className="p-3 font-mono text-xs">{subtask.id}</TableCell>
        <TableCell className="p-3 text-xs">
          {subtask.archive_type
            ? (archiveTypeCodeToName[subtask.archive_type] ??
               subtask.archive_type)
            : "-"}
        </TableCell>
        <TableCell className="p-3">
          <Badge
            className={
              getOcrTaskStatusConfig(subtask.status).className
            }
          >
            {getOcrTaskStatusConfig(subtask.status).label}
          </Badge>
        </TableCell>
        <TableCell className="p-3 text-xs text-slate-500 text-center">
          {subtask.retry_count || 0}
        </TableCell>
        <TableCell className="p-3 text-xs text-slate-500">
          {subtask.processing_time_ms
            ? `${(subtask.processing_time_ms / 1000).toFixed(1)}s`
            : "-"}
        </TableCell>
        <TableCell className="p-3 text-xs text-slate-400">
          {subtask.created_at ? formatTime(subtask.created_at) : "-"}
        </TableCell>
        <TableCell className="p-3 text-right">
          <div className="flex items-center gap-1 justify-end">
            {isCompleted && (
              <Button
                variant="ghost"
                size="sm"
                className="h-7 px-2 text-xs text-blue-600 hover:text-blue-700"
                onClick={() => onViewResult(subtask)}
              >
                <FileJson className="h-3 w-3 mr-1" />
                结果
              </Button>
            )}
            {isFailed && subtask.error_message && (
              <Button
                variant="ghost"
                size="sm"
                className="h-7 px-2 text-xs text-red-600 hover:text-red-700"
                onClick={() => onToggleError(subtask.id)}
              >
                <AlertCircle className="h-3 w-3 mr-1" />
                {expandedErrorId === subtask.id ? "收起" : "详情"}
              </Button>
            )}
            {isFailed && (
              <Button
                variant="ghost"
                size="sm"
                className="h-7 px-2 text-xs text-amber-600 hover:text-amber-700"
                onClick={() => onRetry(subtask.id.toString())}
              >
                <RotateCcw className="h-3 w-3 mr-1" />
                重试
              </Button>
            )}
          </div>
        </TableCell>
      </TableRow>
      {showError && (
        <TableRow className="bg-red-50/50 dark:bg-red-900/10">
          <TableCell colSpan={7} className="p-3">
            <div className="flex items-start gap-2 text-xs">
              <AlertCircle className="h-4 w-4 text-red-500 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <div className="font-medium text-red-600 dark:text-red-400 mb-1">
                  错误信息
                </div>
                <pre className="text-slate-600 dark:text-slate-300 whitespace-pre-wrap break-all font-mono text-xs bg-white/50 dark:bg-slate-800/50 p-2 rounded border border-red-200 dark:border-red-800">
                  {subtask.error_message}
                </pre>
              </div>
            </div>
          </TableCell>
        </TableRow>
      )}
    </>
  )
}

function LoadingSkeleton() {
  return (
    <>
      <Card>
        <CardHeader>
          <Skeleton className="h-6 w-32" />
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="space-y-2">
                <Skeleton className="h-3 w-16" />
                <Skeleton className="h-5 w-24" />
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <Skeleton className="h-6 w-24" />
        </CardHeader>
        <CardContent className="space-y-4">
          <Skeleton className="h-8 w-24 mx-auto" />
          <Skeleton className="h-3 w-full" />
          <div className="grid grid-cols-4 gap-3">
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-16 w-full" />
            ))}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <Skeleton className="h-6 w-32" />
        </CardHeader>
        <CardContent>
          <Skeleton className="h-10 w-full" />
        </CardContent>
      </Card>
    </>
  )
}

function formatTime(iso: string) {
  return new Date(iso).toLocaleString()
}
