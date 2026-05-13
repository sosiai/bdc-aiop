/**
 * 档案列表页面
 *
 * @module systems/data_governance/archive/pages/ArchiveListPage
 */

import { Database, Download, Eye, RefreshCw, Trash2 } from "lucide-react"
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
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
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
import { cn } from "@/lib/utils"
import { useDebounce } from "@/hooks/useDebounce"
import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination"
import { Skeleton } from "@/components/ui/skeleton"
import { archiveApi } from "@/systems/data_governance/template/api"
import type {
  ArchiveBatchResponse,
  ArchiveFileResponse,
  ArchiveResponse,
  PaginatedArchiveResponse,
} from "@/systems/data_governance/template/api/types"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"

/** 文件状态配置 */
const FILE_STATUS_CONFIG: Record<string, { label: string; className: string }> =
  {
    COMPLETED: {
      label: "已处理",
      className:
        "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
    },
    PROCESSING: {
      label: "处理中",
      className:
        "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
    },
    PENDING: {
      label: "待处理",
      className:
        "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
    },
    FAILED: {
      label: "处理失败",
      className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
    },
    NONE: {
      label: "无文件",
      className: "bg-muted text-muted-foreground",
    },
  }

/**
 * 档案列表页面
 */
export function ArchiveListPage() {
  const [batches, setBatches] = useState<ArchiveBatchResponse[]>([])
  const [archives, setArchives] = useState<ArchiveResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)

  // 档案类型（从 API 获取）
  const { archiveTypes } = useSystemData()

  // 筛选条件
  const [selectedBatchId, setSelectedBatchId] = useState<string>("")
  const [selectedArchiveType, setSelectedArchiveType] = useState<string>("")
  const [keyword, setKeyword] = useState("")
  const debouncedKeyword = useDebounce(keyword, 300)

  // 删除确认对话框
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)

  // 批量选择
  const [selectedArchiveIds, setSelectedArchiveIds] = useState<Set<number>>(
    new Set(),
  )
  const [batchOperating, setBatchOperating] = useState(false)

  // 详情对话框状态
  const [detailArchive, setDetailArchive] = useState<ArchiveResponse | null>(
    null,
  )
  const [archiveFiles, setArchiveFiles] = useState<ArchiveFileResponse[]>([])
  const [loadingFiles, setLoadingFiles] = useState(false)
  const [showDetailDialog, setShowDetailDialog] = useState(false)
  const [filePage, setFilePage] = useState(1)
  const [fileTotalPages, setFileTotalPages] = useState(1)
  const [fileTotal, setFileTotal] = useState(0)

  // 预览对话框状态
  const [previewFile, setPreviewFile] = useState<ArchiveFileResponse | null>(
    null,
  )
  const [showPreviewDialog, setShowPreviewDialog] = useState(false)

  // 加载档案文件列表
  const loadArchiveFiles = async (archiveId: number, page: number = 1) => {
    setLoadingFiles(true)
    try {
      const result = await archiveApi.getArchiveFiles(archiveId, page, 50)
      setArchiveFiles(result.items)
      setFilePage(result.page)
      setFileTotalPages(result.total_pages)
      setFileTotal(result.total)
    } catch (error) {
      console.error("加载档案文件失败:", error)
      toast.error("加载档案文件失败")
    } finally {
      setLoadingFiles(false)
    }
  }

  // 查看档案详情
  const handleViewDetail = async (archive: ArchiveResponse) => {
    setDetailArchive(archive)
    setShowDetailDialog(true)
    setFilePage(1)
    await loadArchiveFiles(archive.id, 1)
  }

  // 预处理档案
  const [preprocessing, setPreprocessing] = useState(false)
  const handlePreprocess = async () => {
    if (!detailArchive) return
    setPreprocessing(true)
    try {
      const result = await archiveApi.preprocessArchive(detailArchive.id)
      if (result.success) {
        toast.success(result.message)
        // 刷新文件列表
        await loadArchiveFiles(detailArchive.id, filePage)
        loadArchives(page)
      } else {
        toast.error(result.message)
      }
    } catch (error) {
      console.error("预处理失败:", error)
      toast.error("预处理失败")
    } finally {
      setPreprocessing(false)
    }
  }

  // 批量预处理
  const [batchPreprocessing, setBatchPreprocessing] = useState(false)
  const handleBatchPreprocess = async () => {
    if (selectedArchiveIds.size === 0) return
    setBatchPreprocessing(true)
    try {
      const result = await archiveApi.batchPreprocessArchives(
        Array.from(selectedArchiveIds),
      )
      if (result.success) {
        toast.success(result.message)
        setSelectedArchiveIds(new Set())
        loadArchives(page)
      } else {
        toast.error(result.message)
      }
    } catch (error) {
      console.error("批量预处理失败:", error)
      toast.error("批量预处理失败")
    } finally {
      setBatchPreprocessing(false)
    }
  }

  // 加载批次列表
  const loadBatches = useCallback(async () => {
    try {
      const response = await archiveApi.listBatches({ page_size: 100 })
      setBatches(response.items)
    } catch (error) {
      console.error("加载批次失败:", error)
    }
  }, [])

  // 加载档案列表
  const loadArchives = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const rawResponse = (await archiveApi.listArchives({
          page: pageNum,
          page_size: 20,
          batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
          archive_type: selectedArchiveType || undefined,
          business_id: keyword || undefined,
        })) as unknown as { success: boolean; data?: PaginatedArchiveResponse }
        // 响应是 WrappedPaginatedResponse 格式
        const data =
          rawResponse.success && rawResponse.data
            ? rawResponse.data
            : (rawResponse as unknown as PaginatedArchiveResponse)
        setArchives(data.items)
        setTotal(data.total)
        setPage(data.page)
        setTotalPages(data.total_pages)
      } catch (error) {
        console.error("加载档案列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [selectedBatchId, selectedArchiveType, debouncedKeyword],
  )

  // 初始化加载
  useEffect(() => {
    loadBatches()
  }, [loadBatches])

  useEffect(() => {
    loadArchives(1)
  }, [loadArchives])

  // 重置搜索
  const handleReset = () => {
    setSelectedBatchId("")
    setSelectedArchiveType("")
    setKeyword("")
    // debouncedKeyword 会自动同步
  }

  // 切换全选
  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedArchiveIds(new Set(archives.map((a) => a.id)))
    } else {
      setSelectedArchiveIds(new Set())
    }
  }

  // 切换单个选择
  const handleToggleArchive = (archiveId: number, checked: boolean) => {
    const newSet = new Set(selectedArchiveIds)
    if (checked) {
      newSet.add(archiveId)
    } else {
      newSet.delete(archiveId)
    }
    setSelectedArchiveIds(newSet)
  }

  // 批量删除
  const handleBatchDelete = async () => {
    if (selectedArchiveIds.size === 0) return
    setShowDeleteConfirm(false)
    setBatchOperating(true)
    try {
      const archiveIds = Array.from(selectedArchiveIds)
      const result = await archiveApi.batchDeleteArchives(archiveIds)
      if (result.success) {
        toast.success(`成功删除 ${result.deleted_count} 个档案`)
        setSelectedArchiveIds(new Set())
        loadArchives(page)
      } else {
        toast.error(result.message)
      }
    } catch (error) {
      console.error("批量删除失败:", error)
      toast.error("批量删除失败")
    } finally {
      setBatchOperating(false)
    }
  }

  // 批量下载
  const handleBatchDownload = async () => {
    if (selectedArchiveIds.size === 0) return
    setBatchOperating(true)
    try {
      const archiveIds = Array.from(selectedArchiveIds)
      const result = await archiveApi.batchDownloadArchives(archiveIds)

      if (!result.archives || result.archives.length === 0) {
        toast.warning("没有可下载的文件")
        return
      }

      // 为每个档案的每个文件触发下载
      let downloadedCount = 0
      for (const archive of result.archives) {
        for (const file of archive.files) {
          try {
            // 构建下载 URL
            const downloadUrl = `/api/v1/dg/archive/files/${file.file_id}/download`
            // 创建隐藏的 a 标签触发下载
            const link = document.createElement("a")
            link.href = downloadUrl
            link.download = file.file_name || `file_${file.file_id}`
            link.style.display = "none"
            document.body.appendChild(link)
            link.click()
            document.body.removeChild(link)
            downloadedCount++
            // 添加小延迟避免浏览器限制
            await new Promise((resolve) => setTimeout(resolve, 100))
          } catch (err) {
            console.error(`下载文件失败: ${file.file_name}`, err)
          }
        }
      }
      toast.success(`已开始下载 ${downloadedCount} 个文件`)
      setSelectedArchiveIds(new Set())
    } catch (error) {
      console.error("批量下载失败:", error)
      toast.error("批量下载失败")
    } finally {
      setBatchOperating(false)
    }
  }

  // 筛选区
  const filters = (
    <div className="flex flex-wrap items-center gap-2">
      <Select
        value={selectedBatchId || "all"}
        onValueChange={(v) => setSelectedBatchId(v === "all" ? "" : v)}
      >
        <SelectTrigger className="w-[180px] text-xs h-7">
          <SelectValue placeholder="档案批次..." />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部批次</SelectItem>
          {batches.map((b) => (
            <SelectItem key={b.id} value={String(b.id)}>
              {b.batch_name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select
        value={selectedArchiveType || "all"}
        onValueChange={(v) => setSelectedArchiveType(v === "all" ? "" : v)}
      >
        <SelectTrigger className="w-[160px] text-xs h-7">
          <SelectValue placeholder="档案类别..." />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部类型</SelectItem>
          {archiveTypes.map((t) => (
            <SelectItem key={t} value={t}>
              {t}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <div className="relative flex-1 min-w-[180px] max-w-[240px]">
        <Input
          placeholder="搜索业务号..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="text-xs pl-8 h-7"
        />
      </div>

      <Button
        size="sm"
        variant="default"
        onClick={() => loadArchives(1)}
        className="text-xs h-7"
      >
        查询
      </Button>
      {(selectedBatchId || selectedArchiveType || keyword) && (
        <Button
          size="sm"
          variant="ghost"
          onClick={handleReset}
          className="text-xs h-7 px-2"
        >
          重置
        </Button>
      )}

      <div className="flex-1" />

      <Badge variant="secondary" className="h-8 px-3 text-xs">
        共 {total} 份档案
      </Badge>
      {selectedArchiveIds.size > 0 && (
        <Badge
          variant="secondary"
          className="h-8 px-3 text-xs bg-blue-100 text-blue-700"
        >
          已选择 {selectedArchiveIds.size} 个
        </Badge>
      )}
      {selectedArchiveIds.size > 0 && (
        <>
          <Button
            variant="outline"
            size="sm"
            onClick={handleBatchDownload}
            disabled={batchOperating}
            className="h-8 text-xs"
          >
            <Download className="mr-1 h-4 w-4" />
            批量下载
          </Button>
          <AlertDialog
            open={showDeleteConfirm}
            onOpenChange={setShowDeleteConfirm}
          >
            <AlertDialogTrigger asChild>
              <Button
                variant="outline"
                size="sm"
                className="h-8 text-xs text-red-500 hover:text-red-600"
              >
                <Trash2 className="mr-1 h-4 w-4" />
                批量删除
              </Button>
            </AlertDialogTrigger>
            <AlertDialogContent>
              <AlertDialogHeader>
                <AlertDialogTitle>确认删除</AlertDialogTitle>
                <AlertDialogDescription>
                  确定要删除选中的 {selectedArchiveIds.size}{" "}
                  个档案吗？此操作不可撤销。
                </AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel>取消</AlertDialogCancel>
                <AlertDialogAction
                  onClick={handleBatchDelete}
                  className="bg-destructive text-white hover:bg-destructive/90"
                >
                  删除
                </AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
          <Button
            variant="outline"
            size="sm"
            onClick={handleBatchPreprocess}
            disabled={batchPreprocessing}
            className="h-8 text-xs"
          >
            {batchPreprocessing ? "处理中..." : "批量预处理"}
          </Button>
        </>
      )}
      <Button
        variant="outline"
        size="sm"
        onClick={() => loadArchives(page)}
        disabled={loading}
      >
        <RefreshCw
          className={`mr-1 h-4 w-4 ${loading ? "animate-spin" : ""}`}
        />
        刷新
      </Button>
    </div>
  )

  return (
    <DataListPage title="档案管理" filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[40px] p-3">
                  <Checkbox
                    checked={
                      archives.length > 0 &&
                      selectedArchiveIds.size === archives.length
                    }
                    onCheckedChange={handleSelectAll}
                  />
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">业务号</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  档案类型
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">批次</TableHead>
                <TableHead className="p-3 text-xs font-bold">页数</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  文件状态
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  更新时间
                </TableHead>
                <TableHead className="p-3 text-xs font-bold w-[80px]">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <>
                  {Array.from({ length: 5 }).map((_, i) => (
                    <TableRow key={i}>
                      <TableCell className="w-[40px] p-3">
                        <Skeleton className="h-4 w-4" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-24" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-20" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-16" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-12" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-16" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-20" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-8" />
                      </TableCell>
                    </TableRow>
                  ))}
                </>
              ) : archives.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="p-10">
                    <div className="flex flex-col items-center justify-center gap-2 text-muted-foreground">
                      <Database className="h-8 w-8" />
                      <div className="space-y-1 text-center">
                        <p className="text-sm font-medium text-foreground">
                          暂无档案数据
                        </p>
                        <p className="text-xs">
                          调整筛选条件后重试，或等待档案接入与预处理完成。
                        </p>
                      </div>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                archives.map((archive) => {
                  const batch = batches.find((b) => b.id === archive.batch_id)
                  const statusConfig =
                    FILE_STATUS_CONFIG[archive.file_status] ||
                    FILE_STATUS_CONFIG.NONE
                  return (
                    <TableRow
                      key={archive.id}
                      className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                    >
                      <TableCell className="w-[40px] p-3">
                        <Checkbox
                          checked={selectedArchiveIds.has(archive.id)}
                          onCheckedChange={(checked) =>
                            handleToggleArchive(archive.id, checked as boolean)
                          }
                          onClick={(e) => e.stopPropagation()}
                        />
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {archive.business_id}
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {archive.archive_type_name || archive.archive_type || "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {batch?.batch_name ?? "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {archive.page_count}页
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
                        {archive.updated_at
                          ? new Date(archive.updated_at).toLocaleDateString()
                          : "-"}
                      </TableCell>
                      <TableCell className="p-3">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleViewDetail(archive)}
                          className="h-7 px-2 text-xs"
                        >
                          <Eye className="h-4 w-4" />
                        </Button>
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
          <div className="flex items-center justify-between mt-3">
            <span className="text-sm text-muted-foreground">共 {total} 条</span>
            <Pagination>
              <PaginationContent>
                <PaginationItem>
                  <PaginationPrevious
                    onClick={() => loadArchives(page - 1)}
                    className={
                      page <= 1 ? "pointer-events-none opacity-50" : ""
                    }
                  />
                </PaginationItem>
                <PaginationItem>
                  <span className="px-3 text-sm">
                    {page} / {totalPages}
                  </span>
                </PaginationItem>
                <PaginationItem>
                  <PaginationNext
                    onClick={() => loadArchives(page + 1)}
                    className={
                      page >= totalPages ? "pointer-events-none opacity-50" : ""
                    }
                  />
                </PaginationItem>
              </PaginationContent>
            </Pagination>
          </div>
        )}
      </div>

      {/* 档案详情对话框 */}
      <Dialog open={showDetailDialog} onOpenChange={setShowDetailDialog}>
        <DialogContent className="max-w-[90vw] max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>档案详情</DialogTitle>
          </DialogHeader>
          {detailArchive && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    业务号
                  </label>
                  <p className="text-sm">{detailArchive.business_id}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    档案类型
                  </label>
                  <p className="text-sm">{detailArchive.archive_type_name || detailArchive.archive_type || "-"}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    数据来源
                  </label>
                  <p className="text-sm">{detailArchive.datasource}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    文件状态
                  </label>
                  <Badge
                    className={
                      FILE_STATUS_CONFIG[detailArchive.file_status]?.className
                    }
                  >
                    {FILE_STATUS_CONFIG[detailArchive.file_status]?.label ||
                      detailArchive.file_status}
                  </Badge>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    页数
                  </label>
                  <p className="text-sm">{detailArchive.page_count} 页</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    创建时间
                  </label>
                  <p className="text-sm">
                    {detailArchive.created_at
                      ? new Date(detailArchive.created_at).toLocaleString()
                      : "-"}
                  </p>
                </div>
              </div>

              {/* 操作按钮 */}
              <div className="flex gap-2 pt-4 border-t">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={handlePreprocess}
                  disabled={preprocessing || archiveFiles.length === 0}
                >
                  {preprocessing ? "处理中..." : "预处理"}
                </Button>
              </div>

              {/* 文件列表 */}
              <div>
                <label className="text-sm font-medium text-muted-foreground mb-2 block">
                  文件列表
                </label>
                {loadingFiles && (
                  <p className="text-sm text-muted-foreground">加载中...</p>
                )}
                {!loadingFiles && archiveFiles.length === 0 && (
                  <p className="text-sm text-muted-foreground">暂无文件</p>
                )}
                {!loadingFiles && archiveFiles.length > 0 && (
                  <>
                    <div className="border rounded-md overflow-x-auto">
                      <Table>
                        <TableHeader>
                          <TableRow>
                            <TableHead className="text-xs w-12">
                              文件名
                            </TableHead>
                            <TableHead className="text-xs w-16">类型</TableHead>
                            <TableHead className="text-xs w-12">页码</TableHead>
                            <TableHead className="text-xs w-24">
                              预处理状态
                            </TableHead>
                            <TableHead className="text-xs w-20">操作</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {archiveFiles.map((file) => (
                            <TableRow key={file.id}>
                              <TableCell
                                className="text-xs truncate max-w-[150px]"
                                title={file.file_name}
                              >
                                {file.file_name}
                              </TableCell>
                              <TableCell className="text-xs">
                                {file.file_type?.toUpperCase() || "-"}
                              </TableCell>
                              <TableCell className="text-xs">
                                {file.page_number}
                              </TableCell>
                              <TableCell className="text-xs">
                                <Badge
                                  variant="secondary"
                                  className={
                                    file.is_preprocessed
                                      ? "bg-green-100 text-green-700"
                                      : "bg-yellow-100 text-yellow-700"
                                  }
                                >
                                  {file.is_preprocessed
                                    ? "已预处理"
                                    : "未预处理"}
                                </Badge>
                              </TableCell>
                              <TableCell className="text-xs">
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  className="h-6 px-2"
                                  onClick={() => {
                                    setPreviewFile(file)
                                    setShowPreviewDialog(true)
                                  }}
                                >
                                  <Eye className="h-3 w-3" />
                                </Button>
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  className="h-6 px-2"
                                  onClick={() => {
                                    const link = document.createElement("a")
                                    link.href = `/api/v1/dg/archive/files/${file.id}/download`
                                    link.download =
                                      file.file_name || `file_${file.id}`
                                    link.click()
                                  }}
                                >
                                  <Download className="h-3 w-3" />
                                </Button>
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </div>
                    {fileTotal > 50 && (
                      <div className="flex items-center justify-between mt-2 text-xs">
                        <span className="text-muted-foreground">
                          共 {fileTotal} 个文件
                        </span>
                        <div className="flex items-center gap-1">
                          <Button
                            variant="outline"
                            size="sm"
                            className="h-6 px-2"
                            disabled={filePage <= 1}
                            onClick={() =>
                              detailArchive &&
                              loadArchiveFiles(detailArchive.id, filePage - 1)
                            }
                          >
                            上一页
                          </Button>
                          <span className="text-xs">
                            {filePage} / {fileTotalPages}
                          </span>
                          <Button
                            variant="outline"
                            size="sm"
                            className="h-6 px-2"
                            disabled={filePage >= fileTotalPages}
                            onClick={() =>
                              detailArchive &&
                              loadArchiveFiles(detailArchive.id, filePage + 1)
                            }
                          >
                            下一页
                          </Button>
                        </div>
                      </div>
                    )}
                  </>
                )}
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* 文件预览对话框 */}
      <Dialog open={showPreviewDialog} onOpenChange={setShowPreviewDialog}>
        <DialogContent className="max-w-[95vw] max-h-[95vh] overflow-hidden p-0">
          <DialogHeader className="p-4 border-b shrink-0">
            <DialogTitle className="text-sm">
              {previewFile?.file_name}
            </DialogTitle>
          </DialogHeader>
          <div className="flex-1 overflow-auto flex items-center justify-center bg-slate-100 dark:bg-slate-800">
            {previewFile &&
              (previewFile.file_type?.toLowerCase() === "pdf" ? (
                <iframe
                  src={`/api/v1/dg/archive/files/${previewFile.id}/preview`}
                  className="w-full h-full"
                  style={{ minHeight: "70vh" }}
                  title={previewFile.file_name}
                />
              ) : (
                <img
                  src={`/api/v1/dg/archive/files/${previewFile.id}/preview`}
                  alt={previewFile.file_name}
                  className="max-w-full max-h-[80vh] object-contain"
                />
              ))}
          </div>
        </DialogContent>
      </Dialog>
    </DataListPage>
  )
}
