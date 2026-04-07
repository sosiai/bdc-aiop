/**
 * 档案批次列表页面
 */

import { Archive, RefreshCw } from "lucide-react"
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
import { archiveApi } from "@/systems/data_governance/template/api"
import type { ArchiveBatchResponse } from "@/systems/data_governance/template/api/types"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"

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

  // 档案类型（从 API 获取）
  const { archiveTypes } = useSystemData()

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("")
  const [archiveTypeFilter, setArchiveTypeFilter] = useState<string>("")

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
    </DataListPage>
  )
}
