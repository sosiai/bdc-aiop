/**
 * OCR 模板列表页面
 *
 * @module systems/data_governance/template/pages/TemplateListPage
 */

import { useNavigate } from "@tanstack/react-router"
import { Eye, History, Pencil, Plus, Search, Trash2 } from "lucide-react"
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
import { ocrApi } from "../api/ocr-client"
import type {
  OcrTemplateDetailResponse,
  OcrTemplateResponse,
} from "../api/ocr-types"
import { systemApi } from "../api/system-client"
import { TemplateVersionHistorySheet } from "../components/TemplateVersionHistorySheet"

/** 状态徽章映射 */
const STATUS_CONFIG: Record<string, { label: string; className: string }> = {
  draft: {
    label: "草稿",
    className: "bg-muted text-muted-foreground",
  },
  official: {
    label: "正式",
    className:
      "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
  },
  deprecated: {
    label: "已废弃",
    className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
  },
}

/**
 * OCR 模板列表页面
 */
export function TemplateListPage() {
  const navigate = useNavigate()

  const [templates, setTemplates] = useState<OcrTemplateResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [archiveTypeOptions, setArchiveTypeOptions] = useState<
    Array<{ code: string; name: string }>
  >([])

  // 版本历史侧边栏状态
  const [versionHistoryOpen, setVersionHistoryOpen] = useState(false)
  const [selectedTemplate, setSelectedTemplate] =
    useState<OcrTemplateDetailResponse | null>(null)

  // 筛选条件
  const [statusFilter, setStatusFilter] = useState<string>("all")
  const [archiveTypeFilter, setArchiveTypeFilter] = useState<string>("all")
  const [keyword, setKeyword] = useState("")

  // 查看提示词弹窗状态
  const [viewPromptsOpen, setViewPromptsOpen] = useState(false)
  const [viewPromptsTemplate, setViewPromptsTemplate] =
    useState<OcrTemplateDetailResponse | null>(null)

  // 加载模板列表
  const loadTemplates = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const response = await ocrApi.listTemplates({
          page: pageNum,
          page_size: 10,
          status: statusFilter === "all" ? undefined : statusFilter,
          archive_type:
            archiveTypeFilter === "all" ? undefined : archiveTypeFilter,
        })
        if (response.success && response.data) {
          // 前端关键词筛选
          let filtered = response.data
          if (keyword.trim()) {
            const kw = keyword.toLowerCase()
            filtered = filtered.filter(
              (t) =>
                t.name.toLowerCase().includes(kw) ||
                t.description?.toLowerCase().includes(kw),
            )
          }
          setTemplates(filtered)
          setTotal(response.total)
          setPage(response.page)
          setTotalPages(response.total_pages)
        }
      } catch (error) {
        console.error("加载模板列表失败:", error)
      } finally {
        setLoading(false)
      }
    },
    [statusFilter, archiveTypeFilter, keyword],
  )

  // 筛选条件变化时重新加载
  useEffect(() => {
    loadTemplates(1)
  }, [loadTemplates])

  // 初始化档案类型选项
  useEffect(() => {
    const loadArchiveTypes = async () => {
      try {
        const response = await systemApi.listArchiveTypes({ is_active: true })
        setArchiveTypeOptions(
          response.map((item) => ({
            code: item.type_code,
            name: item.type_name,
          })),
        )
      } catch (error) {
        console.error("加载档案类型失败:", error)
      }
    }

    void loadArchiveTypes()
  }, [])

  // 删除模板
  const handleDelete = async (id: string) => {
    if (!confirm("确定要删除这个模板吗？")) return
    try {
      await ocrApi.deleteTemplate(id)
      loadTemplates(page)
    } catch (error) {
      console.error("删除模板失败:", error)
      toast.error("删除失败，请重试")
    }
  }

  // 查看版本历史
  const handleViewVersionHistory = async (
    template: OcrTemplateResponse,
    e: React.MouseEvent,
  ) => {
    e.stopPropagation()
    try {
      const detail = await ocrApi.getTemplate(template.id.toString())
      if (detail) {
        setSelectedTemplate(detail)
        setVersionHistoryOpen(true)
      }
    } catch (error) {
      console.error("加载模板详情失败:", error)
      toast.error("加载版本历史失败")
    }
  }

  // 筛选区
  const filters = (
    <div className="flex items-center gap-2">
      {/* 状态筛选 */}
      <Select value={statusFilter} onValueChange={setStatusFilter}>
        <SelectTrigger className="w-[120px] text-xs h-7">
          <SelectValue placeholder="状态" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部状态</SelectItem>
          <SelectItem value="draft">草稿</SelectItem>
          <SelectItem value="official">正式</SelectItem>
          <SelectItem value="deprecated">已废弃</SelectItem>
        </SelectContent>
      </Select>

      {/* 档案类型筛选 */}
      <Select value={archiveTypeFilter} onValueChange={setArchiveTypeFilter}>
        <SelectTrigger className="w-[180px] text-xs h-7">
          <SelectValue placeholder="档案类型" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部类型</SelectItem>
          {archiveTypeOptions.map((item) => (
            <SelectItem key={item.code} value={item.code}>
              {item.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* 关键词搜索 */}
      <div className="relative flex-1 min-w-[180px] max-w-[240px]">
        <Search className="absolute left-2 top-1.5 h-3 w-3 text-muted-foreground" />
        <Input
          placeholder="搜索模板名称..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="pl-7 text-xs h-7"
        />
      </div>

      {/* 重置按钮 */}
      {(statusFilter !== "all" || archiveTypeFilter !== "all" || keyword) && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            setStatusFilter("all")
            setArchiveTypeFilter("all")
            setKeyword("")
          }}
          className="text-xs h-7 px-2"
        >
          重置
        </Button>
      )}

      <div className="flex-1" />

      {/* 新建模板按钮 */}
      <Button
        onClick={() => navigate({ to: "/data-governance/template/new" })}
        size="sm"
        variant="default"
      >
        <Plus className="h-4 w-4 mr-1" />
        新建模板
      </Button>
    </div>
  )

  return (
    <DataListPage title="OCR工作台" filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[300px] p-3 text-xs font-bold">
                  模板名称
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  档案类型
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  档案批次
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">模型</TableHead>
                <TableHead className="p-3 text-xs font-bold">状态</TableHead>
                <TableHead className="p-3 text-xs font-bold">版本</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  更新时间
                </TableHead>
                <TableHead className="p-3 text-xs font-bold text-right">
                  操作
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
              ) : templates.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="p-0">
                    <div className="flex flex-col items-center gap-3 px-6 py-12 text-center">
                      <div className="space-y-1">
                        <p className="text-sm font-semibold text-slate-700 dark:text-slate-200">
                          还没有可用模板
                        </p>
                        <p className="text-xs text-muted-foreground">
                          从 OCR工作台 开始创建第一份 OCR
                          模板，或调整筛选条件查看已有模板。
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button
                          size="sm"
                          onClick={() =>
                            navigate({ to: "/data-governance/template/new" })
                          }
                        >
                          <Plus className="mr-1 h-4 w-4" />
                          新建模板
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() =>
                            navigate({ to: "/data-governance/template/new" })
                          }
                        >
                          进入 OCR工作台
                        </Button>
                      </div>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                templates.map((template) => {
                  const statusConfig =
                    STATUS_CONFIG[template.status] || STATUS_CONFIG.draft
                  return (
                    <TableRow
                      key={template.id}
                      className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                      onClick={() =>
                        navigate({
                          to: "/data-governance/template/$id/edit",
                          params: { id: template.id.toString() },
                        })
                      }
                    >
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {template.name}
                        </span>
                        {template.description && (
                          <p className="text-xs text-muted-foreground mt-0.5 truncate max-w-[280px]">
                            {template.description}
                          </p>
                        )}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {template.archive_type
                          ? archiveTypeOptions.find(
                              (item) => item.code === template.archive_type,
                            )?.name ?? template.archive_type
                          : ""}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {template.batch_name ?? "-"}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {template.model_name}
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
                        v{template.current_version}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {template.updated_at
                          ? new Date(template.updated_at).toLocaleDateString()
                          : "-"}
                      </TableCell>
                      <TableCell
                        className="p-3 text-right"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <div className="flex items-center justify-end gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={(e) =>
                              handleViewVersionHistory(template, e)
                            }
                            title="版本历史"
                          >
                            <History className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={async (e) => {
                              e.stopPropagation()
                              try {
                                const detail = await ocrApi.getTemplate(
                                  template.id.toString(),
                                )
                                setViewPromptsTemplate(detail)
                                setViewPromptsOpen(true)
                              } catch (err) {
                                console.error("加载模板详情失败:", err)
                                toast.error("加载模板详情失败")
                              }
                            }}
                            title="查看提示词"
                          >
                            <Eye className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() =>
                              navigate({
                                to: "/data-governance/template/$id/edit",
                                params: { id: template.id.toString() },
                              })
                            }
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 text-red-500 hover:text-red-600"
                            onClick={() => handleDelete(template.id.toString())}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </Button>
                        </div>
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
              onClick={() => loadTemplates(page - 1)}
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
              onClick={() => loadTemplates(page + 1)}
            >
              下一页
            </Button>
          </div>
        )}
      </div>

      {/* 版本历史侧边栏 */}
      {selectedTemplate && (
        <TemplateVersionHistorySheet
          open={versionHistoryOpen}
          onOpenChange={setVersionHistoryOpen}
          templateId={selectedTemplate.id.toString()}
          templateName={selectedTemplate.name}
          currentVersion={selectedTemplate.current_version}
          versions={selectedTemplate.versions}
          onRollbackSuccess={() => loadTemplates(page)}
        />
      )}

      {/* 查看提示词弹窗 */}
      <Dialog open={viewPromptsOpen} onOpenChange={setViewPromptsOpen}>
        <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="text-sm">
              {viewPromptsTemplate?.name} - 提示词内容
            </DialogTitle>
          </DialogHeader>
          {viewPromptsTemplate && (
            <div className="space-y-4">
              {viewPromptsTemplate.system_prompt && (
                <div>
                  <h4 className="text-sm font-medium mb-1">系统提示词</h4>
                  <pre className="rounded-lg border bg-slate-950 p-3 text-xs text-slate-100 whitespace-pre-wrap">
                    {viewPromptsTemplate.system_prompt}
                  </pre>
                </div>
              )}
              {viewPromptsTemplate.user_prompt && (
                <div>
                  <h4 className="text-sm font-medium mb-1">用户提示词</h4>
                  <pre className="rounded-lg border bg-slate-950 p-3 text-xs text-slate-100 whitespace-pre-wrap">
                    {viewPromptsTemplate.user_prompt}
                  </pre>
                </div>
              )}
              {!viewPromptsTemplate.system_prompt && !viewPromptsTemplate.user_prompt && (
                <p className="text-sm text-muted-foreground">暂无提示词内容</p>
              )}
            </div>
          )}
        </DialogContent>
      </Dialog>
    </DataListPage>
  )
}
