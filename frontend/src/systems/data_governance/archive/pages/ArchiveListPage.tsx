/**
 * 档案管理列表页面
 * 展示 bdc_business_source 业务维度数据，点击查看档案详情
 *
 * @module systems/data_governance/archive/pages/ArchiveListPage
 */

import {
  ChevronDown,
  ChevronRight,
  Database,
  Download,
  FileText,
  Loader2,
  Maximize2,
  Minus,
  Plus,
  RefreshCw,
  RotateCw,
  Search,
} from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { DataListPage } from "@/components/DataListPage/DataListPage"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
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
import {
  getFileStatusConfig,
  getPreprocessFlagConfig,
} from "@/lib/status-config"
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
  BusinessSourceResponse,
  PaginatedArchiveResponse,
} from "@/systems/data_governance/template/api/types"
import { useSystemData } from "@/systems/data_governance/template/hooks/useSystemData"

/** 详情左侧面板：按档案类型分组的文件 */
interface ArchiveTypeGroup {
  typeCode: string
  typeName: string
  files: ArchiveFileResponse[]
  archiveId: number
  /** 档案级预处理状态（Archive.file_status） */
  fileStatus: string
  /** 预处理失败原因 */
  preprocessFailReason?: string
}

/** 缩放级别 */
const ZOOM_LEVELS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3]

/**
 * 档案管理列表页面
 */
export function ArchiveListPage() {
  const [batches, setBatches] = useState<ArchiveBatchResponse[]>([])
  const [businessSources, setBusinessSources] = useState<
    BusinessSourceResponse[]
  >([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)

  // 档案类型映射
  const { archiveTypeCodeToName } = useSystemData()

  // 筛选条件
  const [selectedBatchId, setSelectedBatchId] = useState<string>("")
  const [keyword, setKeyword] = useState("")
  const debouncedKeyword = useDebounce(keyword, 300)

  // 详情对话框状态（左右分栏）
  const [detailBusinessId, setDetailBusinessId] = useState<string | null>(null)
  const [archiveTypeGroups, setArchiveTypeGroups] = useState<
    ArchiveTypeGroup[]
  >([])
  const [selectedFile, setSelectedFile] = useState<ArchiveFileResponse | null>(
    null,
  )
  const [collapsedTypes, setCollapsedTypes] = useState<Set<string>>(new Set())
  const [detailLoading, setDetailLoading] = useState(false)
  const [showDetailDialog, setShowDetailDialog] = useState(false)

  // 图片预览状态
  const [zoom, setZoom] = useState(1)
  const [rotation, setRotation] = useState(0)

  // 查看档案详情：加载同一业务号下所有档案类型的文件
  const handleViewDetail = async (source: BusinessSourceResponse) => {
    setDetailBusinessId(source.business_id)
    setShowDetailDialog(true)
    setDetailLoading(true)
    setSelectedFile(null)
    setArchiveTypeGroups([])
    setCollapsedTypes(new Set())
    setZoom(1)
    setRotation(0)

    try {
      // 获取同一 business_id 的所有档案
      const rawResponse = (await archiveApi.listArchives({
        business_id: source.business_id,
        page_size: 100,
      })) as unknown as {
        success: boolean
        data?: PaginatedArchiveResponse
      }
      const businessArchives =
        rawResponse.success && rawResponse.data
          ? rawResponse.data.items
          : ((rawResponse as unknown as PaginatedArchiveResponse).items ?? [])

      // 并行加载每个档案的文件
      const fileResults = await Promise.all(
        businessArchives.map(async (a) => {
          try {
            const result = await archiveApi.getArchiveFiles(a.id, 1, 200)
            return { archive: a, files: result.items }
          } catch {
            return { archive: a, files: [] }
          }
        }),
      )

      // 按档案类型分组
      const groups: ArchiveTypeGroup[] = []
      for (const { archive: a, files } of fileResults) {
        const typeName =
          a.archive_type_name ||
          archiveTypeCodeToName[a.archive_type] ||
          a.archive_type
        groups.push({
          typeCode: a.archive_type,
          typeName,
          files,
          archiveId: a.id,
          fileStatus: a.file_status,
          preprocessFailReason: a.preprocess_fail_reason,
        })
      }

      setArchiveTypeGroups(groups)
      // 默认选中第一个文件
      if (groups.length > 0 && groups[0].files.length > 0) {
        setSelectedFile(groups[0].files[0])
      }
    } catch (error) {
      console.error("加载档案详情失败:", error)
      toast.error("加载档案详情失败")
    } finally {
      setDetailLoading(false)
    }
  }

  // 切换类型分组折叠
  const toggleCollapse = (typeCode: string) => {
    setCollapsedTypes((prev) => {
      const next = new Set(prev)
      if (next.has(typeCode)) {
        next.delete(typeCode)
      } else {
        next.add(typeCode)
      }
      return next
    })
  }

  // 缩放控制
  const handleZoomIn = () => {
    setZoom((prev) => {
      const nextLevel = ZOOM_LEVELS.find((z) => z > prev + 0.01)
      return nextLevel ?? prev
    })
  }
  const handleZoomOut = () => {
    setZoom((prev) => {
      const prevLevel = [...ZOOM_LEVELS].reverse().find((z) => z < prev - 0.01)
      return prevLevel ?? prev
    })
  }
  const handleZoomReset = () => {
    setZoom(1)
    setRotation(0)
  }
  const handleRotate = () => {
    setRotation((prev) => (prev + 90) % 360)
  }
  const handleFitWindow = () => {
    setZoom(1)
    setRotation(0)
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

  // 加载业务来源列表
  const loadBusinessSources = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const response = await archiveApi.listBusinessSources({
          page: pageNum,
          page_size: 20,
          batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
          business_id: keyword || undefined,
        })
        setBusinessSources(response.items)
        setTotal(response.total)
        setPage(response.page)
        setTotalPages(response.total_pages)
      } catch (error) {
        console.error("加载业务来源列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [selectedBatchId, debouncedKeyword],
  )

  // 初始化加载
  useEffect(() => {
    loadBatches()
  }, [loadBatches])

  useEffect(() => {
    loadBusinessSources(1)
  }, [loadBusinessSources])

  // 重置搜索
  const handleReset = () => {
    setSelectedBatchId("")
    setKeyword("")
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

      <div className="relative flex-1 min-w-[180px] max-w-[240px]">
        <Search className="absolute left-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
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
        onClick={() => loadBusinessSources(1)}
        className="text-xs h-7"
      >
        查询
      </Button>
      {(selectedBatchId || keyword) && (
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
        共 {total} 条记录
      </Badge>
      <Button
        variant="outline"
        size="sm"
        onClick={() => loadBusinessSources(page)}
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
                <TableHead className="p-3 text-xs font-bold">
                  档案批次
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">业务号</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  业务类别
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  房屋序号
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  数据来源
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
              {loading ? (
                <>
                  {Array.from({ length: 5 }).map((_, i) => (
                    <TableRow key={i}>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-16" />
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
                        <Skeleton className="h-4 w-20" />
                      </TableCell>
                      <TableCell className="p-3">
                        <Skeleton className="h-4 w-8" />
                      </TableCell>
                    </TableRow>
                  ))}
                </>
              ) : businessSources.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="p-10">
                    <div className="flex flex-col items-center justify-center gap-2 text-muted-foreground">
                      <Database className="h-8 w-8" />
                      <div className="space-y-1 text-center">
                        <p className="text-sm font-medium text-foreground">
                          暂无数据
                        </p>
                        <p className="text-xs">
                          调整筛选条件后重试，或等待数据导入完成。
                        </p>
                      </div>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                businessSources.map((source) => {
                  const batch = batches.find((b) => b.id === source.batch_id)
                  return (
                    <TableRow
                      key={source.id}
                      className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                      onClick={() => handleViewDetail(source)}
                    >
                      <TableCell className="p-3 text-xs">
                        {source.batch_no || batch?.batch_name || "-"}
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {source.business_id}
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-xs">
                        {source.main_type_name || source.business_type || "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {source.dyid || "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs">
                        <Badge variant="outline">{source.datasource}</Badge>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {source.created_at
                          ? new Date(source.created_at).toLocaleString()
                          : "-"}
                      </TableCell>
                      <TableCell
                        className="p-3"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleViewDetail(source)}
                          className="h-7 px-2 text-xs"
                        >
                          查看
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
                    onClick={() => loadBusinessSources(page - 1)}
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
                    onClick={() => loadBusinessSources(page + 1)}
                    className={
                      page >= totalPages
                        ? "pointer-events-none opacity-50"
                        : ""
                    }
                  />
                </PaginationItem>
              </PaginationContent>
            </Pagination>
          </div>
        )}
      </div>

      {/* 档案详情对话框 — 左右分栏 */}
      <Dialog open={showDetailDialog} onOpenChange={setShowDetailDialog}>
        <DialogContent className="h-[90vh] p-0 flex flex-col overflow-hidden" style={{ width: '1372px', maxWidth: '98vw' }}>
          <DialogHeader className="px-6 pt-4 pb-3 border-b shrink-0">
            <DialogTitle>档案详情 — {detailBusinessId}</DialogTitle>
          </DialogHeader>

          <div className="flex flex-1 overflow-hidden">
            {/* 左侧：按档案类型分组的文件树 */}
            <div className="w-[360px] shrink-0 border-r overflow-y-auto bg-muted/30">
              {detailLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="h-5 w-5 animate-spin text-muted-foreground" />
                  <span className="ml-2 text-sm text-muted-foreground">
                    加载中...
                  </span>
                </div>
              ) : archiveTypeGroups.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
                  <FileText className="h-8 w-8 mb-2" />
                  <p className="text-sm">暂无文件</p>
                </div>
              ) : (
                <div className="py-2">
                  {archiveTypeGroups.map((group) => {
                    const isCollapsed = collapsedTypes.has(
                      `${group.archiveId}-${group.typeCode}`,
                    )
                    const fileStatusConfig = getFileStatusConfig(
                      group.fileStatus,
                    )
                    const preprocessedCount = group.files.filter(
                      (f) => f.is_preprocessed,
                    ).length
                    return (
                      <div key={`${group.archiveId}-${group.typeCode}`}>
                        {/* 类型分组标题 */}
                        <button
                          type="button"
                          className="w-full flex items-center gap-1 px-3 py-2 text-sm font-medium hover:bg-accent/50 transition-colors"
                          onClick={() =>
                            toggleCollapse(
                              `${group.archiveId}-${group.typeCode}`,
                            )
                          }
                        >
                          {isCollapsed ? (
                            <ChevronRight className="h-4 w-4 shrink-0" />
                          ) : (
                            <ChevronDown className="h-4 w-4 shrink-0" />
                          )}
                          <span className="truncate min-w-0 flex-1 text-left">
                            {group.typeName}
                          </span>
                          <Badge
                            variant="secondary"
                            className={cn(
                              "shrink-0 text-[10px] h-4 px-1.5",
                              fileStatusConfig.className,
                            )}
                            title={
                              group.preprocessFailReason ??
                              fileStatusConfig.label
                            }
                          >
                            {fileStatusConfig.label}
                          </Badge>
                          <Badge
                            variant="secondary"
                            className="shrink-0 text-[10px] h-4 px-1.5"
                            title="已预处理 / 文件总数"
                          >
                            {preprocessedCount}/{group.files.length}
                          </Badge>
                        </button>
                        {/* 文件列表 */}
                        {!isCollapsed && (
                          <div className="pb-1">
                            {group.files.map((file) => {
                              const isSelected = selectedFile?.id === file.id
                              return (
                                <button
                                  type="button"
                                  key={file.id}
                                  className={cn(
                                    "w-full flex items-center gap-2 pl-8 pr-3 py-1.5 text-xs text-left hover:bg-accent/50 transition-colors",
                                    isSelected &&
                                      "bg-teal-50 dark:bg-teal-900/20 text-teal-800 dark:text-teal-200 font-medium",
                                  )}
                                  onClick={() => {
                                    setSelectedFile(file)
                                    setZoom(1)
                                    setRotation(0)
                                  }}
                                >
                                  <span
                                    className={cn(
                                      "h-1.5 w-1.5 shrink-0 rounded-full",
                                      getPreprocessFlagConfig(
                                        file.is_preprocessed,
                                      ).className,
                                    )}
                                    title={
                                      getPreprocessFlagConfig(
                                        file.is_preprocessed,
                                      ).label
                                    }
                                  />
                                  <FileText className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
                                  <span className="truncate flex-1">
                                    {file.file_name}
                                  </span>
                                  {file.page_number != null && (
                                    <span className="shrink-0 text-muted-foreground text-[10px]">
                                      P{file.page_number}
                                    </span>
                                  )}
                                </button>
                              )
                            })}
                            {group.files.length === 0 && (
                              <div className="pl-8 pr-3 py-2 text-xs text-muted-foreground">
                                无文件
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    )
                  })}
                </div>
              )}
            </div>

            {/* 右侧：文件预览 */}
            <div className="flex-1 flex flex-col overflow-hidden bg-slate-50 dark:bg-slate-900">
              {/* 预览工具栏 */}
              {selectedFile && (
                <div className="flex items-center justify-between px-4 py-2 border-b bg-background/50">
                  <span className="text-xs text-muted-foreground truncate max-w-[200px]">
                    {selectedFile.file_name}
                  </span>
                  <div className="flex items-center gap-1">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleZoomOut}
                      disabled={zoom <= ZOOM_LEVELS[0]}
                      className="h-7 w-7 p-0"
                      title="缩小"
                    >
                      <Minus className="h-4 w-4" />
                    </Button>
                    <span className="text-xs w-12 text-center">
                      {Math.round(zoom * 100)}%
                    </span>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleZoomIn}
                      disabled={zoom >= ZOOM_LEVELS[ZOOM_LEVELS.length - 1]}
                      className="h-7 w-7 p-0"
                      title="放大"
                    >
                      <Plus className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleZoomReset}
                      className="h-7 px-2 text-xs"
                      title="重置缩放和旋转"
                    >
                      1:1
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleRotate}
                      className="h-7 w-7 p-0"
                      title="旋转 90°"
                    >
                      <RotateCw className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleFitWindow}
                      className="h-7 w-7 p-0"
                      title="适应窗口"
                    >
                      <Maximize2 className="h-4 w-4" />
                    </Button>
                    <div className="w-px h-4 bg-border mx-1" />
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        if (!selectedFile) return
                        const link = document.createElement("a")
                        link.href = `/api/v1/dg/archive/files/${selectedFile.id}/download`
                        link.download =
                          selectedFile.file_name || `file_${selectedFile.id}`
                        link.click()
                      }}
                      className="h-7 px-2 text-xs"
                      title="下载"
                    >
                      <Download className="h-4 w-4 mr-1" />
                      下载
                    </Button>
                  </div>
                </div>
              )}

              {/* 图片/文件预览区域 */}
              <div className="flex-1 overflow-auto p-4">
                <div className="min-h-full min-w-full flex items-center justify-center">
                {!selectedFile ? (
                  <div className="flex flex-col items-center justify-center text-muted-foreground">
                    <FileText className="h-12 w-12 mb-3 opacity-30" />
                    <p className="text-sm">选择左侧文件预览</p>
                  </div>
                ) : selectedFile.file_type?.toLowerCase() === "pdf" ? (
                  <iframe
                    key={selectedFile.id}
                    src={`/api/v1/dg/archive/files/${selectedFile.id}/preview`}
                    className="w-full h-full"
                    title={selectedFile.file_name}
                  />
                ) : (
                  <img
                    key={selectedFile.id}
                    src={`/api/v1/dg/archive/files/${selectedFile.id}/preview`}
                    alt={selectedFile.file_name}
                    className="max-w-none transition-transform"
                    style={{
                      transform: `scale(${zoom}) rotate(${rotation}deg)`,
                      transformOrigin: "center center",
                    }}
                  />
                )}
                </div>
              </div>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </DataListPage>
  )
}
