/**
 * 档案列表页面
 *
 * @module systems/data_governance/archive/pages/ArchiveListPage
 */

import { Database, Download, RefreshCw, Trash2 } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { DataListPage } from "@/components/DataListPage/DataListPage"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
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
  PaginatedArchiveResponse,
} from "@/systems/data_governance/template/api/types"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"

/** 文件状态配置 */
const FILE_STATUS_CONFIG: Record<string, { label: string; className: string }> =
  {
    ready: {
      label: "已处理",
      className:
        "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
    },
    pending: {
      label: "待处理",
      className:
        "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
    },
    failed: {
      label: "处理失败",
      className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
    },
    none: {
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

  // 批量选择
  const [selectedArchiveIds, setSelectedArchiveIds] = useState<Set<number>>(new Set())
  const [batchOperating, setBatchOperating] = useState(false)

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
    [selectedBatchId, selectedArchiveType, keyword],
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
    if (!confirm(`确定要删除选中的 ${selectedArchiveIds.size} 个档案吗？`)) return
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
      toast.success(result.message)
      // TODO: 实际触发文件下载
    } catch (error) {
      console.error("批量下载失败:", error)
      toast.error("批量下载失败")
    } finally {
      setBatchOperating(false)
    }
  }

  const actions = (
    <div className="flex items-center gap-2">
      <Badge variant="secondary" className="h-8 px-3 text-xs">
        共 {total} 份档案
      </Badge>
      {selectedArchiveIds.size > 0 && (
        <Badge variant="secondary" className="h-8 px-3 text-xs bg-blue-100 text-blue-700">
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
          <Button
            variant="outline"
            size="sm"
            onClick={handleBatchDelete}
            disabled={batchOperating}
            className="h-8 text-xs text-red-500 hover:text-red-600"
          >
            <Trash2 className="mr-1 h-4 w-4" />
            批量删除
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
    </div>
  )

  return (
    <DataListPage
      title="档案管理"
      description="统一查看业务档案、预处理状态和批次归属，支持按批次、档案类型和业务号快速定位。"
      actions={actions}
      filters={filters}
    >
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[40px] p-3">
                  <Checkbox
                    checked={archives.length > 0 && selectedArchiveIds.size === archives.length}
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
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell
                    colSpan={7}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : archives.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="p-10">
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
                    FILE_STATUS_CONFIG.none
                  return (
                    <TableRow
                      key={archive.id}
                      className="hover:bg-muted/50 cursor-pointer"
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
                        {archive.archive_type || "-"}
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
              onClick={() => loadArchives(page - 1)}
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
              onClick={() => loadArchives(page + 1)}
            >
              下一页
            </Button>
          </div>
        )}
      </div>
    </DataListPage>
  )
}
