/**
 * OCR 任务列表页面
 */
import { Link } from "@tanstack/react-router"
import { Plus, RefreshCw } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { DataListPage } from "@/components/DataListPage/DataListPage"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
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
import { ocrApi } from "@/systems/data_governance/template/api"
import type { OcrTaskResponse } from "@/systems/data_governance/template/api/ocr-types"

/** 状态徽章映射 */
const STATUS_CONFIG: Record<string, { label: string; className: string }> = {
  pending: {
    label: "待处理",
    className: "bg-muted text-muted-foreground",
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
  paused: {
    label: "已暂停",
    className:
      "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
  },
  cancelled: {
    label: "已取消",
    className: "bg-muted text-muted-foreground",
  },
}

/**
 * OCR 任务列表页面
 */
export function TaskListPage() {
  const [tasks, setTasks] = useState<OcrTaskResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("all")

  // 加载任务列表
  const loadTasks = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const response = await ocrApi.listTasks({
          page: pageNum,
          page_size: 10,
          status: statusFilter === "all" ? undefined : statusFilter,
        })
        if (response.success && response.data) {
          setTasks(response.data)
          setTotal(response.total)
          setPage(response.page)
          setTotalPages(response.total_pages)
        }
      } catch (error) {
        console.error("加载任务列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [statusFilter],
  )

  // 筛选条件变化时重新加载
  useEffect(() => {
    loadTasks(1)
  }, [loadTasks])

  // 刷新
  const handleRefresh = () => {
    loadTasks(page)
  }

  // 操作按钮
  const actions = (
    <div className="flex items-center gap-2">
      <Badge variant="secondary" className="h-8 px-3 text-xs">
        共 {total} 个任务
      </Badge>
      <Button asChild size="sm" variant="default">
        <Link to="/data-governance/ocr/tasks/new">
          <Plus className="h-4 w-4 mr-1" />
          新建任务
        </Link>
      </Button>
    </div>
  )

  // 筛选区
  const filters = (
    <div className="flex flex-wrap items-center gap-2">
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
    </div>
  )

  return (
    <DataListPage
      title="OCR 任务"
      description="查看批量识别和模板验证任务的执行进度、失败情况与最近处理状态。"
      actions={actions}
      filters={filters}
    >
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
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
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell
                    colSpan={8}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : tasks.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="p-10">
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
                  const statusConfig =
                    STATUS_CONFIG[task.status] || STATUS_CONFIG.pending
                  return (
                    <TableRow
                      key={task.id}
                      className="hover:bg-muted/50 cursor-pointer"
                    >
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
                            className="bg-blue-500 h-2 transition-all"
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
                      <TableCell className="p-3 text-xs text-muted-foreground">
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
    </DataListPage>
  )
}
