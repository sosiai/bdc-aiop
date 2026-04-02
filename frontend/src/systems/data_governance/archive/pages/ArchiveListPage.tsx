/**
 * 档案列表页面
 *
 * @module systems/data_governance/archive/pages/ArchiveListPage
 */

import { useCallback, useEffect, useState } from "react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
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
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"
import type {
  ArchiveBatchResponse,
  ArchiveResponse,
  PaginatedArchiveResponse,
} from "@/systems/data_governance/template/api/types"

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
      className:
        "bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400",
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

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
      <header className="h-12 bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-400 dark:text-slate-500 font-bold">
            业务治理
          </span>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">
            档案管理
          </span>
        </div>
      </header>

      {/* 筛选区域 */}
      <div className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 py-[15px]">
        <div className="flex items-center gap-2">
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
      </div>

      {/* 主内容区 */}
      <div className="flex-1 p-[15px] overflow-auto">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50 dark:bg-slate-700/50">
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
                    colSpan={6}
                    className="text-center p-8 text-slate-500"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : archives.length === 0 ? (
                <TableRow>
                  <TableCell
                    colSpan={6}
                    className="text-center p-8 text-slate-500"
                  >
                    暂无档案数据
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
                      className="hover:bg-slate-50 dark:hover:bg-slate-700/50 cursor-pointer"
                    >
                      <TableCell className="p-3">
                        <span className="text-sm font-medium text-slate-800 dark:text-slate-100">
                          {archive.business_id}
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                        {archive.archive_type || "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                        {batch?.batch_name ?? "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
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
                      <TableCell className="p-3 text-xs text-slate-400">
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
            <span className="text-sm text-slate-600 dark:text-slate-300">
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
    </div>
  )
}
