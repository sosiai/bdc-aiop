/**
 * OCR 审阅工作台 — 三列布局：档案树 | 图像预览 | 字段核验
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import {
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  FileText,
  Maximize2,
  RotateCw,
  Send,
  XCircle,
  ZoomIn,
  ZoomOut,
} from "lucide-react"
import { useCallback, useEffect, useMemo, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Textarea } from "@/components/ui/textarea"
import { cn } from "@/lib/utils"
import { useDistrictStore } from "@/hooks/useDistrictStore"
import { usePageTitle } from "@/routes/_layout"
import { ocrApi } from "@/systems/data_governance/template/api/ocr-client"
import type {
  ReviewWorkbenchBatchUpdateRequest,
  ReviewWorkbenchBusinessResponse,
  ReviewWorkbenchFieldResponse,
} from "@/systems/data_governance/template/api/ocr-types"
import {
  type BusinessFieldResponse,
  systemApi,
} from "@/systems/data_governance/template/api/system-client"

// ─── Types ──────────────────────────────────────────────────────────────────

type ReviewStatus = "pending" | "confirmed" | "rejected" | "uncertain"
type IssueCategory =
  | "图片质量问题"
  | "OCR模板规则问题"
  | "识别解析问题"
  | "人工录入问题"

type CategoryTabKey =
  | "house"
  | "parcel"
  | "obligee"
  | "certificate_business"
  | "all"

interface ReviewFieldDraft {
  id: number
  fieldKey: string
  businessFieldName: string
  sourceName: string
  fieldValue: string
  oriFieldValue: string | null
  isSame: number
  fieldPath: string
  fieldOrder: number
  bbox: [number, number, number, number]
  page: number
  reviewStatus: ReviewStatus
  issueCategory: IssueCategory | ""
  issueSubcategory: string
  reviewNote: string
  correctedValue: string
}

interface BusinessDraft {
  resultId: number
  batchName: string
  archiveType: string
  businessNo: string
  rawJson: Record<string, unknown> | null
  filePreviews: ReviewWorkbenchBusinessResponse["file_previews"]
  fields: ReviewFieldDraft[]
}

interface BusinessFieldGroup {
  key: string
  businessFieldName: string
  category: CategoryTabKey
  sortOrder: number
  fields: ReviewFieldDraft[]
}

// ─── Constants ───────────────────────────────────────────────────────────────

const ISSUE_MAIN_CATEGORIES: IssueCategory[] = [
  "图片质量问题",
  "OCR模板规则问题",
  "识别解析问题",
  "人工录入问题",
]

/** 图像缩放档位 */
const ZOOM_LEVELS = [0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4]

const ISSUE_SUBCATEGORIES: Record<IssueCategory, string[]> = {
  图片质量问题: ["模糊", "倾斜", "裁切", "遮挡"],
  OCR模板规则问题: ["字段映射偏移", "模板定位错位", "字段缺失"],
  识别解析问题: ["数组实体拆分错误", "字段路径错位", "层级丢失", "字段类型归一"],
  人工录入问题: ["原件难辨", "修正漏填", "人工误判"],
}

// ─── Helpers ─────────────────────────────────────────────────────────────────

function normalizeText(value: string) {
  return value.trim().replace(/\s+/g, "")
}

function mapCategoryGroup(raw: string | null | undefined): CategoryTabKey {
  const value = (raw || "").trim().toLowerCase()
  if (["house", "房屋"].includes(value)) return "house"
  if (["parcel", "宗地"].includes(value)) return "parcel"
  if (["obligee", "权利人"].includes(value)) return "obligee"
  return "certificate_business"
}

function mapFieldResponse(field: ReviewWorkbenchFieldResponse): ReviewFieldDraft {
  const bbox: [number, number, number, number] =
    Array.isArray(field.field_bbox) && field.field_bbox.length === 4
      ? [
          Number(field.field_bbox[0] ?? 0),
          Number(field.field_bbox[1] ?? 0),
          Number(field.field_bbox[2] ?? 0),
          Number(field.field_bbox[3] ?? 0),
        ]
      : [0, 0, 0, 0]

  return {
    id: field.id,
    fieldKey: field.field_key,
    businessFieldName: field.field_path || field.field_key,
    sourceName: field.source_name || field.field_key,
    fieldValue: field.field_value || "",
    oriFieldValue: field.ori_field_value ?? null,
    isSame: field.is_same ?? 0,
    fieldPath: field.field_path || field.field_key,
    fieldOrder: field.field_order ?? 0,
    bbox,
    page: field.field_page || 1,
    reviewStatus: field.review_status,
    issueCategory: (field.issue_category as IssueCategory) || "",
    issueSubcategory: field.issue_subcategory || "",
    reviewNote: field.review_note || field.audit_comment || "",
    correctedValue: field.field_corrected_value || "",
  }
}

function mapBusinessResponse(response: ReviewWorkbenchBusinessResponse): BusinessDraft {
  return {
    resultId: response.result_id,
    batchName: response.batch_name,
    archiveType: response.archive_type,
    businessNo: response.business_no,
    rawJson: response.raw_json || null,
    filePreviews: response.file_previews,
    fields: response.fields.map(mapFieldResponse),
  }
}

function nextSubcategory(category: IssueCategory, current: string) {
  const options = ISSUE_SUBCATEGORIES[category]
  return options.includes(current) ? current : (options[0] ?? "")
}

// ─── Sub-components ───────────────────────────────────────────────────────────

/** 档案状态图标 */
function ReviewStatusIcon({ status }: { status: ReviewStatus }) {
  if (status === "confirmed") return <CheckCircle2 className="h-3 w-3 text-green-500 shrink-0" />
  if (status === "rejected") return <XCircle className="h-3 w-3 text-red-500 shrink-0" />
  return <FileText className="h-3 w-3 text-muted-foreground shrink-0" />
}

/** 档案列表中单个业务 item 的状态 */
function getBusinessStatus(item: { review_rate?: number; confirmed_fields?: number; pending_fields?: number; rejected_fields?: number }): ReviewStatus {
  if ((item.rejected_fields ?? 0) > 0) return "rejected"
  if ((item.review_rate ?? 0) >= 1 && (item.pending_fields ?? 1) === 0) return "confirmed"
  return "pending"
}

// ─── Main Component ───────────────────────────────────────────────────────────

function ReviewWorkbenchPage() {
  const { setTitle } = usePageTitle()
  const queryClient = useQueryClient()
  const selectedDivisionId = useDistrictStore((s) => s.selectedDivisionId)

  const [selectedBatchId, setSelectedBatchId] = useState<number | null>(null)
  const [selectedArchiveType, setSelectedArchiveType] = useState("")
  const [selectedResultId, setSelectedResultId] = useState<number | null>(null)
  const [draftBusiness, setDraftBusiness] = useState<BusinessDraft | null>(null)
  const [selectedFieldId, setSelectedFieldId] = useState<number | null>(null)
  const [previewPage, setPreviewPage] = useState(1)
  const [zoom, setZoom] = useState(1)
  const [rotation, setRotation] = useState(0)
  const [selectedTab, setSelectedTab] = useState<CategoryTabKey>("house")
  const [collapsedGroups, setCollapsedGroups] = useState<Record<string, boolean>>({})

  useEffect(() => {
    setTitle("OCR 审阅工作台")
    return () => setTitle("")
  }, [setTitle])

  // ── Queries ────────────────────────────────────────────────────────────────

  const optionsQuery = useQuery({
    queryKey: ["ocr-review-workbench-options", selectedDivisionId, selectedBatchId],
    queryFn: () =>
      ocrApi.getReviewWorkbenchOptions({
        batch_id: selectedBatchId ?? undefined,
        division_id: selectedDivisionId ?? undefined,
      }),
    enabled: selectedDivisionId !== null,
  })

  const businessFieldsQuery = useQuery({
    queryKey: ["system-business-fields"],
    queryFn: () => systemApi.listBusinessFields({ is_active: true }),
  })

  const batchOptions = optionsQuery.data?.batch_options ?? []
  const archiveTypeOptions = optionsQuery.data?.archive_type_options ?? []

  useEffect(() => {
    if (selectedBatchId === null && batchOptions.length > 0) {
      setSelectedBatchId(Number(batchOptions[0]?.value))
    }
  }, [batchOptions, selectedBatchId])

  useEffect(() => {
    if (!archiveTypeOptions.length) return
    const has = archiveTypeOptions.some((o) => String(o.value) === selectedArchiveType)
    if (!has) setSelectedArchiveType(String(archiveTypeOptions[0]?.value ?? ""))
  }, [archiveTypeOptions, selectedArchiveType])

  const businessesQuery = useQuery({
    queryKey: [
      "ocr-review-workbench-businesses",
      selectedDivisionId,
      selectedBatchId,
      selectedArchiveType,
    ],
    queryFn: () =>
      ocrApi.listReviewWorkbenchBusinesses({
        batch_id: selectedBatchId ?? undefined,
        archive_type: selectedArchiveType || undefined,
        division_id: selectedDivisionId ?? undefined,
        page: 1,
        page_size: 100,
      }),
    enabled:
      selectedDivisionId !== null &&
      selectedBatchId !== null &&
      selectedArchiveType !== "",
  })

  const businessItems = useMemo(
    () => [...(businessesQuery.data?.data ?? [])].sort((a, b) => b.result_id - a.result_id),
    [businessesQuery.data?.data],
  )

  useEffect(() => {
    if (!businessItems.length) { setSelectedResultId(null); return }
    if (!selectedResultId || !businessItems.some((item) => item.result_id === selectedResultId)) {
      setSelectedResultId(businessItems[0]!.result_id)
    }
  }, [businessItems, selectedResultId])

  const detailQuery = useQuery({
    queryKey: ["ocr-review-workbench-business", selectedDivisionId, selectedResultId],
    queryFn: () =>
      ocrApi.getReviewWorkbenchBusiness(selectedResultId as number, {
        division_id: selectedDivisionId ?? undefined,
      }),
    enabled: selectedDivisionId !== null && selectedResultId !== null,
  })

  useEffect(() => {
    if (detailQuery.data) {
      setDraftBusiness(mapBusinessResponse(detailQuery.data))
      setCollapsedGroups({})
      setPreviewPage(1)
      setZoom(1)
      setRotation(0)
    }
  }, [detailQuery.data])

  useEffect(() => {
    if (!draftBusiness) { setSelectedFieldId(null); return }
    if (!selectedFieldId || !draftBusiness.fields.some((f) => f.id === selectedFieldId)) {
      setSelectedFieldId(draftBusiness.fields[0]?.id ?? null)
    }
  }, [draftBusiness, selectedFieldId])

  const selectedField = useMemo(
    () => draftBusiness?.fields.find((f) => f.id === selectedFieldId) || draftBusiness?.fields[0] || null,
    [draftBusiness, selectedFieldId],
  )

  const previewPages = useMemo(
    () => [...(draftBusiness?.filePreviews ?? [])].sort((a, b) => a.page_number - b.page_number),
    [draftBusiness?.filePreviews],
  )

  const currentPreview = useMemo(
    () => previewPages.find((item) => item.page_number === previewPage) || previewPages[0] || null,
    [previewPage, previewPages],
  )

  useEffect(() => {
    if (!previewPages.length || !selectedField) return
    const target = selectedField.page || 1
    if (previewPages.some((item) => item.page_number === target)) setPreviewPage(target)
  }, [previewPages, selectedField])

  // ── Business field meta ────────────────────────────────────────────────────

  const businessFieldMetaMap = useMemo(() => {
    const map = new Map<string, BusinessFieldResponse>()
    for (const item of businessFieldsQuery.data ?? []) {
      map.set(normalizeText(item.field_name), item)
      map.set(normalizeText(item.field_code), item)
    }
    return map
  }, [businessFieldsQuery.data])

  const groupedFields = useMemo(() => {
    const fields = draftBusiness?.fields ?? []
    const map = new Map<string, BusinessFieldGroup>()
    for (const field of fields) {
      const meta =
        businessFieldMetaMap.get(normalizeText(field.businessFieldName)) ||
        businessFieldMetaMap.get(normalizeText(field.fieldKey))
      const businessFieldName = meta?.field_name || field.businessFieldName || field.fieldKey
      const category = mapCategoryGroup(meta?.field_category)
      const sortOrder = meta?.sort_order ?? 9999
      const groupKey = `${category}::${businessFieldName}`
      if (!map.has(groupKey)) {
        map.set(groupKey, { key: groupKey, businessFieldName, category, sortOrder, fields: [] })
      }
      map.get(groupKey)!.fields.push(field)
    }
    return Array.from(map.values())
      .map((g) => ({
        ...g,
        fields: [...g.fields].sort((a, b) =>
          (a.fieldOrder ?? 9999) - (b.fieldOrder ?? 9999) || a.sourceName.localeCompare(b.sourceName, "zh-CN"),
        ),
      }))
      .sort((a, b) => a.sortOrder - b.sortOrder || a.businessFieldName.localeCompare(b.businessFieldName, "zh-CN"))
  }, [businessFieldMetaMap, draftBusiness?.fields])

  const tabGroups = useMemo(() => {
    const grouped: Record<CategoryTabKey, BusinessFieldGroup[]> = {
      house: [], parcel: [], obligee: [], certificate_business: [], all: groupedFields,
    }
    for (const group of groupedFields) grouped[group.category].push(group)
    return grouped
  }, [groupedFields])

  // ── Mutations ──────────────────────────────────────────────────────────────

  const updateDraftField = useCallback((fieldId: number, patch: Partial<ReviewFieldDraft>) => {
    setDraftBusiness((cur) => {
      if (!cur) return cur
      return {
        ...cur,
        fields: cur.fields.map((f) => {
          if (f.id !== fieldId) return f
          const next = { ...f, ...patch }
          // 标记为准确时清空问题相关字段
          if (patch.reviewStatus === "confirmed") {
            next.issueCategory = ""
            next.issueSubcategory = ""
          }
          // 切换问题大类时，子类回落到该大类下的第一个合法值
          if (patch.issueCategory && patch.issueCategory !== f.issueCategory) {
            next.issueSubcategory = nextSubcategory(patch.issueCategory, "")
          }
          return next
        }),
      }
    })
  }, [])

  const saveMutation = useMutation({
    mutationFn: (req: { resultId: number; fields: ReviewWorkbenchBatchUpdateRequest["fields"] }) =>
      ocrApi.updateReviewWorkbenchFields(req.resultId, { fields: req.fields }),
    onSuccess: async (_, variables) => {
      toast.success("字段审阅结果已保存")
      await queryClient.invalidateQueries({ queryKey: ["ocr-review-workbench-business", variables.resultId] })
      await queryClient.invalidateQueries({ queryKey: ["ocr-review-workbench-businesses"] })
    },
    onError: () => toast.error("保存失败，请稍后重试"),
  })

  const submitCurrentBusiness = async () => {
    if (!draftBusiness) return
    const invalid = draftBusiness.fields.find((f) => f.reviewStatus === "rejected" && !f.issueCategory)
    if (invalid) {
      setSelectedFieldId(invalid.id)
      toast.error("存在标记为问题的字段未选择问题分类")
      return
    }
    try {
      await saveMutation.mutateAsync({
        resultId: draftBusiness.resultId,
        fields: draftBusiness.fields.map((f) => ({
          field_id: f.id,
          review_status: f.reviewStatus,
          review_result:
            f.reviewStatus === "confirmed" ? "accurate"
            : f.reviewStatus === "rejected" ? "inaccurate"
            : "uncertain",
          issue_category: f.issueCategory || null,
          issue_subcategory: f.issueCategory
            ? nextSubcategory(f.issueCategory, f.issueSubcategory)
            : null,
          review_note: f.reviewNote || null,
          field_corrected_value: f.correctedValue || null,
        })),
      })
      toast.success("当前档案核验提交完成")
      const idx = businessItems.findIndex((item) => item.result_id === draftBusiness.resultId)
      const next = businessItems[idx + 1]
      if (next) {
        setSelectedResultId(next.result_id)
      } else {
        toast.info("当前档案类型已是最后一笔业务")
      }
    } catch {
      // handled by onError
    }
  }

  const toggleGroup = (groupKey: string) => {
    setCollapsedGroups((cur) => ({ ...cur, [groupKey]: !cur[groupKey] }))
  }

  const groupStatus = (group: BusinessFieldGroup) => {
    if (group.fields.some((f) => f.reviewStatus === "confirmed")) return "准确"
    if (group.fields.some((f) => f.reviewStatus === "rejected" || f.reviewStatus === "uncertain")) return "异常"
    return "未审"
  }

  const imagePreview = currentPreview?.preview_url || ""
  const maxPreviewPage = previewPages.length

  const handleZoomIn = () =>
    setZoom((z) => ZOOM_LEVELS.find((v) => v > z + 0.001) ?? z)
  const handleZoomOut = () =>
    setZoom((z) => [...ZOOM_LEVELS].reverse().find((v) => v < z - 0.001) ?? z)
  const handleResetView = () => {
    setZoom(1)
    setRotation(0)
  }
  const handleRotate = () => setRotation((r) => (r + 90) % 360)

  const currentBusinessIndex = businessItems.findIndex((item) => item.result_id === selectedResultId)
  const reviewedCount = businessItems.filter((item) => (item.review_rate ?? 0) > 0).length

  // 字段在「全部」视图下的顺序，供键盘上下导航
  const orderedFieldIds = useMemo(
    () => groupedFields.flatMap((g) => g.fields.map((f) => f.id)),
    [groupedFields],
  )

  // 跳到下一条仍待审（pending）的档案
  const goToNextPendingBusiness = useCallback(() => {
    const start = currentBusinessIndex < 0 ? 0 : currentBusinessIndex + 1
    const next =
      businessItems.slice(start).find((item) => getBusinessStatus(item) === "pending") ??
      businessItems.find((item) => getBusinessStatus(item) === "pending")
    if (next && next.result_id !== selectedResultId) {
      setSelectedResultId(next.result_id)
    } else {
      toast.info("没有更多待审档案")
    }
  }, [businessItems, currentBusinessIndex, selectedResultId])

  // 键盘快捷键：y/n/u 核验当前字段，j/k 上下字段，Ctrl/Cmd+Enter 提交
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.isContentEditable)
      ) {
        return
      }
      if (!draftBusiness) return
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault()
        void submitCurrentBusiness()
        return
      }
      if (e.metaKey || e.ctrlKey || e.altKey) return
      const fid = selectedField?.id ?? null
      const moveField = (delta: number) => {
        if (!orderedFieldIds.length) return
        const idx = fid != null ? orderedFieldIds.indexOf(fid) : -1
        const nextIdx = Math.max(0, Math.min(orderedFieldIds.length - 1, idx + delta))
        const nextId = orderedFieldIds[nextIdx]
        if (nextId != null) setSelectedFieldId(nextId)
      }
      switch (e.key) {
        case "y": case "Y": case "1":
          if (fid != null) { e.preventDefault(); updateDraftField(fid, { reviewStatus: "confirmed" }) }
          break
        case "n": case "N": case "2":
          if (fid != null) { e.preventDefault(); updateDraftField(fid, { reviewStatus: "rejected" }) }
          break
        case "u": case "U": case "3":
          if (fid != null) { e.preventDefault(); updateDraftField(fid, { reviewStatus: "uncertain" }) }
          break
        case "j": case "J": case "ArrowDown":
          e.preventDefault(); moveField(1); break
        case "k": case "K": case "ArrowUp":
          e.preventDefault(); moveField(-1); break
      }
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [draftBusiness, selectedField, orderedFieldIds, updateDraftField, submitCurrentBusiness])

  // ── Render ────────────────────────────────────────────────────────────────

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-muted/30">
      {/* 顶栏 */}
      <header className="flex h-12 shrink-0 items-center gap-3 border-b border-border bg-background px-4">
        <Select
          value={selectedBatchId === null ? undefined : String(selectedBatchId)}
          onValueChange={(v) => setSelectedBatchId(Number(v))}
        >
          <SelectTrigger className="h-8 w-56 text-xs">
            <SelectValue placeholder="选择批次" />
          </SelectTrigger>
          <SelectContent>
            {batchOptions.map((option) => (
              <SelectItem key={String(option.value)} value={String(option.value)}>
                {option.label}（{option.completed_count}/{option.total_count}）
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <span className="text-xs text-muted-foreground">
          {draftBusiness?.batchName ? `${draftBusiness.batchName} ·` : ""}
          已审 {reviewedCount} / 共 {businessItems.length} 笔
        </span>

        <div className="ml-auto flex items-center gap-2">
          <Button
            size="sm"
            variant="ghost"
            className="h-7 px-2 text-xs"
            disabled={currentBusinessIndex <= 0}
            onClick={() => {
              const prev = businessItems[currentBusinessIndex - 1]
              if (prev) setSelectedResultId(prev.result_id)
            }}
          >
            <ChevronLeft className="h-3 w-3 mr-1" />
            上一笔
          </Button>
          <span className="text-xs tabular-nums text-muted-foreground">
            {currentBusinessIndex >= 0 ? currentBusinessIndex + 1 : "–"} / {businessItems.length}
          </span>
          <Button
            size="sm"
            variant="ghost"
            className="h-7 px-2 text-xs"
            disabled={currentBusinessIndex >= businessItems.length - 1}
            onClick={() => {
              const next = businessItems[currentBusinessIndex + 1]
              if (next) setSelectedResultId(next.result_id)
            }}
          >
            下一笔
            <ChevronRight className="h-3 w-3 ml-1" />
          </Button>
          <Button
            size="sm"
            variant="outline"
            className="h-7 px-2 text-xs"
            onClick={goToNextPendingBusiness}
          >
            下一条待审
          </Button>
        </div>
      </header>

      {/* 主体三列 */}
      <div className="grid min-h-0 flex-1 grid-cols-[260px_1fr_420px]">
        {/* ── 左列：档案树 ─────────────────────────────────────────────── */}
        <aside className="flex flex-col border-r border-border bg-background">
          <ScrollArea className="flex-1">
            <div className="p-2">
              {archiveTypeOptions.length === 0 && (
                <div className="py-8 text-center text-xs text-muted-foreground">
                  {selectedBatchId ? "暂无档案类型" : "请先选择批次"}
                </div>
              )}
              {archiveTypeOptions.map((typeOption) => {
                const isExpanded = selectedArchiveType === String(typeOption.value)
                return (
                  <div key={String(typeOption.value)} className="mb-1">
                    <button
                      type="button"
                      className={cn(
                        "flex w-full items-center gap-1.5 rounded-md px-2 py-1.5 text-left text-xs font-medium transition-colors",
                        isExpanded
                          ? "bg-primary/10 text-primary"
                          : "hover:bg-muted text-foreground",
                      )}
                      onClick={() => setSelectedArchiveType(String(typeOption.value))}
                    >
                      <ChevronDown
                        className={cn(
                          "h-3 w-3 shrink-0 transition-transform",
                          !isExpanded && "-rotate-90",
                        )}
                      />
                      <span className="flex-1 truncate">{typeOption.label}</span>
                      <span className="tabular-nums text-muted-foreground">
                        {typeOption.completed_count}/{typeOption.total_count}
                      </span>
                    </button>

                    {isExpanded && (
                      <div className="ml-4 mt-0.5 space-y-px">
                        {businessesQuery.isFetching && businessItems.length === 0 ? (
                          <div className="py-2 text-center text-xs text-muted-foreground">加载中…</div>
                        ) : (
                          businessItems.map((item) => {
                            const isActive = item.result_id === selectedResultId
                            const status = getBusinessStatus(item)
                            return (
                              <button
                                key={item.result_id}
                                type="button"
                                className={cn(
                                  "flex w-full items-center gap-1.5 rounded px-2 py-1 text-left text-xs transition-colors",
                                  isActive
                                    ? "bg-primary text-primary-foreground"
                                    : "hover:bg-muted text-foreground",
                                )}
                                onClick={() => setSelectedResultId(item.result_id)}
                              >
                                <ReviewStatusIcon status={status} />
                                <span className="flex-1 truncate font-mono">{item.business_no}</span>
                              </button>
                            )
                          })
                        )}
                        {businessesQuery.data?.total !== undefined &&
                          businessItems.length < (businessesQuery.data.total || 0) && (
                            <div className="py-1 text-center text-xs text-muted-foreground">
                              显示前 {businessItems.length} 条，共 {businessesQuery.data.total} 条
                            </div>
                          )}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </ScrollArea>
        </aside>

        {/* ── 中列：图像预览 ─────────────────────────────────────────────── */}
        <main className="flex min-h-0 flex-col border-r border-border bg-muted/20">
          <div className="relative min-h-0 flex-1 overflow-auto bg-muted/40 p-2">
            <div className="relative flex h-full min-h-full w-full items-center justify-center overflow-hidden rounded-lg border border-border bg-background">
              {imagePreview ? (
                <div
                  className="relative h-full w-full transition-transform duration-150"
                  style={{
                    transform: `scale(${zoom}) rotate(${rotation}deg)`,
                    transformOrigin: "center center",
                  }}
                >
                  <img src={imagePreview} alt="OCR 原图" className="h-full w-full object-contain" />
                  {selectedField &&
                    selectedField.bbox[2] > selectedField.bbox[0] &&
                    selectedField.bbox[3] > selectedField.bbox[1] && (
                      <div
                        className="pointer-events-none absolute border-2 border-amber-400 bg-amber-200/20"
                        style={{
                          left: `${Math.max(0, Math.min(100, selectedField.bbox[0]))}%`,
                          top: `${Math.max(0, Math.min(100, selectedField.bbox[1]))}%`,
                          width: `${Math.max(0, Math.min(100, selectedField.bbox[2] - selectedField.bbox[0]))}%`,
                          height: `${Math.max(0, Math.min(100, selectedField.bbox[3] - selectedField.bbox[1]))}%`,
                        }}
                      />
                    )}
                </div>
              ) : (
                <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
                  暂无图片预览
                </div>
              )}
            </div>
          </div>
          <div className="flex h-10 shrink-0 items-center justify-between border-t border-border px-3">
            <div className="flex items-center gap-1">
              <Button
                variant="ghost"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={!imagePreview || zoom <= ZOOM_LEVELS[0]}
                onClick={handleZoomOut}
                title="缩小"
              >
                <ZoomOut className="h-3.5 w-3.5" />
              </Button>
              <span className="w-10 text-center text-xs tabular-nums text-muted-foreground">
                {Math.round(zoom * 100)}%
              </span>
              <Button
                variant="ghost"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={!imagePreview || zoom >= ZOOM_LEVELS[ZOOM_LEVELS.length - 1]}
                onClick={handleZoomIn}
                title="放大"
              >
                <ZoomIn className="h-3.5 w-3.5" />
              </Button>
              <Button
                variant="ghost"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={!imagePreview}
                onClick={handleRotate}
                title="旋转 90°"
              >
                <RotateCw className="h-3.5 w-3.5" />
              </Button>
              <Button
                variant="ghost"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={!imagePreview}
                onClick={handleResetView}
                title="重置缩放/旋转"
              >
                <Maximize2 className="h-3.5 w-3.5" />
              </Button>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">
                第 {currentPreview?.page_number ?? 0} / {maxPreviewPage || 0} 页
              </span>
              <Button
                variant="outline"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={previewPage <= 1}
                onClick={() => setPreviewPage((p) => Math.max(1, p - 1))}
              >
                <ChevronLeft className="h-3.5 w-3.5" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="h-7 w-7 p-0"
                disabled={previewPage >= maxPreviewPage}
                onClick={() => setPreviewPage((p) => Math.min(maxPreviewPage, p + 1))}
              >
                <ChevronRight className="h-3.5 w-3.5" />
              </Button>
            </div>
          </div>
        </main>

        {/* ── 右列：字段核验 ─────────────────────────────────────────────── */}
        <aside className="flex min-h-0 flex-col bg-background">
          {/* 标题栏 */}
          <div className="flex h-12 shrink-0 items-center justify-between border-b border-border px-3">
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold">字段核验</span>
              {draftBusiness && (
                <Badge variant="secondary" className="text-xs">
                  {draftBusiness.businessNo}
                </Badge>
              )}
            </div>
            <Button
              size="sm"
              onClick={submitCurrentBusiness}
              disabled={!draftBusiness || saveMutation.isPending}
              className="h-8 gap-1.5 text-xs"
            >
              <Send className="h-3.5 w-3.5" />
              提交核验
            </Button>
          </div>

          <Tabs
            value={selectedTab}
            onValueChange={(v) => setSelectedTab(v as CategoryTabKey)}
            className="flex min-h-0 flex-1 flex-col"
          >
            <div className="shrink-0 border-b border-border px-2 pt-1">
              <TabsList className="h-8 w-full grid-cols-5">
                <TabsTrigger value="house" className="text-xs">房屋</TabsTrigger>
                <TabsTrigger value="parcel" className="text-xs">宗地</TabsTrigger>
                <TabsTrigger value="obligee" className="text-xs">权利人</TabsTrigger>
                <TabsTrigger value="certificate_business" className="text-xs">权证业务</TabsTrigger>
                <TabsTrigger value="all" className="text-xs">全部</TabsTrigger>
              </TabsList>
            </div>

            {(["house", "parcel", "obligee", "certificate_business", "all"] as const).map((tab) => (
              <TabsContent key={tab} value={tab} className="m-0 min-h-0 flex-1">
                <ScrollArea className="h-full">
                  <div className="space-y-2 p-2">
                    {(tabGroups[tab] || []).map((group) => {
                      const collapsed = collapsedGroups[group.key] ?? false
                      return (
                        <div
                          key={group.key}
                          className="overflow-hidden rounded-lg border border-border"
                        >
                          <button
                            type="button"
                            onClick={() => toggleGroup(group.key)}
                            className="flex w-full items-center justify-between bg-muted/50 px-3 py-2 text-left transition-colors hover:bg-muted"
                          >
                            <div className="flex items-center gap-2">
                              <ChevronDown
                                className={cn("h-3.5 w-3.5 transition-transform", collapsed && "-rotate-90")}
                              />
                              <span className="text-xs font-semibold">{group.businessFieldName}</span>
                              <Badge variant="outline" className="h-4 px-1.5 text-[10px]">
                                {groupStatus(group)}
                              </Badge>
                            </div>
                            <span className="text-xs text-muted-foreground">{group.fields.length}</span>
                          </button>

                          {!collapsed && (
                            <div className="border-t border-border">
                              {/* 字段列表表头 */}
                              <div className="grid grid-cols-[1fr_1fr_1fr_92px] gap-1 bg-muted/30 px-3 py-1.5 text-[10px] font-medium text-muted-foreground uppercase tracking-wide">
                                <div>字段名</div>
                                <div>OCR值</div>
                                <div>参考值</div>
                                <div>核验</div>
                              </div>
                              {group.fields.map((field) => {
                                const inconsistent = field.oriFieldValue !== null && field.isSame === 0
                                return (
                                  <div
                                    key={field.id}
                                    className={cn(
                                      "grid grid-cols-[1fr_1fr_1fr_92px] gap-1 border-t border-border px-3 py-2 text-xs",
                                      selectedFieldId === field.id && "bg-primary/5",
                                      inconsistent && "bg-red-50/40 dark:bg-red-950/10",
                                    )}
                                  >
                                    <button
                                      type="button"
                                      onClick={() => setSelectedFieldId(field.id)}
                                      className="break-words text-left font-medium leading-snug hover:text-primary hover:underline"
                                    >
                                      {field.sourceName}
                                    </button>
                                    <div className="break-words leading-snug text-foreground">
                                      {field.fieldValue || "–"}
                                    </div>
                                    <div
                                      className={cn(
                                        "break-words leading-snug",
                                        inconsistent
                                          ? "font-medium text-red-600 dark:text-red-400"
                                          : "text-muted-foreground",
                                      )}
                                    >
                                      {field.oriFieldValue ?? "–"}
                                    </div>
                                    <div className="flex items-start gap-1">
                                      <button
                                        type="button"
                                        onClick={() => {
                                          setSelectedFieldId(field.id)
                                          updateDraftField(field.id, { reviewStatus: "confirmed", issueCategory: "", reviewNote: "" })
                                        }}
                                        className={cn(
                                          "rounded border px-1.5 py-0.5 text-[10px] leading-none transition-colors",
                                          field.reviewStatus === "confirmed"
                                            ? "border-green-500 bg-green-50 text-green-700"
                                            : "border-border bg-background hover:bg-muted",
                                        )}
                                      >
                                        是
                                      </button>
                                      <button
                                        type="button"
                                        onClick={() => {
                                          setSelectedFieldId(field.id)
                                          updateDraftField(field.id, { reviewStatus: "rejected" })
                                        }}
                                        className={cn(
                                          "rounded border px-1.5 py-0.5 text-[10px] leading-none transition-colors",
                                          field.reviewStatus === "rejected"
                                            ? "border-red-500 bg-red-50 text-red-700"
                                            : "border-border bg-background hover:bg-muted",
                                        )}
                                      >
                                        否
                                      </button>
                                      <button
                                        type="button"
                                        onClick={() => {
                                          setSelectedFieldId(field.id)
                                          updateDraftField(field.id, { reviewStatus: "uncertain" })
                                        }}
                                        className={cn(
                                          "rounded border px-1.5 py-0.5 text-[10px] leading-none transition-colors",
                                          field.reviewStatus === "uncertain"
                                            ? "border-amber-500 bg-amber-50 text-amber-700"
                                            : "border-border bg-background hover:bg-muted",
                                        )}
                                        title="存疑"
                                      >
                                        疑
                                      </button>
                                    </div>
                                  </div>
                                )
                              })}
                              {/* 问题/存疑字段详情 */}
                              {group.fields.some(
                                (f) => f.reviewStatus === "rejected" || f.reviewStatus === "uncertain",
                              ) && (
                                <div className="space-y-2 border-t border-border bg-muted/20 px-3 py-2">
                                  {group.fields
                                    .filter(
                                      (f) =>
                                        f.reviewStatus === "rejected" || f.reviewStatus === "uncertain",
                                    )
                                    .map((field) => {
                                      const isRejected = field.reviewStatus === "rejected"
                                      const subOptions = field.issueCategory
                                        ? ISSUE_SUBCATEGORIES[field.issueCategory]
                                        : []
                                      return (
                                        <div
                                          key={`issue-${field.id}`}
                                          className={cn(
                                            "rounded-lg border bg-background p-2",
                                            isRejected
                                              ? "border-red-200/60 dark:border-red-800/40"
                                              : "border-amber-200/60 dark:border-amber-800/40",
                                          )}
                                        >
                                          <div
                                            className={cn(
                                              "mb-1.5 text-xs font-medium",
                                              isRejected
                                                ? "text-red-700 dark:text-red-400"
                                                : "text-amber-700 dark:text-amber-400",
                                            )}
                                          >
                                            {field.sourceName} — {isRejected ? "问题说明" : "存疑说明"}
                                          </div>
                                          {isRejected && (
                                            <div className="mb-1.5 grid grid-cols-2 gap-2">
                                              <Select
                                                value={field.issueCategory || undefined}
                                                onValueChange={(value) =>
                                                  updateDraftField(field.id, {
                                                    reviewStatus: "rejected",
                                                    issueCategory: value as IssueCategory,
                                                  })
                                                }
                                              >
                                                <SelectTrigger className="h-8 text-xs">
                                                  <SelectValue placeholder="问题大类" />
                                                </SelectTrigger>
                                                <SelectContent>
                                                  {ISSUE_MAIN_CATEGORIES.map((opt) => (
                                                    <SelectItem key={opt} value={opt} className="text-xs">
                                                      {opt}
                                                    </SelectItem>
                                                  ))}
                                                </SelectContent>
                                              </Select>
                                              <Select
                                                value={field.issueSubcategory || undefined}
                                                disabled={!field.issueCategory}
                                                onValueChange={(value) =>
                                                  updateDraftField(field.id, { issueSubcategory: value })
                                                }
                                              >
                                                <SelectTrigger className="h-8 text-xs">
                                                  <SelectValue placeholder="问题子类" />
                                                </SelectTrigger>
                                                <SelectContent>
                                                  {subOptions.map((opt) => (
                                                    <SelectItem key={opt} value={opt} className="text-xs">
                                                      {opt}
                                                    </SelectItem>
                                                  ))}
                                                </SelectContent>
                                              </Select>
                                            </div>
                                          )}
                                          <div className="grid grid-cols-[160px_1fr] gap-2">
                                            <Input
                                              value={field.correctedValue}
                                              onChange={(e) =>
                                                updateDraftField(field.id, {
                                                  correctedValue: e.target.value,
                                                })
                                              }
                                              className="h-8 text-xs"
                                              placeholder="更正值（选填）"
                                            />
                                            <Textarea
                                              value={field.reviewNote}
                                              onChange={(e) =>
                                                updateDraftField(field.id, { reviewNote: e.target.value })
                                              }
                                              className="min-h-[34px] resize-y text-xs"
                                              placeholder="备注说明（选填）"
                                            />
                                          </div>
                                        </div>
                                      )
                                    })}
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      )
                    })}
                    {(tabGroups[tab] || []).length === 0 && (
                      <div className="py-8 text-center text-xs text-muted-foreground">
                        {draftBusiness ? "该分类暂无字段" : "请在左侧选择档案"}
                      </div>
                    )}
                  </div>
                </ScrollArea>
              </TabsContent>
            ))}
          </Tabs>

          {/* 底部状态 */}
          <div className="shrink-0 border-t border-border bg-muted/20 px-3 py-2">
            <div className="text-xs text-muted-foreground">
              字段 {draftBusiness?.fields.length ?? 0} 个 · 标记"否"后需选择问题大类 ·
              快捷键 Y/N/U 核验 · J/K 切换字段 · Ctrl+Enter 提交
            </div>
          </div>
        </aside>
      </div>
    </div>
  )
}

export default ReviewWorkbenchPage
