/**
 * 档案批次列表页面
 */

import { Archive, Eye, Plus, RefreshCw, ScanLine } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { useForm } from "react-hook-form"
import { useNavigate } from "@tanstack/react-router"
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
import { Label } from "@/components/ui/label"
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
import { getBatchStatusConfig } from "@/lib/status-config"
import { archiveApi } from "@/systems/data_governance/template/api"
import type {
  ArchiveBatchResponse,
  ArchiveResponse,
  BatchStatsResponse,
} from "@/systems/data_governance/template/api/types"
import {
  type DataSourceResponse,
  systemApi,
} from "@/systems/data_governance/template/api/system-client"

const EXAMPLE_SQL = `SELECT
    bh_id as business_id,
    '1100' as datasource,
    div_id as division_id,
    biz_type as business_type,
    dyid
FROM some_table
WHERE division_id = {{division_id}}`

const DB_TYPE_OPTIONS = [
  { value: "oracle", label: "Oracle" },
  { value: "sqlserver", label: "SQL Server" },
  { value: "postgresql", label: "PostgreSQL" },
  { value: "mysql", label: "MySQL" },
]

/** 字段类型选项 */
const FIELD_TYPE_OPTIONS = [
  { value: "text", label: "文本" },
  { value: "number", label: "数字" },
  { value: "date", label: "日期" },
  { value: "datetime", label: "日期时间" },
]

interface DataSourceFormData {
  name: string
  db_type: string
  host: string
  port: string
  database_name: string
  username: string
  password_enc: string
  schema_name: string
  connection_url: string
  is_public: boolean
}

const initialDataSourceForm: DataSourceFormData = {
  name: "",
  db_type: "postgresql",
  host: "localhost",
  port: "",
  database_name: "",
  username: "",
  password_enc: "",
  schema_name: "",
  connection_url: "",
  is_public: true,
}

/** 目标别名映射 - 对应 bdc_business_source 表字段（业务类型除外） */
const TARGET_ALIASES = [
  { alias: "business_id", label: "业务ID" },
  { alias: "division_id", label: "区县ID" },
  { alias: "datasource", label: "数据源" },
]

/** 批次分类 */
const BATCH_CATEGORY_OPTIONS = [
  { value: "registered", label: "登记类业务" },
  { value: "non_registered", label: "非登记类业务" },
]

/** 导入方式 */
const IMPORT_MODE_OPTIONS = [
  { value: "sql", label: "数据源SQL导入" },
  { value: "excel", label: "Excel文件导入" },
]

interface ColumnMapping {
  sourceColumn: string
  targetAlias: string
}

interface CreateBatchFormValues {
  batch_name: string
  division_id: number
  batch_category: "registered" | "non_registered"
  import_mode: "sql" | "excel"
  // SQL导入字段
  data_source_id?: number
  table_name: string
  column_mappings: ColumnMapping[]
  where_conditions: string
  // Excel导入字段
  excel_file?: File
  // 兼容旧字段
  sql_content?: string
  query_conditions?: string
}


/**
 * 档案批次列表页面
 */
export function ArchiveBatchListPage() {
  const navigate = useNavigate()
  const [batches, setBatches] = useState<ArchiveBatchResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [total, setTotal] = useState(0)
  const [totalPages, setTotalPages] = useState(1)

  // 新建批次对话框状态
  const [showCreateDialog, setShowCreateDialog] = useState(false)
  const [creating, setCreating] = useState(false)

  // 数据源列表
  const [dataSources, setDataSources] = useState<DataSourceResponse[]>([])
  const [loadingDataSources, setLoadingDataSources] = useState(false)

  // 预览状态
  const [previewOpen, setPreviewOpen] = useState(false)
  const [previewing, setPreviewing] = useState(false)
  const [previewData, setPreviewData] = useState<{
    rows: Record<string, unknown>[]
    total_count: number
  } | null>(null)

  // 新建数据源对话框
  const [showDataSourceDialog, setShowDataSourceDialog] = useState(false)
  const [dataSourceForm, setDataSourceForm] = useState<DataSourceFormData>(
    initialDataSourceForm,
  )
  const [savingDataSource, setSavingDataSource] = useState(false)

  // 批次详情对话框状态
  const [showDetailDialog, setShowDetailDialog] = useState(false)
  const [detailBatch, setDetailBatch] = useState<ArchiveBatchResponse | null>(
    null,
  )
  const [batchArchives, setBatchArchives] = useState<ArchiveResponse[]>([])
  const [batchStats, setBatchStats] = useState<BatchStatsResponse | null>(null)
  const [loadingArchives, setLoadingArchives] = useState(false)
  const [archivesPage, setArchivesPage] = useState(1)
  const [archivesPageSize] = useState(50)
  const [archivesTotal, setArchivesTotal] = useState(0)

  // 查看批次详情
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingBatch, setDeletingBatch] =
    useState<ArchiveBatchResponse | null>(null)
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
    setBatchStats(null)
    try {
      // 获取档案列表
      const response = (await archiveApi.listArchives({
        batch_id: batch.id,
        page_size: 100,
      })) as unknown as { success: boolean; data?: { items: ArchiveResponse[] } }
      const data =
        response.success && response.data
          ? response.data
          : (response as unknown as { items: ArchiveResponse[] })
      setBatchArchives(data.items || [])

      // 获取批次统计
      const stats = await archiveApi.getBatchStats(batch.id)
      if (stats) {
        setBatchStats(stats)
      }
    } catch (error) {
      console.error("加载批次详情失败:", error)
    } finally {
      setLoadingArchives(false)
    }
  }

  // 轮询批次进度
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const pollBatchStats = useCallback(async (batchId: number) => {
    try {
      const stats = await archiveApi.getBatchStats(batchId)
      if (!stats) return
      setBatchStats(prev => {
        if (
          prev?.version === stats.version &&
          prev?.preprocessed_count === stats.preprocessed_count &&
          prev?.failed_count === stats.failed_count
        ) {
          return prev
        }
        return stats
      })
    } catch (error) {
      console.error("轮询进度失败:", error)
    }
  }, [])

  useEffect(() => {
    if (!showDetailDialog || !detailBatch) {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
      return
    }

    // 启动轮询
    pollingRef.current = setInterval(() => {
      pollBatchStats(detailBatch.id)
    }, 3000)

    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
    }
  }, [showDetailDialog, detailBatch, pollBatchStats])

  // 从数据源导入
  const [importing, setImporting] = useState(false)
  const handleImport = async () => {
    if (!detailBatch) return
    setImporting(true)
    try {
      const result = await archiveApi.importArchivesFromDatasource(
        detailBatch.id,
      )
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

  // 加载数据源列表
  const loadDataSources = useCallback(async () => {
    setLoadingDataSources(true)
    try {
      const data = await systemApi.listDataSources({ is_active: true })
      setDataSources(data)
    } catch (error) {
      console.error("加载数据源失败:", error)
    } finally {
      setLoadingDataSources(false)
    }
  }, [])

  // 打开新建批次对话框时加载数据源
  const openCreateDialog = () => {
    loadDataSources()
    setShowCreateDialog(true)
  }

  // 获取默认端口
  const getDefaultPort = (dbType: string): string => {
    switch (dbType) {
      case "oracle":
        return "1521"
      case "sqlserver":
        return "1433"
      case "postgresql":
        return "5432"
      case "mysql":
        return "3306"
      default:
        return ""
    }
  }

  // 打开新建数据源对话框
  const openDataSourceDialog = () => {
    setDataSourceForm({
      ...initialDataSourceForm,
      port: getDefaultPort(initialDataSourceForm.db_type),
    })
    setShowDataSourceDialog(true)
  }

  // 保存数据源
  const handleSaveDataSource = async () => {
    if (!dataSourceForm.name.trim()) {
      toast.error("请输入数据源名称")
      return
    }
    if (!dataSourceForm.host.trim()) {
      toast.error("请输入主机地址")
      return
    }
    if (!dataSourceForm.port.trim()) {
      toast.error("请输入端口")
      return
    }
    if (!dataSourceForm.database_name.trim()) {
      toast.error("请输入数据库名")
      return
    }

    setSavingDataSource(true)
    try {
      const payload = {
        name: dataSourceForm.name.trim(),
        db_type: dataSourceForm.db_type,
        host: dataSourceForm.host.trim(),
        port: parseInt(dataSourceForm.port, 10),
        database_name: dataSourceForm.database_name.trim(),
        username: dataSourceForm.username.trim(),
        password_enc: dataSourceForm.password_enc || undefined,
        schema_name: dataSourceForm.schema_name.trim() || null,
        connection_url: dataSourceForm.connection_url.trim() || null,
        is_public: dataSourceForm.is_public,
      }
      await systemApi.createDataSource(payload)
      toast.success("数据源创建成功")
      setShowDataSourceDialog(false)
      loadDataSources()
    } catch (error) {
      console.error("保存数据源失败:", error)
      toast.error("保存数据源失败")
    } finally {
      setSavingDataSource(false)
    }
  }

  // 预览数据
  const handlePreview = async (values: CreateBatchFormValues) => {
    if (!values.data_source_id) {
      toast.error("请先选择数据源")
      return
    }
    if (!values.table_name?.trim()) {
      toast.error("请输入表名")
      return
    }

    setPreviewing(true)
    setPreviewData(null)
    setPreviewOpen(true)
    try {
      // 生成SQL内容
      const sqlContent = generateSqlContent(values)

      const queryConditions = values.query_conditions
        ? JSON.parse(values.query_conditions)
        : undefined
      const response = await archiveApi.previewBatch({
        data_source_id: values.data_source_id,
        sql_content: sqlContent,
        division_id: values.division_id,
        query_conditions: queryConditions,
      })
      setPreviewData(response.data ?? null)
    } catch (error) {
      console.error("预览失败:", error)
      toast.error("预览失败")
    } finally {
      setPreviewing(false)
    }
  }

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("")

  // 新建批次表单
  const form = useForm<CreateBatchFormValues>({
    defaultValues: {
      batch_name: "",
      division_id: 1, // 默认区县
      batch_category: "registered",
      import_mode: "sql",
      data_source_id: undefined,
      table_name: "",
      column_mappings: [
        { sourceColumn: "", targetAlias: "business_id" },
        { sourceColumn: "", targetAlias: "division_id" },
        { sourceColumn: "", targetAlias: "datasource" },
      ],
      where_conditions: "",
      sql_content: "",
      query_conditions: "",
    },
  })

  // 生成SQL的函数
  const generateSqlContent = (values: CreateBatchFormValues): string => {
    if (!values.table_name) return ""

    // 构建SELECT子句 - 根据用户映射
    const selectClauses: string[] = values.column_mappings
      .filter((col) => col.sourceColumn.trim() !== "")
      .map((col) => `${col.sourceColumn.trim()} AS ${col.targetAlias}`)

    if (selectClauses.length === 0) return "请至少填入一列映射"

    // 构建WHERE子句 - 区县条件自动拼接
    let whereClause = `division_id = {{division_id}}`
    if (values.where_conditions.trim()) {
      whereClause += ` AND ${values.where_conditions.trim()}`
    }

    return `SELECT
    ${selectClauses.join(",\n    ")}
FROM ${values.table_name}
WHERE ${whereClause}`
  }

  // 提交新建批次
  const handleCreateBatch = async (values: CreateBatchFormValues) => {
    setCreating(true)
    try {
      if (values.import_mode === "sql") {
        // SQL导入
        const sqlContent = generateSqlContent(values)
        const queryConditions = values.query_conditions
          ? JSON.parse(values.query_conditions)
          : undefined
        await archiveApi.createBatch({
          batch_name: values.batch_name,
          division_id: values.division_id,
          batch_category: values.batch_category,
          data_source_id: values.data_source_id,
          sql_content: sqlContent,
          query_conditions: queryConditions,
        })
      } else {
        // Excel导入
        if (!values.excel_file) {
          toast.error("请选择Excel文件")
          setCreating(false)
          return
        }
        const formData = new FormData()
        formData.append("file", values.excel_file)
        formData.append("batch_name", values.batch_name)
        formData.append("division_id", String(values.division_id))
        formData.append("batch_category", values.batch_category)
        await archiveApi.uploadExcelBatch(formData)
      }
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
    [pageSize, statusFilter],
  )

  useEffect(() => {
    loadBatches(1)
  }, [loadBatches])

  const getStatusConfig = getBatchStatusConfig

  // 格式化日期
  const formatDate = (dateStr: string | undefined | null) => {
    if (!dateStr) return "-"
    return new Date(dateStr).toLocaleString("zh-CN")
  }

  const actions = (
    <div className="flex items-center gap-2">
      <Button variant="default" size="sm" onClick={openCreateDialog}>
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
    </div>
  )

  return (
    <DataListPage
      title="档案批次"
      description="从数据源导入业务数据，作为档案预处理的原始业务信息。"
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
                      处理进度
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      状态
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold">
                      创建时间
                    </TableHead>
                    <TableHead className="p-3 text-xs font-bold w-[100px]">
                      操作
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {batches.map((batch) => {
                    const statusConfig = getStatusConfig(batch.status)
                    const processedCount = batch.processed_count || 0
                    const progress =
                      batch.total_count > 0
                        ? Math.round((processedCount / batch.total_count) * 100)
                        : 0
                    return (
                      <TableRow
                        key={batch.id}
                        className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                        onClick={() => handleViewDetail(batch)}
                      >
                        <TableCell className="p-3">
                          <span className="text-sm font-medium">
                            {batch.batch_no}
                          </span>
                        </TableCell>
                        <TableCell className="p-3 text-sm">
                          {batch.batch_name}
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
                              {batch.processed_count != null ? `${processedCount}/${batch.total_count}` : '-'}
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
                        <TableCell className="p-3" onClick={(e) => e.stopPropagation()}>
                          <div className="flex items-center gap-1">
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleViewDetail(batch)}
                              className="h-7 px-2 text-xs"
                              title="批次详情"
                            >
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 px-2 text-xs text-teal-600"
                              title="查看OCR任务"
                              onClick={() =>
                                navigate({
                                  to: "/data-governance/ocr/tasks",
                                  search: (prev: Record<string, unknown>) => ({ ...prev, batch_id: batch.id }),
                                })
                              }
                            >
                              <ScanLine className="h-4 w-4" />
                            </Button>
                          </div>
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
        <DialogContent className="sm:max-w-[700px] max-h-[85vh] overflow-y-auto">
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

              {/* 批次分类 */}
              <FormField
                control={form.control}
                name="batch_category"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>业务分类</FormLabel>
                    <Select value={field.value} onValueChange={field.onChange}>
                      <SelectTrigger>
                        <SelectValue placeholder="请选择业务分类" />
                      </SelectTrigger>
                      <SelectContent>
                        {BATCH_CATEGORY_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            {opt.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />

              {/* 导入方式 */}
              <FormField
                control={form.control}
                name="import_mode"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>数据获取方式</FormLabel>
                    <Select value={field.value} onValueChange={field.onChange}>
                      <SelectTrigger>
                        <SelectValue placeholder="请选择导入方式" />
                      </SelectTrigger>
                      <SelectContent>
                        {IMPORT_MODE_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            {opt.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />

              {/* SQL导入模式 - 数据源下拉 */}
              {form.watch("import_mode") === "sql" && (
                <>
                  <FormField
                    control={form.control}
                    name="data_source_id"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>数据源</FormLabel>
                        <div className="flex gap-2">
                          <Select
                            value={field.value ? String(field.value) : ""}
                            onValueChange={(v) => field.onChange(Number(v))}
                          >
                            <SelectTrigger className="flex-1">
                              <SelectValue placeholder="请选择数据源" />
                            </SelectTrigger>
                            <SelectContent>
                              {loadingDataSources ? (
                                <SelectItem value="loading" disabled>
                                  加载中...
                                </SelectItem>
                              ) : dataSources.length === 0 ? (
                                <SelectItem value="empty" disabled>
                                  暂无数据源
                                </SelectItem>
                              ) : (
                                dataSources.map((ds) => (
                                  <SelectItem key={ds.id} value={String(ds.id)}>
                                    {ds.name} ({ds.host})
                                  </SelectItem>
                                ))
                              )}
                            </SelectContent>
                          </Select>
                          <Button
                            type="button"
                            variant="outline"
                            size="sm"
                            onClick={openDataSourceDialog}
                          >
                            <Plus className="h-4 w-4 mr-1" />
                            新建
                          </Button>
                        </div>
                        {dataSources.length === 0 && (
                          <p className="text-xs text-muted-foreground mt-1">
                            暂无可用数据源，请点击"新建"创建数据源
                          </p>
                        )}
                        <FormMessage />
                      </FormItem>
                    )}
                  />

                  {/* 表名 */}
                  <FormField
                    control={form.control}
                    name="table_name"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>
                          表名 <span className="text-red-500">*</span>
                        </FormLabel>
                        <FormControl>
                          <Input
                            placeholder="如: HD_TTDIGITALSCANIMG.DSIMAGE101 或 V_SALES_CONTRACT"
                            {...field}
                          />
                        </FormControl>
                        <p className="text-xs text-muted-foreground mt-1">
                          输入查询的表名或视图名
                        </p>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                </>
              )}

              {/* Excel导入模式 - 文件上传 */}
              {form.watch("import_mode") === "excel" && (
                <FormField
                  control={form.control}
                  name="excel_file"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>
                        Excel文件 <span className="text-red-500">*</span>
                      </FormLabel>
                      <FormControl>
                        <Input
                          type="file"
                          accept=".xlsx,.xls"
                          onChange={(e) => {
                            const file = e.target.files?.[0]
                            field.onChange(file)
                          }}
                          className="file:mr-4 file:py-1 file:px-3 file:rounded file:border file:text-xs"
                        />
                      </FormControl>
                      <p className="text-xs text-muted-foreground mt-1">
                        上传Excel文件，文件格式要求：business_id, business_type,
                        datasource 列
                      </p>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              )}

              {/* SQL导入模式 - 列映射 */}
              {form.watch("import_mode") === "sql" && (
                <>
                  {/* 列映射 - 源列名对应目标别名 */}
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <Label>
                        列映射 <span className="text-red-500">*</span>
                      </Label>
                      <span className="text-xs text-muted-foreground">
                        源表列名 → 目标字段
                      </span>
                    </div>
                    <div className="border rounded-md p-3 space-y-2">
                      {TARGET_ALIASES.map((target) => {
                        const mapping = form
                          .watch("column_mappings")
                          .find((m) => m.targetAlias === target.alias)
                        return (
                          <div
                            key={target.alias}
                            className="flex items-center gap-2"
                          >
                            <span className="text-xs text-muted-foreground w-[80px] shrink-0">
                              {target.label}
                            </span>
                            <span className="text-xs text-muted-foreground">
                              =
                            </span>
                            <Input
                              placeholder={`源表列名`}
                              value={mapping?.sourceColumn || ""}
                              onChange={(e) => {
                                const current =
                                  form.getValues("column_mappings")
                                const updated = current.map((m) =>
                                  m.targetAlias === target.alias
                                    ? { ...m, sourceColumn: e.target.value }
                                    : m,
                                )
                                form.setValue("column_mappings", updated)
                              }}
                              className="flex-1 text-xs h-8"
                            />
                          </div>
                        )
                      })}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      输入源表中的实际列名，系统会自动映射到目标字段
                    </p>
                  </div>

                  {/* WHERE条件 */}
                  <FormField
                    control={form.control}
                    name="where_conditions"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>查询条件（可选）</FormLabel>
                        <FormControl>
                          <Input
                            placeholder="如: status = '有效' AND biz_year = 2024"
                            {...field}
                          />
                        </FormControl>
                        <p className="text-xs text-muted-foreground mt-1">
                          系统会自动拼接 division_id 条件，其他条件请在此输入
                        </p>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                </>
              )}

              {/* SQL预览 - 仅SQL模式显示 */}
              {form.watch("import_mode") === "sql" && (
                <div className="space-y-2">
                  <Label>SQL预览</Label>
                  <div className="p-3 bg-muted rounded-md text-xs font-mono whitespace-pre-wrap">
                    {form.watch("table_name") &&
                    form
                      .getValues("column_mappings")
                      .some((m) => m.sourceColumn.trim() !== "")
                      ? generateSqlContent(form.getValues())
                      : "请输入表名和列映射后查看SQL预览"}
                  </div>
                </div>
              )}

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setShowCreateDialog(false)}
                >
                  取消
                </Button>
                {form.watch("import_mode") === "sql" && (
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={form.handleSubmit(handlePreview)}
                    disabled={previewing}
                  >
                    {previewing ? "预览中..." : "预览"}
                  </Button>
                )}
                <Button type="submit" disabled={creating}>
                  {creating ? "创建中..." : "创建"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>

      {/* 预览对话框 */}
      <Dialog open={previewOpen} onOpenChange={setPreviewOpen}>
        <DialogContent className="sm:max-w-[700px] max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>预览数据</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            {previewing ? (
              <div className="flex items-center justify-center py-8">
                <div className="text-muted-foreground">预览加载中...</div>
              </div>
            ) : previewData ? (
              <>
                <div className="text-sm text-muted-foreground">
                  共找到{" "}
                  <span className="font-medium">{previewData.total_count}</span>{" "}
                  条数据
                </div>
                <div className="border rounded-md overflow-auto max-h-[400px]">
                  <Table>
                    <TableHeader>
                      <TableRow className="bg-muted/50">
                        {previewData.rows.length > 0 &&
                          Object.keys(previewData.rows[0]).map((key) => (
                            <TableHead key={key} className="text-xs font-bold">
                              {key}
                            </TableHead>
                          ))}
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {previewData.rows.map((row, idx) => (
                        <TableRow key={idx}>
                          {Object.values(row).map((val, vidx) => (
                            <TableCell key={vidx} className="text-xs">
                              {String(val ?? "-")}
                            </TableCell>
                          ))}
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              </>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                暂无预览数据
              </div>
            )}
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setPreviewOpen(false)}>
              关闭
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* 新建数据源对话框 */}
      <Dialog
        open={showDataSourceDialog}
        onOpenChange={setShowDataSourceDialog}
      >
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>新建数据源</DialogTitle>
          </DialogHeader>
          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            {/* 数据源名称 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_name" className="text-right text-xs">
                名称 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="ds_name"
                value={dataSourceForm.name}
                onChange={(e) =>
                  setDataSourceForm({ ...dataSourceForm, name: e.target.value })
                }
                placeholder="如: 海淀区Oracle数据源"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 数据库类型 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_type" className="text-right text-xs">
                数据库类型
              </Label>
              <Select
                value={dataSourceForm.db_type}
                onValueChange={(v) => {
                  setDataSourceForm({
                    ...dataSourceForm,
                    db_type: v,
                    port: getDefaultPort(v),
                  })
                }}
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {DB_TYPE_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 主机地址 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_host" className="text-right text-xs">
                主机地址 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="ds_host"
                value={dataSourceForm.host}
                onChange={(e) =>
                  setDataSourceForm({ ...dataSourceForm, host: e.target.value })
                }
                placeholder="如: 192.168.1.100"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 端口 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_port" className="text-right text-xs">
                端口 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="ds_port"
                value={dataSourceForm.port}
                onChange={(e) =>
                  setDataSourceForm({ ...dataSourceForm, port: e.target.value })
                }
                placeholder="如: 5432"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 数据库名 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_db" className="text-right text-xs">
                数据库名 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="ds_db"
                value={dataSourceForm.database_name}
                onChange={(e) =>
                  setDataSourceForm({
                    ...dataSourceForm,
                    database_name: e.target.value,
                  })
                }
                placeholder="如: bdc_archive"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* Schema */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_schema" className="text-right text-xs">
                Schema
              </Label>
              <Input
                id="ds_schema"
                value={dataSourceForm.schema_name}
                onChange={(e) =>
                  setDataSourceForm({
                    ...dataSourceForm,
                    schema_name: e.target.value,
                  })
                }
                placeholder="如: public"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 用户名 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_user" className="text-right text-xs">
                用户名
              </Label>
              <Input
                id="ds_user"
                value={dataSourceForm.username}
                onChange={(e) =>
                  setDataSourceForm({
                    ...dataSourceForm,
                    username: e.target.value,
                  })
                }
                placeholder="数据库用户名"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 密码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="ds_pass" className="text-right text-xs">
                密码
              </Label>
              <Input
                id="ds_pass"
                type="password"
                value={dataSourceForm.password_enc}
                onChange={(e) =>
                  setDataSourceForm({
                    ...dataSourceForm,
                    password_enc: e.target.value,
                  })
                }
                placeholder="数据库密码"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 是否公开 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label className="text-right text-xs">公开</Label>
              <div className="col-span-3 flex items-center gap-2">
                <Select
                  value={dataSourceForm.is_public ? "true" : "false"}
                  onValueChange={(v) =>
                    setDataSourceForm({
                      ...dataSourceForm,
                      is_public: v === "true",
                    })
                  }
                >
                  <SelectTrigger className="text-xs h-8 w-[120px]">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="true">是（全局共享）</SelectItem>
                    <SelectItem value="false">否（私有）</SelectItem>
                  </SelectContent>
                </Select>
                <span className="text-xs text-muted-foreground">
                  公开后所有区县可用
                </span>
              </div>
            </div>
          </div>

          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setShowDataSourceDialog(false)}
              className="text-xs h-8"
            >
              取消
            </Button>
            <Button
              onClick={handleSaveDataSource}
              disabled={savingDataSource}
              className="text-xs h-8"
            >
              {savingDataSource ? "保存中..." : "保存"}
            </Button>
          </DialogFooter>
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
                    业务分类
                  </label>
                  <p className="text-sm">
                    {(detailBatch as unknown as { batch_category?: string })
                      .batch_category === "registered"
                      ? "登记类业务"
                      : (detailBatch as unknown as { batch_category?: string })
                            .batch_category === "non_registered"
                        ? "非登记类业务"
                        : detailBatch.source_type || "-"}
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    数据获取方式
                  </label>
                  <p className="text-sm">
                    {(detailBatch as unknown as { source_type?: string })
                      .source_type === "non_registered"
                      ? "Excel文件导入"
                      : "数据源SQL导入"}
                  </p>
                </div>
                {(detailBatch as unknown as { source_type?: string })
                  .source_type !== "non_registered" &&
                  detailBatch.data_source_id && (
                    <div>
                      <label className="text-sm font-medium text-muted-foreground">
                        数据源ID
                      </label>
                      <p className="text-sm">{detailBatch.data_source_id}</p>
                    </div>
                  )}
                {(detailBatch as unknown as { source_type?: string })
                  .source_type === "non_registered" && (
                  <div>
                    <label className="text-sm font-medium text-muted-foreground">
                      文件路径
                    </label>
                    <p
                      className="text-sm truncate"
                      title={
                        (detailBatch as unknown as { file_path?: string })
                          .file_path
                      }
                    >
                      {(detailBatch as unknown as { file_path?: string })
                        .file_path || "-"}
                    </p>
                  </div>
                )}
                {(detailBatch as unknown as { sql_content?: string })
                  .sql_content && (
                  <div className="col-span-2">
                    <label className="text-sm font-medium text-muted-foreground">
                      SQL内容
                    </label>
                    <pre className="mt-1 p-2 bg-muted rounded text-xs overflow-auto max-h-32">
                      {
                        (detailBatch as unknown as { sql_content?: string })
                          .sql_content
                      }
                    </pre>
                  </div>
                )}
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    总数/已完成
                  </label>
                  <p className="text-sm">
                    {batchStats?.file_count ?? detailBatch.total_count} /{" "}
                    {batchStats?.preprocessed_count ?? 0}
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">
                    状态
                  </label>
                  <div className="flex items-center gap-2 mt-1">
                    <Badge
                      className={getStatusConfig(detailBatch.status).className}
                    >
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

              {/* 档案统计概览 */}
              <div className="pt-4 border-t">
                <label className="text-sm font-medium text-muted-foreground mb-3 block">
                  档案统计概览
                </label>
                {loadingArchives ? (
                  <p className="text-sm text-muted-foreground">加载中...</p>
                ) : batchStats ? (
                  <div className="grid grid-cols-4 gap-4">
                    {/* 文件总数 */}
                    <div className="border rounded-lg p-4 bg-muted/30">
                      <div className="text-2xl font-bold text-primary">
                        {batchStats.file_count || 0}
                      </div>
                      <div className="text-xs text-muted-foreground mt-1">
                        文件总数
                      </div>
                      <div className="text-xs text-muted-foreground mt-2">
                        已预处理: {batchStats.preprocessed_count || 0}
                      </div>
                    </div>

                    {/* 待处理文件数 */}
                    <div className="border rounded-lg p-4 bg-muted/30">
                      <div className="text-2xl font-bold text-orange-600">
                        {batchStats.pending_count || 0}
                      </div>
                      <div className="text-xs text-muted-foreground mt-1">
                        待处理文件
                      </div>
                      <div className="text-xs text-muted-foreground mt-2">
                        {batchStats.file_count > 0
                          ? `${Math.round((batchStats.pending_count / batchStats.file_count) * 100)}%`
                          : "0%"} 待处理率
                      </div>
                    </div>

                    {/* 预处理进度 */}
                    <div className="border rounded-lg p-4 bg-muted/30">
                      <div className="flex items-center justify-between">
                        <span className="text-sm">预处理进度</span>
                        <span className="text-xs text-muted-foreground">
                          {batchStats.file_count > 0
                            ? Math.round(
                                (batchStats.preprocessed_count / batchStats.file_count) *
                                  100,
                              )
                            : 0}
                          %
                        </span>
                      </div>
                      <div className="mt-2 h-2 bg-background rounded-full overflow-hidden">
                        <div
                          className="h-full bg-primary transition-all"
                          style={{
                            width: `${
                              batchStats.file_count > 0
                                ? (batchStats.preprocessed_count / batchStats.file_count) *
                                  100
                                : 0
                            }%`,
                          }}
                        />
                      </div>
                      <div className="flex justify-between text-xs text-muted-foreground mt-2">
                        <span>待处理: {batchStats.pending_count || 0}</span>
                        <span>
                          已完成: {batchStats.preprocessed_count || 0}
                        </span>
                      </div>
                    </div>

                    {/* 档案统计 */}
                    <div className="border rounded-lg p-4 bg-muted/30">
                      <div className="text-sm font-medium mb-2">
                        档案统计
                      </div>
                      <div className="space-y-1 text-xs">
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">
                            业务来源
                          </span>
                          <span className="font-medium">
                            {batchStats.business_count || 0}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">
                            预处理失败
                          </span>
                          <span className="font-medium text-red-600">
                            {batchStats.failed_count || 0}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">
                            无档案文件
                          </span>
                          <span className="font-medium text-orange-600">
                            {batchStats.no_file_count || 0}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ) : (
                  <p className="text-sm text-muted-foreground">
                    统计信息加载失败
                  </p>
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
              <span className="font-medium">{deletingBatch?.batch_name}</span>"
              吗？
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
