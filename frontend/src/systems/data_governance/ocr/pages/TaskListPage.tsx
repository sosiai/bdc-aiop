/**
 * OCR 任务列表页面
 */
import { Link, useNavigate, useSearch } from "@tanstack/react-router"
import {
  ClipboardCheck,
  Eye,
  Pause,
  Play,
  Plus,
  RefreshCw,
  RotateCcw,
  Square,
  XCircle,
} from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { DataListPage } from "@/components/DataListPage/DataListPage"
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
import { Card } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { getOcrTaskStatusConfig } from "@/lib/status-config"
import { archiveApi, ocrApi } from "@/systems/data_governance/template/api"
import type { ArchiveBatchResponse } from "@/systems/data_governance/template/api/types"
import type { OcrTaskResponse } from "@/systems/data_governance/template/api/ocr-types"

interface ConfirmState {
  title: string
  description: string
  onConfirm: () => Promise<void>
}

/**
 * OCR 任务列表页面
 */
export function TaskListPage() {
  const navigate = useNavigate()
  // 从 URL 读取初始 batch_id（来自批次管理页跳转）
  const search = useSearch({ strict: false }) as { batch_id?: number }
  const initialBatchId = search.batch_id ? String(search.batch_id) : "all"

  const [tasks, setTasks] = useState<OcrTaskResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [operating, setOperating] = useState<number | null>(null)
  const [selectedTaskIds, setSelectedTaskIds] = useState<Set<number>>(new Set())
  const [batchOperating, setBatchOperating] = useState(false)
  const [confirmState, setConfirmState] = useState<ConfirmState | null>(null)

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("all")
  const [batchIdFilter, setBatchIdFilter] = useState<string>(initialBatchId)

  // 批次选项
  const [batchOptions, setBatchOptions] = useState<ArchiveBatchResponse[]>([])
  useEffect(() => {
    archiveApi.listBatches({ page_size: 100 }).then((res) => {
      setBatchOptions(res.items || [])
    }).catch(() => {/* 静默失败，批次筛选只是辅助功能 */})
  }, [])

  // 加载任务列表
  const loadTasks = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const response = await ocrApi.listTasks({
          page: pageNum,
          page_size: pageSize,
          status: statusFilter === "all" ? undefined : statusFilter,
          batch_id: batchIdFilter !== "all" ? Number(batchIdFilter) : undefined,
        })
        if (response.success && response.data) {
          setTasks(response.data)
          setTotal(response.total)
          setPage(response.page)
          setTotalPages(response.total_pages)
          setSelectedTaskIds(new Set())
        }
      } catch (error) {
        console.error("加载任务列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [statusFilter, batchIdFilter, pageSize],
  )

  // 筛选条件变化时重新加载
  useEffect(() => {
    loadTasks(1)
  }, [loadTasks])

  // 存在处理中任务时轮询刷新，让进度实时
  const hasProcessing = tasks.some(
    (t) => t.status === "processing" || t.status === "pending",
  )
  useEffect(() => {
    if (!hasProcessing) return
    const timer = setInterval(() => {
      void loadTasks(page)
    }, 5000)
    return () => clearInterval(timer)
  }, [hasProcessing, page, loadTasks])

  // 刷新
  const handleRefresh = () => {
    loadTasks(page)
  }

  // 暂停任务
  const handlePause = (taskId: number) => {
    setConfirmState({
      title: "暂停任务",
      description: "确定要暂停该任务吗？任务暂停后可随时恢复。",
      onConfirm: async () => {
        setOperating(taskId)
        try {
          const response = await ocrApi.pauseTask(taskId.toString())
          if (response.success) {
            toast.success("任务已暂停")
            loadTasks(page)
          } else {
            toast.error(response.message || "暂停失败")
          }
        } catch (error) {
          console.error("暂停任务失败:", error)
          toast.error("暂停任务失败")
        } finally {
          setOperating(null)
        }
      },
    })
  }

  // 恢复任务
  const handleResume = (taskId: number) => {
    setConfirmState({
      title: "恢复任务",
      description: "确定要恢复该任务吗？",
      onConfirm: async () => {
        setOperating(taskId)
        try {
          const response = await ocrApi.resumeTask(taskId.toString())
          if (response.success) {
            toast.success("任务已恢复")
            loadTasks(page)
          } else {
            toast.error(response.message || "恢复失败")
          }
        } catch (error) {
          console.error("恢复任务失败:", error)
          toast.error("恢复任务失败")
        } finally {
          setOperating(null)
        }
      },
    })
  }

  // 取消任务
  const handleCancel = (taskId: number) => {
    setConfirmState({
      title: "取消任务",
      description: "确定要取消该任务吗？取消后无法恢复。",
      onConfirm: async () => {
        setOperating(taskId)
        try {
          const response = await ocrApi.cancelTask(taskId.toString())
          if (response.success) {
            toast.success("任务已取消")
            loadTasks(page)
          } else {
            toast.error(response.message || "取消失败")
          }
        } catch (error) {
          console.error("取消任务失败:", error)
          toast.error("取消任务失败")
        } finally {
          setOperating(null)
        }
      },
    })
  }

  // 全选/取消全选
  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedTaskIds(new Set(tasks.map((t) => t.id)))
    } else {
      setSelectedTaskIds(new Set())
    }
  }

  // 选择/取消单个任务
  const handleSelectTask = (taskId: number, checked: boolean) => {
    const newSet = new Set(selectedTaskIds)
    if (checked) {
      newSet.add(taskId)
    } else {
      newSet.delete(taskId)
    }
    setSelectedTaskIds(newSet)
  }

  // 批量暂停
  const handleBatchPause = () => {
    if (selectedTaskIds.size === 0) {
      toast.warning("请先选择要暂停的任务")
      return
    }
    const ids = [...selectedTaskIds]
    setConfirmState({
      title: "批量暂停",
      description: `确定要暂停选中的 ${ids.length} 个任务吗？`,
      onConfirm: async () => {
        setBatchOperating(true)
        const results = await Promise.all(
          ids.map(async (taskId) => {
            try {
              const res = await ocrApi.pauseTask(taskId.toString())
              return res.success ? 1 : 0
            } catch {
              return 0
            }
          }),
        )
        const success = results.reduce((a: number, b: number) => a + b, 0)
        toast.success(`已暂停 ${success} 个任务`)
        setBatchOperating(false)
        setSelectedTaskIds(new Set())
        loadTasks(page)
      },
    })
  }

  // 批量取消
  const handleBatchCancel = () => {
    if (selectedTaskIds.size === 0) {
      toast.warning("请先选择要取消的任务")
      return
    }
    const ids = [...selectedTaskIds]
    setConfirmState({
      title: "批量取消",
      description: `确定要取消选中的 ${ids.length} 个任务吗？取消后无法恢复。`,
      onConfirm: async () => {
        setBatchOperating(true)
        const results = await Promise.all(
          ids.map(async (taskId) => {
            try {
              const res = await ocrApi.cancelTask(taskId.toString())
              return res.success ? 1 : 0
            } catch {
              return 0
            }
          }),
        )
        const success = results.reduce((a: number, b: number) => a + b, 0)
        toast.success(`已取消 ${success} 个任务`)
        setBatchOperating(false)
        setSelectedTaskIds(new Set())
        loadTasks(page)
      },
    })
  }

  // 重试任务
  const handleRetry = (taskId: number) => {
    setConfirmState({
      title: "重试失败子任务",
      description: "确定要重试该任务中所有失败的子任务吗？",
      onConfirm: async () => {
        setOperating(taskId)
        try {
          const response = await ocrApi.retryTask(taskId.toString())
          if (response.success) {
            toast.success(response.message || "任务已重新开始")
            loadTasks(page)
          } else {
            toast.error(response.message || "重试失败")
          }
        } catch (error) {
          console.error("重试任务失败:", error)
          toast.error("重试失败")
        } finally {
          setOperating(null)
        }
      },
    })
  }

  // 筛选区
  const filters = (
    <div className="flex flex-wrap items-center gap-2">
      {/* 批次筛选 */}
      <Select value={batchIdFilter} onValueChange={setBatchIdFilter}>
        <SelectTrigger className="w-[180px] text-xs h-7">
          <SelectValue placeholder="全部批次" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部批次</SelectItem>
          {batchOptions.map((b) => (
            <SelectItem key={b.id} value={String(b.id)}>
              {b.batch_name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* 状态筛选 */}
      <Select value={statusFilter} onValueChange={setStatusFilter}>
        <SelectTrigger className="w-[120px] text-xs h-7">
          <SelectValue placeholder="状态" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部状态</SelectItem>
          <SelectItem value="pending">待处理</SelectItem>
          <SelectItem value="processing">处理中</SelectItem>
          <SelectItem value="completed">已完成</SelectItem>
          <SelectItem value="failed">失败</SelectItem>
          <SelectItem value="paused">已暂停</SelectItem>
          <SelectItem value="cancelled">已取消</SelectItem>
        </SelectContent>
      </Select>

      {/* 分页数量 */}
      <Select
        value={pageSize.toString()}
        onValueChange={(v) => {
          setPageSize(Number(v))
          loadTasks(1)
        }}
      >
        <SelectTrigger className="w-[100px] text-xs h-7">
          <SelectValue placeholder="每页" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="10">10条/页</SelectItem>
          <SelectItem value="20">20条/页</SelectItem>
          <SelectItem value="50">50条/页</SelectItem>
          <SelectItem value="100">100条/页</SelectItem>
        </SelectContent>
      </Select>

      {/* 刷新按钮 */}
      <Button
        variant="outline"
        size="sm"
        onClick={handleRefresh}
        className="text-xs h-7"
      >
        <RefreshCw className="h-3 w-3 mr-1" />
        刷新
      </Button>

      <div className="flex-1" />

      {/* 批量操作 */}
      {selectedTaskIds.size > 0 && (
        <div className="flex items-center gap-2">
          <Badge variant="secondary" className="h-7 px-2 text-xs">
            已选 {selectedTaskIds.size}
          </Badge>
          <Button
            variant="outline"
            size="sm"
            onClick={handleBatchPause}
            disabled={batchOperating}
            className="h-7 px-2 text-xs text-amber-600"
          >
            <Pause className="h-3 w-3 mr-1" />
            批量暂停
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleBatchCancel}
            disabled={batchOperating}
            className="h-7 px-2 text-xs text-red-600"
          >
            <XCircle className="h-3 w-3 mr-1" />
            批量取消
          </Button>
        </div>
      )}

      <Badge variant="secondary" className="h-8 px-3 text-xs">
        共 {total} 个任务
      </Badge>
      <Button asChild size="sm" variant="default">
        <Link to="/data-governance/ocr/tasks/new">
          <Plus className="h-4 w-4 mr-1" />
          新建任务
        </Link>
      </Button>
      <Button asChild size="sm" variant="outline">
        <Link to="/data-governance/ocr/review-workbench">
          <ClipboardCheck className="h-4 w-4 mr-1" />
          审阅工作台
        </Link>
      </Button>
    </div>
  )

  return (
    <DataListPage title="OCR 任务" filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="p-3 text-xs font-bold w-[40px]">
                  <Checkbox
                    checked={
                      selectedTaskIds.size === tasks.length && tasks.length > 0
                    }
                    onCheckedChange={handleSelectAll}
                  />
                </TableHead>
                <TableHead className="p-3 text-xs font-bold w-[100px]">
                  任务ID
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  任务类型
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">状态</TableHead>
                <TableHead className="p-3 text-xs font-bold w-[180px]">
                  进度
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">总数</TableHead>
                <TableHead className="p-3 text-xs font-bold">已完成</TableHead>
                <TableHead className="p-3 text-xs font-bold">失败</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  创建时间
                </TableHead>
                <TableHead className="p-3 text-xs font-bold w-[200px] text-right">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell
                    colSpan={9}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : tasks.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={9} className="p-10">
                    <div className="space-y-1 text-center text-muted-foreground">
                      <p className="text-sm font-medium text-foreground">
                        暂无任务数据
                      </p>
                      <p className="text-xs">
                        可以先创建 OCR 任务，或切换筛选条件查看历史记录。
                      </p>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                tasks.map((task) => {
                  const statusConfig = getOcrTaskStatusConfig(task.status)
                  return (
                    <TableRow
                      key={task.id}
                      className={`cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20 ${task.status === "processing" ? "animate-pulse bg-blue-50/30" : ""}`}
                      onClick={() =>
                        navigate({
                          to: "/data-governance/ocr/tasks/$taskId",
                          params: { taskId: task.id.toString() },
                        })
                      }
                    >
                      <TableCell
                        className="p-3"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <Checkbox
                          checked={selectedTaskIds.has(task.id)}
                          onCheckedChange={(checked) =>
                            handleSelectTask(task.id, !!checked)
                          }
                        />
                      </TableCell>
                      <TableCell className="p-3 font-mono text-xs">
                        {task.id}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {task.task_type === "batch" ? "批量任务" : "验证任务"}
                      </TableCell>
                      <TableCell className="p-3">
                        <Badge
                          className={statusConfig.className}
                          variant="secondary"
                        >
                          {statusConfig.label}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-3">
                        <div className="w-full bg-muted rounded-full h-2 overflow-hidden">
                          <div
                            className={`h-2 transition-all ${task.status === "failed" ? "bg-red-500" : task.status === "completed" ? "bg-green-500" : "bg-blue-500"}`}
                            style={{ width: `${task.progress}%` }}
                          />
                        </div>
                        <span className="text-xs text-muted-foreground mt-1">
                          {Math.round(task.progress)}%
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {task.total_count}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-green-600">
                        {task.completed_count}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-red-500">
                        {task.failed_count}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {task.created_at
                          ? new Date(task.created_at).toLocaleDateString()
                          : "-"}
                      </TableCell>
                      <TableCell
                        className="p-3 text-right"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2 text-xs"
                          onClick={() =>
                            navigate({
                              to: "/data-governance/ocr/tasks/$taskId",
                              params: { taskId: task.id.toString() },
                            })
                          }
                        >
                          <Eye className="h-3 w-3 mr-1" />
                          查看
                        </Button>
                        {(task.status === "pending" ||
                          task.status === "processing") && (
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-7 px-2 text-xs text-amber-600"
                            disabled={operating === task.id}
                            onClick={() => handlePause(task.id)}
                          >
                            <Pause className="h-3 w-3 mr-1" />
                            暂停
                          </Button>
                        )}
                        {task.status === "paused" && (
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-7 px-2 text-xs text-green-600"
                            disabled={operating === task.id}
                            onClick={() => handleResume(task.id)}
                          >
                            <Play className="h-3 w-3 mr-1" />
                            恢复
                          </Button>
                        )}
                        {(task.status === "completed" ||
                          task.status === "failed") &&
                          task.failed_count > 0 && (
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 px-2 text-xs text-amber-600"
                              disabled={operating === task.id}
                              onClick={() => handleRetry(task.id)}
                            >
                              <RotateCcw className="h-3 w-3 mr-1" />
                              重试
                            </Button>
                          )}
                        {task.status &&
                          !["completed", "cancelled"].includes(task.status) && (
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 px-2 text-xs text-red-600"
                              disabled={operating === task.id}
                              onClick={() => handleCancel(task.id)}
                            >
                              <XCircle className="h-3 w-3 mr-1" />
                              取消
                            </Button>
                          )}
                      </TableCell>
                    </TableRow>
                  )
                })
              )}
            </TableBody>
          </Table>
        </Card>

        {/* 分页 */}
        {totalPages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-3">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1}
              onClick={() => loadTasks(page - 1)}
            >
              上一页
            </Button>
            <span className="text-sm text-muted-foreground">
              第 {page} / {totalPages} 页，共 {total} 条
            </span>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= totalPages}
              onClick={() => loadTasks(page + 1)}
            >
              下一页
            </Button>
          </div>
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
                await confirmState?.onConfirm()
                setConfirmState(null)
              }}
            >
              确认
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </DataListPage>
  )
}
