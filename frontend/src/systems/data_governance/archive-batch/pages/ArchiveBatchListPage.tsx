/**
 * 档案批次列表页面
 */

import { Archive, Eye, Plus, RefreshCw } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { useForm } from "react-hook-form"
import { toast } from "sonner"

import { DataListPage } from "@/components/DataListPage/DataListPage"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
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
import { archiveApi } from "@/systems/data_governance/template/api"
import type {
  ArchiveBatchResponse,
  ArchiveResponse,
} from "@/systems/data_governance/template/api/types"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"

interface CreateBatchFormValues {
  batch_name: string
  division_id: number
  source_type: string
  archive_type: string
  data_source_id?: number
  data_source_sql_id?: number
  query_conditions?: string
}

/** 批次状态配置 */
const BATCH_STATUS_CONFIG: Record<
  string,
  { label: string; className: string }
> = {
  pending: {
    label: "待处理",
    className:
      "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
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
}

/**
 * 档案批次列表页面
 */
export function ArchiveBatchListPage() {
  const [batches, setBatches] = useState<ArchiveBatchResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [total, setTotal] = useState(0)
  const [totalPages, setTotalPages] = useState(1)

  // 新建批次对话框状态
  const [showCreateDialog, setShowCreateDialog] = useState(false)
  const [creating, setCreating] = useState(false)

  // 批次详情对话框状态
  const [showDetailDialog, setShowDetailDialog] = useState(false)
  const [detailBatch, setDetailBatch] = useState<ArchiveBatchResponse | null>(null)
  const [batchArchives, setBatchArchives] = useState<ArchiveResponse[]>([])
  const [loadingArchives, setLoadingArchives] = useState(false)

  // 查看批次详情
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingBatch, setDeletingBatch] = useState<ArchiveBatchResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  // 确认删除
  const handleDelete = async () => {
    if (!deletingBatch) return
    setDeleting(true)
    try {
      await archiveApi.deleteBatch(deletingBatch.id)
      toast.success("批次删除成功")
      setDeleteDialogOpen(false)
      setDeletingBatch(null)
      loadBatches(page)
    } catch (error) {
      console.error("删除批次失败:", error)
      toast.error("删除批次失败")
    } finally {
      setDeleting(false)
    }
  }

  const handleViewDetail = async (batch: ArchiveBatchResponse) => {
    setDetailBatch(batch)
    setShowDetailDialog(true)
    setLoadingArchives(true)
    try {
      // 获取该批次下的档案列表
      const response = await archiveApi.listArchives({
        batch_id: batch.id,
        page_size: 100,
      }) as unknown as { success: boolean; data?: { items: ArchiveResponse[] } }
      const data = response.success && response.data ? response.data : (response as unknown as { items: ArchiveResponse[] })
      setBatchArchives(data.items || [])
    } catch (error) {
      console.error("加载批次档案失败:", error)
    } finally {
      setLoadingArchives(false)
    }
  }

  // 从数据源导入
  const [importing, setImporting] = useState(false)
  const handleImport = async () => {
    if (!detailBatch) return
    setImporting(true)
    try {
      const result = await archiveApi.importArchivesFromDatasource(detailBatch.id)
      if (result.success) {
        toast.success(result.message)
      } else {
        toast.error(result.message)
      }
      // 刷新批次详情
      handleViewDetail(detailBatch)
      loadBatches(page)
    } catch (error) {
      console.error("导入失败:", error)
      toast.error("导入失败")
    } finally {
      setImporting(false)
    }
  }

  // 触发预处理
  const [triggering, setTriggering] = useState(false)
  const handleTriggerPreprocess = async () => {
    if (!detailBatch) return
    setTriggering(true)
    try {
      const result = await archiveApi.triggerBatchPreprocess(detailBatch.id)
      toast.success(result.message)
      // 刷新批次详情
      handleViewDetail(detailBatch)
      loadBatches(page)
    } catch (error) {
      console.error("触发预处理失败:", error)
      toast.error("触发预处理失败")
    } finally {
      setTriggering(false)
    }
  }

  // 更新批次状态
  const [updatingStatus, setUpdatingStatus] = useState(false)
  const handleUpdateStatus = async (newStatus: string) => {
    if (!detailBatch) return
    setUpdatingStatus(true)
    try {
      await archiveApi.updateBatchStatus(detailBatch.id, newStatus)
      toast.success(`状态已更新为 ${newStatus}`)
      // 刷新批次详情
      handleViewDetail(detailBatch)
      loadBatches(page)
    } catch (error) {
      console.error("更新状态失败:", error)
      toast.error("更新状态失败")
    } finally {
      setUpdatingStatus(false)
    }
  }

  // 档案类型（从 API 获取）
  const { archiveTypes } = useSystemData()

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("")
  const [archiveTypeFilter, setArchiveTypeFilter] = useState<string>("")

  // 新建批次表单
  const form = useForm<CreateBatchFormValues>({
    defaultValues: {
      batch_name: "",
      division_id: 1, // 默认区县
      source_type: "1100",
      archive_type: "",
      query_conditions: "",
    },
  })

  // 提交新建批次
  const handleCreateBatch = async (values: CreateBatchFormValues) => {
    setCreating(true)
    try {
      const queryConditions = values.query_conditions
        ? JSON.parse(values.query_conditions)
        : undefined
      await archiveApi.createBatch({
        batch_name: values.batch_name,
        division_id: values.division_id,
        source_type: values.source_type,
        archive_type: values.archive_type || undefined,
        data_source_id: values.data_source_id,
        data_source_sql_id: values.data_source_sql_id,
        query_conditions: queryConditions,
      })
      toast.success("批次创建成功")
      setShowCreateDialog(false)
      form.reset()
      loadBatches(1)
    } catch (error) {
      console.error("创建批次失败:", error)
      toast.error("创建批次失败")
    } finally {
      setCreating(false)
    }
  }

  // 加载批次列表
  const loadBatches = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const response = await archiveApi.listBatches({
          page: pageNum,
          page_size: pageSize,
          status: statusFilter || undefined,
          archive_type: archiveTypeFilter || undefined,
        })
        setBatches(response.items)
        setTotal(response.total)
        setPage(response.page)
        setTotalPages(response.total_pages)
      } catch (error) {
        console.error("加载批次列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [pageSize, statusFilter, archiveTypeFilter],
  )

  useEffect(() => {
    loadBatches(1)
  }, [loadBatches])

  // 获取状态配置
  const getStatusConfig = (status: string) => {
    return BATCH_STATUS_CONFIG[status] || BATCH_STATUS_CONFIG.pending
  }

  // 格式化日期
  const formatDate = (dateStr: string | undefined | null) => {
    if (!dateStr) return "-"
    return new Date(dateStr).toLocaleString("zh-CN")
  }

  const actions = (
    <div className="flex items-center gap-2">
      <Button
        variant="default"
        size="sm"
        onClick={() => setShowCreateDialog(true)}
      >
        <Plus className="mr-1 h-4 w-4" />
        新建批次
      </Button>
      <Badge variant="secondary" className="h-8 px-3 text-xs">
        共 {total} 个批次
      </Badge>
      <Button
        variant="outline"
        size="sm"
        onClick={() => loadBatches(page)}
        disabled={loading}
      >
        <RefreshCw
          className={`mr-1 h-4 w-4 ${loading ? "animate-spin" : ""}`}
        />
        刷新
      </Button>
    </div>
  )

  const filters = (
    <div className="flex flex-wrap gap-3">
      <div className="w-[180px]">
        <Select
          value={statusFilter || "all"}
          onValueChange={(value) => {
            setStatusFilter(value === "all" ? "" : value)
          }}
        >
          <SelectTrigger>
            <SelectValue placeholder="批次状态" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">全部状态</SelectItem>
            <SelectItem value="pending">待处理</SelectItem>
            <SelectItem value="processing">处理中</SelectItem>
            <SelectItem value="completed">已完成</SelectItem>
            <SelectItem value="failed">失败</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="w-[180px]">
        <Select
          value={archiveTypeFilter || "all"}
          onValueChange={(value) => {
            setArchiveTypeFilter(value === "all" ? "" : value)
          }}
        >
          <SelectTrigger>
            <SelectValue placeholder="档案类型" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">全部类型</SelectItem>
            {archiveTypes.map((type) => (
              <SelectItem key={type} value={type}>
                {type}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
    </div>
  )

  return (
    <DataListPage
      title="档案批次"
      description="管理档案批次、监控处理进度，并快速筛选不同状态和档案类型的处理队列。"
      actions={actions}
      filters={filters}
    >
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="text-muted-foreground">加载中...</div>
            </div>
          ) : batches.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-8 text-muted-foreground">
              <Archive className="h-8 w-8 mb-2" />
              <p>暂无批次数据</p>
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow className="bg-muted/50">
                    <TableHead className="p-3 text-xs font-bold">
                      批次号
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      批次名称
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      档案类型
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      处理进度
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      状态
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      创建时间
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold w-[80px]">
                      操作
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {batches.map((batch) => {
                    const statusConfig = getStatusConfig(batch.status)
                    // completed_count may not be in the type but might be returned by API
                    const completedCount =
                      (batch as unknown as { completed_count?: number })
                        .completed_count || 0
                    const progress =
                      batch.total_count > 0
                        ? Math.round((completedCount / batch.total_count) * 100)
                        : 0
                    return (
                      <TableRow key={batch.id} className="hover:bg-muted/50">
                        <TableCell className="p-3">
                          <span className="text-sm font-medium">
                            {batch.batch_no}
                          </span>
                        </TableCell>
                        <TableCell className="p-3 text-sm">
                          {batch.batch_name}
                        </TableCell>
                        <TableCell className="p-3 text-xs text-muted-foreground">
                          {batch.archive_type || "-"}
                        </TableCell>
                        <TableCell className="p-3">
                          <div className="flex items-center gap-2">
                            <div className="h-2 w-20 overflow-hidden rounded-full bg-muted">
                              <div
                                className="h-full bg-primary"
                                style={{ width: `${progress}%` }}
                              />
                            </div>
                            <span className="text-xs text-muted-foreground">
                              {completedCount}/{batch.total_count}
                            </span>
                          </div>
                        </TableCell>
                        <TableCell className="p-3">
                          <Badge
                            className={statusConfig.className}
                            variant="secondary"
                          >
                            {statusConfig.label}
                          </Badge>
                        </TableCell>
                        <TableCell className="p-3 text-xs text-muted-foreground">
                          {formatDate(batch.created_at)}
                        </TableCell>
                        <TableCell className="p-3">
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleViewDetail(batch)}
                            className="h-7 px-2 text-xs"
                          >
                            <Eye className="h-4 w-4" />
                          </Button>
                        </TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>

              {/* 分页 */}
              {totalPages > 1 && (
                <div className="flex items-center justify-between mt-4">
                  <div className="text-sm text-muted-foreground">
                    第 {page} 页，共 {totalPages} 页，共 {total} 条
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => loadBatches(page - 1)}
                      disabled={page <= 1}
                    >
                      上一页
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => loadBatches(page + 1)}
                      disabled={page >= totalPages}
                    >
                      下一页
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </Card>
      </div>

      {/* 新建批次对话框 */}
      <Dialog open={showCreateDialog} onOpenChange={setShowCreateDialog}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>新建档案批次</DialogTitle>
          </DialogHeader>
          <Form {...form}>
            <form
              onSubmit={form.handleSubmit(handleCreateBatch)}
              className="space-y-4"
            >
              <FormField
                control={form.control}
                name="batch_name"
                rules={{ required: "请输入批次名称" }}
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>批次名称</FormLabel>
                    <FormControl>
                      <Input placeholder="请输入批次名称" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="source_type"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>数据来源</FormLabel>
                    <FormControl>
                      <Select
                        value={field.value}
                        onValueChange={field.onChange}
                      >
                        <SelectTrigger>
                          <SelectValue placeholder="请选择数据来源" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="1100">1100 - 政务数据</SelectItem>
                          <SelectItem value="2020">2020 - 档案系统</SelectItem>
                          <SelectItem value="1910">1910 - 历史数据</SelectItem>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="archive_type"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>档案类型</FormLabel>
                    <FormControl>
                      <Select
                        value={field.value}
                        onValueChange={field.onChange}
                      >
                        <SelectTrigger>
                          <SelectValue placeholder="请选择档案类型（可选）" />
                        </SelectTrigger>
                        <SelectContent>
                          {archiveTypes.map((type) => (
                            <SelectItem key={type} value={type}>
                              {type}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="query_conditions"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>查询条件（JSON）</FormLabel>
                    <FormControl>
                      <Input
                        placeholder='{"field": "value"}（可选）'
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setShowCreateDialog(false)}
                >
                  取消
                </Button>
                <Button type="submit" disabled={creating}>
                  {creating ? "创建中..." : "创建"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>

      {/* 批次详情对话框 */}
      <Dialog open={showDetailDialog} onOpenChange={setShowDetailDialog}>
        <DialogContent className="sm:max-w-[800px] max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>批次详情</DialogTitle>
          </DialogHeader>
          {detailBatch && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    批次号
                  </label>
                  <p className="text-sm">{detailBatch.batch_no}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    批次名称
                  </label>
                  <p className="text-sm">{detailBatch.batch_name}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    数据来源
                  </label>
                  <p className="text-sm">{detailBatch.source_type}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    档案类型
                  </label>
                  <p className="text-sm">{detailBatch.archive_type || "-"}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    总数/已完成
                  </label>
                  <p className="text-sm">
                    {detailBatch.total_count} /{" "}
                    {(detailBatch as unknown as { completed_count?: number }).completed_count || 0}
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    状态
                  </label>
                  <div className="flex items-center gap-2 mt-1">
                    <Badge className={getStatusConfig(detailBatch.status).className}>
                      {getStatusConfig(detailBatch.status).label}
                    </Badge>
                    {detailBatch.status === "PENDING" && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleUpdateStatus("PROCESSING")}
                        disabled={updatingStatus}
                        className="h-6 text-xs"
                      >
                        开始处理
                      </Button>
                    )}
                    {detailBatch.status === "PROCESSING" && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleUpdateStatus("COMPLETED")}
                        disabled={updatingStatus}
                        className="h-6 text-xs"
                      >
                        标记完成
                      </Button>
                    )}
                  </div>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    创建时间
                  </label>
                  <p className="text-sm">
                    {detailBatch.created_at
                      ? new Date(detailBatch.created_at).toLocaleString()
                      : "-"}
                  </p>
                </div>
              </div>

              {/* 操作按钮 */}
              <div className="flex gap-2 pt-4 border-t">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={handleImport}
                  disabled={importing}
                >
                  {importing ? "导入中..." : "从数据源导入"}
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={handleTriggerPreprocess}
                  disabled={triggering || batchArchives.length === 0}
                >
                  {triggering ? "触发中..." : "触发预处理"}
                </Button>
                <div className="flex-1" />
                <Button
                  size="sm"
                  variant="destructive"
                  onClick={() => {
                    setDeletingBatch(detailBatch)
                    setDeleteDialogOpen(true)
                  }}
                >
                  删除批次
                </Button>
              </div>

              {/* 批次下的档案列表 */}
              <div>
                <label className="text-sm font-medium text-muted-foreground mb-2 block">
                  档案列表
                </label>
                {loadingArchives ? (
                  <p className="text-sm text-muted-foreground">加载中...</p>
                ) : batchArchives.length === 0 ? (
                  <p className="text-sm text-muted-foreground">暂无档案</p>
                ) : (
                  <div className="border rounded-md max-h-[300px] overflow-y-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead className="text-xs">业务号</TableHead>
                          <TableHead className="text-xs">档案类型</TableHead>
                          <TableHead className="text-xs">页数</TableHead>
                          <TableHead className="text-xs">状态</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {batchArchives.map((archive) => (
                          <TableRow key={archive.id}>
                            <TableCell className="text-xs">
                              {archive.business_id}
                            </TableCell>
                            <TableCell className="text-xs">
                              {archive.archive_type || "-"}
                            </TableCell>
                            <TableCell className="text-xs">
                              {archive.page_count}页
                            </TableCell>
                            <TableCell className="text-xs">
                              <Badge
                                variant="secondary"
                                className={
                                  archive.file_status === "ready"
                                    ? "bg-green-100 text-green-700"
                                    : archive.file_status === "failed"
                                      ? "bg-red-100 text-red-700"
                                      : "bg-yellow-100 text-yellow-700"
                                }
                              >
                                {archive.file_status === "ready"
                                  ? "已处理"
                                  : archive.file_status === "failed"
                                    ? "失败"
                                    : "待处理"}
                              </Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                )}
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* 删除确认对话框 */}
      <Dialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
        <DialogContent className="sm:max-w-[400px]">
          <DialogHeader>
            <DialogTitle>确认删除批次</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <p className="text-sm">
              确定要删除批次 "
              <span className="font-medium">{deletingBatch?.batch_name}</span>" 吗？
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              删除后该批次下的所有档案将一并删除，此操作不可恢复。
            </p>
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setDeleteDialogOpen(false)}
            >
              取消
            </Button>
            <Button
              variant="destructive"
              onClick={handleDelete}
              disabled={deleting}
            >
              {deleting ? "删除中..." : "删除"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </DataListPage>
  )
}
