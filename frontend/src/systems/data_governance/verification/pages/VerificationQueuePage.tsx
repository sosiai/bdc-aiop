/**
 * 验证任务队列页面
 */

import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Textarea } from "@/components/ui/textarea"
import {
  verificationApi,
  type VerificationTaskResponse,
} from "@/systems/data_governance/verification/api/client"

const STATUS_COLORS: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  verified: "bg-green-100 text-green-800",
  rejected: "bg-red-100 text-red-800",
}

const STATUS_LABELS: Record<string, string> = {
  pending: "待校验",
  verified: "已通过",
  rejected: "已拒绝",
}

export function VerificationQueuePage() {
  const [tasks, setTasks] = useState<VerificationTaskResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [statusFilter, setStatusFilter] = useState<string>("")

  // 详情弹窗状态
  const [detailTask, setDetailTask] = useState<VerificationTaskResponse | null>(null)
  const [verifiedValue, setVerifiedValue] = useState("")
  const [notes, setNotes] = useState("")
  const [actionLoading, setActionLoading] = useState(false)

  const loadTasks = useCallback(async () => {
    try {
      setLoading(true)
      const params: { page: number; page_size: number; status?: string } = {
        page,
        page_size: 20,
      }
      if (statusFilter) {
        params.status = statusFilter
      }
      const res = await verificationApi.listTasks(params)
      setTasks(res.items)
      setTotalPages(res.total_pages)
      setTotal(res.total)
    } catch (error) {
      toast.error("加载验证任务失败")
      console.error(error)
    } finally {
      setLoading(false)
    }
  }, [page, statusFilter])

  useEffect(() => {
    loadTasks()
  }, [loadTasks])

  const handleStatusChange = (task: VerificationTaskResponse, newStatus: "verified" | "rejected") => {
    setDetailTask(task)
    setVerifiedValue(task.ocr_value)
    setNotes(task.notes || "")
  }

  const handleSubmitVerification = async () => {
    if (!detailTask) return
    setActionLoading(true)
    try {
      await verificationApi.updateTask(detailTask.id, {
        verified_value: verifiedValue,
        status: detailTask.status === "pending" ? "verified" : detailTask.status,
        notes,
      })
      toast.success("校验成功")
      setDetailTask(null)
      loadTasks()
    } catch (error) {
      toast.error("校验失败")
      console.error(error)
    } finally {
      setActionLoading(false)
    }
  }

  const handleReject = async () => {
    if (!detailTask) return
    setActionLoading(true)
    try {
      await verificationApi.updateTask(detailTask.id, {
        verified_value: verifiedValue,
        status: "rejected",
        notes,
      })
      toast.success("已拒绝")
      setDetailTask(null)
      loadTasks()
    } catch (error) {
      toast.error("操作失败")
      console.error(error)
    } finally {
      setActionLoading(false)
    }
  }

  const handleDelete = async (taskId: number) => {
    if (!confirm("确定要删除这条验证任务吗？")) return
    try {
      await verificationApi.deleteTask(taskId)
      toast.success("删除成功")
      loadTasks()
    } catch (error) {
      toast.error("删除失败")
      console.error(error)
    }
  }

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">验证任务队列</h1>
        <div className="flex gap-2">
          <Input
            placeholder="筛选状态"
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value)
              setPage(1)
            }}
            className="w-32"
          />
          <Button variant="outline" onClick={loadTasks}>
            刷新
          </Button>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>ID</TableHead>
              <TableHead>档案ID</TableHead>
              <TableHead>字段名称</TableHead>
              <TableHead>OCR识别值</TableHead>
              <TableHead>置信度</TableHead>
              <TableHead>状态</TableHead>
              <TableHead>创建时间</TableHead>
              <TableHead>操作</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={8} className="text-center py-8">
                  加载中...
                </TableCell>
              </TableRow>
            ) : tasks.length === 0 ? (
              <TableRow>
                <TableCell colSpan={8} className="text-center py-8">
                  暂无数据
                </TableCell>
              </TableRow>
            ) : (
              tasks.map((task) => (
                <TableRow key={task.id}>
                  <TableCell>{task.id}</TableCell>
                  <TableCell>{task.archive_id}</TableCell>
                  <TableCell>{task.field_name}</TableCell>
                  <TableCell className="max-w-xs truncate">{task.ocr_value}</TableCell>
                  <TableCell>{(task.confidence * 100).toFixed(1)}%</TableCell>
                  <TableCell>
                    <Badge className={STATUS_COLORS[task.status]}>
                      {STATUS_LABELS[task.status] || task.status}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {task.created_at ? new Date(task.created_at).toLocaleString() : "-"}
                  </TableCell>
                  <TableCell>
                    <div className="flex gap-1">
                      {task.status === "pending" && (
                        <>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleStatusChange(task, "verified")}
                          >
                            通过
                          </Button>
                          <Button
                            size="sm"
                            variant="destructive"
                            onClick={() => handleStatusChange(task, "rejected")}
                          >
                            拒绝
                          </Button>
                        </>
                      )}
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => handleDelete(task.id)}
                      >
                        删除
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      {/* 分页 */}
      <div className="flex items-center justify-between mt-4">
        <span className="text-sm text-muted-foreground">
          共 {total} 条，第 {page}/{totalPages} 页
        </span>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
          >
            上一页
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => p + 1)}
            disabled={page >= totalPages}
          >
            下一页
          </Button>
        </div>
      </div>

      {/* 校验弹窗 */}
      <Dialog open={!!detailTask} onOpenChange={(open) => !open && setDetailTask(null)}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>校验任务详情</DialogTitle>
          </DialogHeader>
          {detailTask && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium">档案ID</label>
                  <p className="text-sm text-muted-foreground">{detailTask.archive_id}</p>
                </div>
                <div>
                  <label className="text-sm font-medium">字段名称</label>
                  <p className="text-sm text-muted-foreground">{detailTask.field_name}</p>
                </div>
              </div>

              <div>
                <label className="text-sm font-medium">OCR识别值</label>
                <p className="text-sm bg-muted p-2 rounded">{detailTask.ocr_value}</p>
              </div>

              <div>
                <label className="text-sm font-medium">校验确认值</label>
                <Input
                  value={verifiedValue}
                  onChange={(e) => setVerifiedValue(e.target.value)}
                  placeholder="请输入确认值"
                />
              </div>

              <div>
                <label className="text-sm font-medium">备注</label>
                <Textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="可选备注"
                  rows={3}
                />
              </div>

              <div className="flex gap-2 justify-end">
                <Button variant="outline" onClick={() => setDetailTask(null)}>
                  取消
                </Button>
                <Button variant="destructive" onClick={handleReject} disabled={actionLoading}>
                  拒绝
                </Button>
                <Button onClick={handleSubmitVerification} disabled={actionLoading}>
                  通过
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
