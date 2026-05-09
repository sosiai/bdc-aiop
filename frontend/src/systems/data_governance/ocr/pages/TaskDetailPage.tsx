/**
 * OCR 任务详情页面
 */
import { useNavigate } from "@tanstack/react-router"
import { ArrowLeft, ChevronDown, ChevronUp, AlertCircle, Pause, Play, RotateCcw, XCircle, RefreshCw } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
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
import type { OcrSubtaskResponse } from "@/systems/data_governance/template/api/ocr-types"

const STATUS_CONFIG: Record<string, { label: string; className: string }> = {
  pending: {
    label: "待处理",
    className:
      "bg-slate-100 text-slate-700 dark:bg-slate-700 dark:text-slate-300",
  },
  processing: {
    label: "处理中",
    className:
      "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400 animate-pulse",
  },
  completed: {
    label: "已完成",
    className:
      "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
  },
  failed: {
    label: "失败",
    className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
  },
  paused: {
    label: "已暂停",
    className:
      "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
  },
  cancelled: {
    label: "已取消",
    className:
      "bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400",
  },
}

const SUBTASK_STATUS_CONFIG: Record<
  string,
  { label: string; className: string }
> = {
  pending: {
    label: "待处理",
    className:
      "bg-slate-100 text-slate-700 dark:bg-slate-700 dark:text-slate-300",
  },
  processing: {
    label: "处理中",
    className:
      "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
  },
  completed: {
    label: "已完成",
    className:
      "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
  },
  failed: {
    label: "失败",
    className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
  },
  cancelled: {
    label: "已取消",
    className:
      "bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400",
  },
}

interface TaskDetailPageProps {
  taskId: string
}

export function TaskDetailPage({ taskId }: TaskDetailPageProps) {
  const navigate = useNavigate()
  const [task, setTask] = useState<any>(null)
  const [subtasks, setSubtasks] = useState<OcrSubtaskResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [operating, setOperating] = useState(false)
  const [expandedErrorSubtaskId, setExpandedErrorSubtaskId] = useState<number | null>(null)

  // 加载任务详情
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
      // 更新任务进度
      setTask((prev: any) => prev ? {
        ...prev,
        progress: event.progress,
        completed_count: event.completed_count,
        failed_count: event.failed_count,
        total_count: event.total_count,
        status: event.status,
      } : null)
    }, []),
    onError: useCallback((error: Event) => {
      console.error("SSE 连接错误:", error)
    }, []),
  })

  // 子任务列表轮询：当任务处理中时，每 5s 刷新 subtasks
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    const currentStatus = task?.status
    if (currentStatus === "PROCESSING") {
      pollingRef.current = setInterval(() => {
        void ocrApi.getTask(taskId).then((response) => {
          setSubtasks(response.subtasks || [])
        }).catch(console.error)
      }, 5000)
    } else {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
    }
    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
      }
    }
  }, [task?.status, taskId])

  // 暂停任务
  const handlePause = async () => {
    setOperating(true)
    try {
      const response = await ocrApi.pauseTask(taskId)
      if (response.success) {
        toast.success("任务已暂停")
        loadTaskDetail()
      } else {
        toast.error(response.message || "暂停失败")
      }
    } catch (error) {
      console.error("暂停任务失败:", error)
      toast.error("暂停任务失败")
    } finally {
      setOperating(false)
    }
  }

  // 恢复任务
  const handleResume = async () => {
    setOperating(true)
    try {
      const response = await ocrApi.resumeTask(taskId)
      if (response.success) {
        toast.success("任务已恢复")
        loadTaskDetail()
      } else {
        toast.error(response.message || "恢复失败")
      }
    } catch (error) {
      console.error("恢复任务失败:", error)
      toast.error("恢复任务失败")
    } finally {
      setOperating(false)
    }
  }

  // 取消任务
  const handleCancel = async () => {
    if (!confirm("确定要取消该任务吗？")) return
    setOperating(true)
    try {
      const response = await ocrApi.cancelTask(taskId)
      if (response.success) {
        toast.success("任务已取消")
        loadTaskDetail()
      } else {
        toast.error(response.message || "取消失败")
      }
    } catch (error) {
      console.error("取消任务失败:", error)
      toast.error("取消任务失败")
    } finally {
      setOperating(false)
    }
  }

  // 重试子任务
  const handleRetrySubtask = async (subtaskId: string) => {
    if (!confirm("确定要重试该子任务吗？")) return
    setOperating(true)
    try {
      const response = await ocrApi.retrySubtask(subtaskId)
      if (response.success) {
        toast.success("子任务已重新加入队列")
        loadTaskDetail()
      } else {
        toast.error(response.message || "重试失败")
      }
    } catch (error) {
      console.error("重试子任务失败:", error)
      toast.error("重试失败")
    } finally {
      setOperating(false)
    }
  }

  // 重试任务（所有失败子任务）
  const handleRetryTask = async () => {
    if (!confirm("确定要重试所有失败的子任务吗？")) return
    setOperating(true)
    try {
      const response = await ocrApi.retryTask(taskId)
      if (response.success) {
        toast.success(response.message || "任务已重新开始")
        loadTaskDetail()
      } else {
        toast.error(response.message || "重试失败")
      }
    } catch (error) {
      console.error("重试任务失败:", error)
      toast.error("重试失败")
    } finally {
      setOperating(false)
    }
  }

  const canPause = task?.status === "pending" || task?.status === "processing"
  const canResume = task?.status === "paused"
  const canCancel =
    task?.status && !["completed", "cancelled"].includes(task.status)
  const canRetry = (task?.status === "completed" || task?.status === "failed") && task?.failed_count > 0

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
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
              重试失败 ({task.failed_count})
            </Button>
          )}
        </div>
      </header>

      {/* 主内容区 */}
      <div className="flex-1 p-[15px] overflow-auto space-y-4">
        {loading ? (
          <Card>
            <CardHeader>
              <Skeleton className="h-6 w-32" />
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[1, 2, 3, 4].map(i => (
                  <div key={i} className="space-y-2">
                    <Skeleton className="h-3 w-16" />
                    <Skeleton className="h-5 w-24" />
                  </div>
                ))}
              </div>
              <Skeleton className="h-2 w-full" />
              <div className="grid grid-cols-3 gap-4">
                {[1, 2, 3].map(i => <Skeleton key={i} className="h-16 w-full" />)}
              </div>
            </CardContent>
          </Card>
        ) : !task ? (
          <Card>
            <CardContent className="p-8 text-center text-slate-500">
              任务不存在
            </CardContent>
          </Card>
        ) : (
          <>
            {/* 任务基本信息 */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base font-medium">
                  任务信息
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div>
                    <div className="text-xs text-slate-500">任务ID</div>
                    <div className="text-sm font-mono">{task.id}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">任务类型</div>
                    <div className="text-sm">
                      {task.task_type === "batch" ? "批量任务" : "验证任务"}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">状态</div>
                    <Badge
                      className={
                        STATUS_CONFIG[task.status]?.className ||
                        STATUS_CONFIG.pending.className
                      }
                    >
                      {STATUS_CONFIG[task.status]?.label || "未知"}
                    </Badge>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">优先级</div>
                    <div className="text-sm">{task.priority}</div>
                  </div>
                </div>

                {/* 进度条 */}
                <div>
                  <div className="flex justify-between text-xs text-slate-500 mb-1">
                    <span>处理进度</span>
                    <span>{Math.round(task.progress)}%</span>
                  </div>
                  <div className="w-full bg-slate-200 dark:bg-slate-600 rounded-full h-2">
                    <div
                      className="bg-blue-500 h-2 transition-all"
                      style={{ width: `${task.progress}%` }}
                    />
                  </div>
                </div>

                {/* 统计 */}
                <div className="grid grid-cols-3 gap-4 text-center">
                  <div className="bg-slate-50 dark:bg-slate-700/50 rounded p-2">
                    <div className="text-xs text-slate-500">总数</div>
                    <div className="text-lg font-bold">{task.total_count}</div>
                  </div>
                  <div className="bg-green-50 dark:bg-green-900/20 rounded p-2">
                    <div className="text-xs text-slate-500">已完成</div>
                    <div className="text-lg font-bold text-green-600">
                      {task.completed_count}
                    </div>
                  </div>
                  <div className="bg-red-50 dark:bg-red-900/20 rounded p-2">
                    <div className="text-xs text-slate-500">失败</div>
                    <div className="text-lg font-bold text-red-600">
                      {task.failed_count}
                    </div>
                  </div>
                </div>

                {task.description && (
                  <div>
                    <div className="text-xs text-slate-500">描述</div>
                    <div className="text-sm">{task.description}</div>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* 子任务列表 */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base font-medium">
                  子任务 ({subtasks.length})
                </CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <Table>
                  <TableHeader>
                    <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                      <TableHead className="p-3 text-xs font-bold">
                        子任务ID
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold">
                        档案类型
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold">
                        状态
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold">
                        重试次数
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold">
                        处理时间
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold">
                        创建时间
                      </TableHead>
                      <TableHead className="p-3 text-xs font-bold text-right">
                        操作
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {subtasks.length === 0 ? (
                      <TableRow>
                        <TableCell
                          colSpan={7}
                          className="text-center p-8 text-slate-500"
                        >
                          暂无子任务
                        </TableCell>
                      </TableRow>
                    ) : (
                      subtasks.map((subtask) => (
                        <>
                          <TableRow key={subtask.id} className={subtask.status === "processing" ? "animate-pulse bg-blue-50/50" : ""}>
                            <TableCell className="p-3 font-mono text-xs">
                              {subtask.id}
                            </TableCell>
                            <TableCell className="p-3 text-xs">
                              {subtask.archive_type || "-"}
                            </TableCell>
                            <TableCell className="p-3">
                              <Badge
                                className={
                                  SUBTASK_STATUS_CONFIG[subtask.status]
                                    ?.className ||
                                  SUBTASK_STATUS_CONFIG.pending.className
                                }
                              >
                                {SUBTASK_STATUS_CONFIG[subtask.status]?.label ||
                                  "未知"}
                              </Badge>
                            </TableCell>
                            <TableCell className="p-3 text-xs text-slate-500">
                              {subtask.retry_count || 0}
                            </TableCell>
                            <TableCell className="p-3 text-xs text-slate-500">
                              {subtask.processing_time_ms
                                ? `${(subtask.processing_time_ms / 1000).toFixed(2)}s`
                                : "-"}
                            </TableCell>
                            <TableCell className="p-3 text-xs text-slate-400">
                              {subtask.created_at
                                ? new Date(subtask.created_at).toLocaleString()
                                : "-"}
                            </TableCell>
                            <TableCell className="p-3 text-right">
                              {subtask.status === "failed" && (
                                <div className="flex items-center gap-2 justify-end">
                                  {subtask.error_message && (
                                    <Button
                                      variant="ghost"
                                      size="sm"
                                      className="h-7 px-2 text-xs text-red-600 hover:text-red-700"
                                      onClick={() => setExpandedErrorSubtaskId(
                                        expandedErrorSubtaskId === subtask.id ? null : subtask.id
                                      )}
                                    >
                                      <AlertCircle className="h-3 w-3 mr-1" />
                                      {expandedErrorSubtaskId === subtask.id ? "收起" : "详情"}
                                    </Button>
                                  )}
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    className="h-7 px-2 text-xs text-amber-600 hover:text-amber-700"
                                    onClick={() =>
                                      handleRetrySubtask(subtask.id.toString())
                                    }
                                  >
                                    <RotateCcw className="h-3 w-3 mr-1" />
                                    重试
                                  </Button>
                                </div>
                              )}
                            </TableCell>
                          </TableRow>
                          {expandedErrorSubtaskId === subtask.id && subtask.error_message && (
                            <TableRow key={`${subtask.id}-error`} className="bg-red-50/50 dark:bg-red-900/10">
                              <TableCell colSpan={7} className="p-3">
                                <div className="flex items-start gap-2 text-xs">
                                  <AlertCircle className="h-4 w-4 text-red-500 mt-0.5 flex-shrink-0" />
                                  <div className="flex-1">
                                    <div className="font-medium text-red-600 dark:text-red-400 mb-1">错误信息</div>
                                    <pre className="text-slate-600 dark:text-slate-300 whitespace-pre-wrap break-all font-mono text-xs bg-white/50 dark:bg-slate-800/50 p-2 rounded border border-red-200 dark:border-red-800">
                                      {subtask.error_message}
                                    </pre>
                                  </div>
                                </div>
                              </TableCell>
                            </TableRow>
                          )}
                        </>
                      ))
                    )}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </>
        )}
      </div>
    </div>
  )
}
