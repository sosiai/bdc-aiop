/**
 * OCR 审阅工作台
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { ChevronDown, ChevronLeft, ChevronRight, Send } from "lucide-react"
import { useCallback, useEffect, useMemo, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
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
  fieldPath: string
  fieldOrder: number
  bbox: [number, number, number, number]
  page: number
  reviewStatus: ReviewStatus
  issueCategory: IssueCategory | ""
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

const ISSUE_MAIN_CATEGORIES: IssueCategory[] = [
  "图片质量问题",
  "OCR模板规则问题",
  "识别解析问题",
  "人工录入问题",
]

const ISSUE_SUBCATEGORIES: Record<IssueCategory, string[]> = {
  图片质量问题: ["模糊", "倾斜", "裁切", "遮挡"],
  OCR模板规则问题: ["字段映射偏移", "模板定位错位", "字段缺失"],
  识别解析问题: [
    "数组实体拆分错误",
    "字段路径错位",
    "层级丢失",
    "字段类型归一",
  ],
  人工录入问题: ["原件难辨", "修正漏填", "人工误判"],
}

function normalizeText(value: string) {
  return value.trim().replace(/\s+/g, "")
}

function mapCategoryGroup(raw: string | null | undefined): CategoryTabKey {
  const value = (raw || "").trim().toLowerCase()
  if (["house", "房屋"].includes(value)) return "house"
  if (["parcel", "宗地"].includes(value)) return "parcel"
  if (["obligee", "权利人"].includes(value)) return "obligee"
  if (
    ["certificate_business", "certificateandbusiness", "权证及业务"].includes(
      value,
    )
  ) {
    return "certificate_business"
  }
  return "certificate_business"
}

function mapFieldResponse(
  field: ReviewWorkbenchFieldResponse,
): ReviewFieldDraft {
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
    fieldPath: field.field_path || field.field_key,
    fieldOrder: field.field_order ?? 0,
    bbox,
    page: field.field_page || 1,
    reviewStatus: field.review_status,
    issueCategory: (field.issue_category as IssueCategory) || "",
    reviewNote: field.review_note || field.audit_comment || "",
    correctedValue: field.field_corrected_value || "",
  }
}

function mapBusinessResponse(
  response: ReviewWorkbenchBusinessResponse,
): BusinessDraft {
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
  const [selectedTab, setSelectedTab] = useState<CategoryTabKey>("house")
  const [collapsedGroups, setCollapsedGroups] = useState<
    Record<string, boolean>
  >({})

  useEffect(() => {
    setTitle("OCR 审阅工作台")
    return () => setTitle("")
  }, [setTitle])

  const optionsQuery = useQuery({
    queryKey: [
      "ocr-review-workbench-options",
      selectedDivisionId,
      selectedBatchId,
    ],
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
    if (!archiveTypeOptions.length) {
      if (selectedArchiveType) {
        setSelectedArchiveType("")
      }
      return
    }

    const hasSelectedType = archiveTypeOptions.some(
      (option) => String(option.value) === selectedArchiveType,
    )
    if (!hasSelectedType) {
      setSelectedArchiveType(String(archiveTypeOptions[0]?.value ?? ""))
    }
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
        page_size: 200,
      }),
    enabled:
      selectedDivisionId !== null &&
      selectedBatchId !== null &&
      selectedArchiveType !== "",
  })

  const businessItems = useMemo(
    () =>
      [...(businessesQuery.data?.data ?? [])].sort(
        (a, b) => b.result_id - a.result_id,
      ),
    [businessesQuery.data?.data],
  )
  useEffect(() => {
    if (!businessItems.length) {
      setSelectedResultId(null)
      return
    }
    if (
      !selectedResultId ||
      !businessItems.some((item) => item.result_id === selectedResultId)
    ) {
      setSelectedResultId(businessItems[0]!.result_id)
    }
  }, [businessItems, selectedResultId])

  const detailQuery = useQuery({
    queryKey: [
      "ocr-review-workbench-business",
      selectedDivisionId,
      selectedResultId,
    ],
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
    }
  }, [detailQuery.data])

  useEffect(() => {
    if (!draftBusiness) {
      setSelectedFieldId(null)
      return
    }
    if (
      !selectedFieldId ||
      !draftBusiness.fields.some((field) => field.id === selectedFieldId)
    ) {
      setSelectedFieldId(draftBusiness.fields[0]?.id ?? null)
    }
  }, [draftBusiness, selectedFieldId])

  const selectedField = useMemo(() => {
    if (!draftBusiness) return null
    return (
      draftBusiness.fields.find((field) => field.id === selectedFieldId) ||
      draftBusiness.fields[0] ||
      null
    )
  }, [draftBusiness, selectedFieldId])

  const previewPages = useMemo(() => {
    const list = [...(draftBusiness?.filePreviews ?? [])]
    return list.sort((a, b) => a.page_number - b.page_number)
  }, [draftBusiness?.filePreviews])

  const currentPreview = useMemo(() => {
    if (!previewPages.length) return null
    return (
      previewPages.find((item) => item.page_number === previewPage) ||
      previewPages[0]
    )
  }, [previewPage, previewPages])

  useEffect(() => {
    if (!previewPages.length || !selectedField) return
    const targetPage = selectedField.page || 1
    if (previewPages.some((item) => item.page_number === targetPage)) {
      setPreviewPage(targetPage)
    }
  }, [previewPages, selectedField])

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

      const businessFieldName =
        meta?.field_name || field.businessFieldName || field.fieldKey
      const category = mapCategoryGroup(meta?.field_category)
      const sortOrder = meta?.sort_order ?? 9999
      const groupKey = `${category}::${businessFieldName}`

      if (!map.has(groupKey)) {
        map.set(groupKey, {
          key: groupKey,
          businessFieldName,
          category,
          sortOrder,
          fields: [],
        })
      }
      map.get(groupKey)!.fields.push(field)
    }

    const groups = Array.from(map.values()).map((group) => ({
      ...group,
      fields: [...group.fields].sort((a, b) => {
        const orderDiff = (a.fieldOrder ?? 9999) - (b.fieldOrder ?? 9999)
        if (orderDiff !== 0) return orderDiff
        return a.sourceName.localeCompare(b.sourceName, "zh-CN")
      }),
    }))

    return groups.sort((a, b) => {
      const sortDiff = a.sortOrder - b.sortOrder
      if (sortDiff !== 0) return sortDiff
      return a.businessFieldName.localeCompare(b.businessFieldName, "zh-CN")
    })
  }, [businessFieldMetaMap, draftBusiness?.fields])

  const tabGroups = useMemo(() => {
    const grouped: Record<CategoryTabKey, BusinessFieldGroup[]> = {
      house: [],
      parcel: [],
      obligee: [],
      certificate_business: [],
      all: groupedFields,
    }
    for (const group of groupedFields) {
      grouped[group.category].push(group)
    }
    return grouped
  }, [groupedFields])

  const updateDraftField = useCallback(
    (fieldId: number, patch: Partial<ReviewFieldDraft>) => {
      setDraftBusiness((current) => {
        if (!current) return current
        return {
          ...current,
          fields: current.fields.map((field) => {
            if (field.id !== fieldId) return field
            const next = { ...field, ...patch }
            if (patch.reviewStatus === "confirmed") {
              next.issueCategory = ""
            }
            return next
          }),
        }
      })
    },
    [],
  )

  const saveMutation = useMutation({
    mutationFn: (request: {
      resultId: number
      fields: ReviewWorkbenchBatchUpdateRequest["fields"]
    }) =>
      ocrApi.updateReviewWorkbenchFields(request.resultId, {
        fields: request.fields,
      }),
    onSuccess: async (_, variables) => {
      toast.success("字段审阅结果已保存")
      await queryClient.invalidateQueries({
        queryKey: ["ocr-review-workbench-business", variables.resultId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["ocr-review-workbench-businesses"],
      })
    },
    onError: () => toast.error("保存失败，请稍后重试"),
  })

  const submitCurrentBusiness = async () => {
    if (!draftBusiness) return

    const invalidField = draftBusiness.fields.find(
      (field) => field.reviewStatus === "rejected" && !field.issueCategory,
    )
    if (invalidField) {
      setSelectedFieldId(invalidField.id)
      toast.error("存在标记为问题的字段未选择问题分类")
      return
    }

    try {
      await saveMutation.mutateAsync({
        resultId: draftBusiness.resultId,
        fields: draftBusiness.fields.map((field) => ({
          field_id: field.id,
          review_status: field.reviewStatus,
          review_result:
            field.reviewStatus === "confirmed"
              ? "accurate"
              : field.reviewStatus === "rejected"
                ? "inaccurate"
                : "uncertain",
          issue_category: field.issueCategory || null,
          issue_subcategory: field.issueCategory
            ? nextSubcategory(field.issueCategory, "")
            : null,
          review_note: field.reviewNote || null,
          field_corrected_value: field.correctedValue || null,
        })),
      })
      toast.success("当前档案核验提交完成")

      const currentIndex = businessItems.findIndex(
        (item) => item.result_id === draftBusiness.resultId,
      )
      const nextBusiness = businessItems[currentIndex + 1]
      if (nextBusiness) {
        setSelectedResultId(nextBusiness.result_id)
      } else {
        toast.info("当前档案类型已是最后一笔业务")
      }
    } catch {
      // noop
    }
  }

  const imagePreview = currentPreview?.preview_url || ""
  const maxPreviewPage = previewPages.length

  const toggleGroup = (groupKey: string) => {
    setCollapsedGroups((current) => ({
      ...current,
      [groupKey]: !current[groupKey],
    }))
  }

  const groupStatus = (group: BusinessFieldGroup) => {
    if (group.fields.some((field) => field.reviewStatus === "confirmed"))
      return "准确"
    if (
      group.fields.some(
        (field) =>
          field.reviewStatus === "rejected" ||
          field.reviewStatus === "uncertain",
      )
    ) {
      return "异常"
    }
    return "未审"
  }

  return (
    <div className="h-screen overflow-hidden bg-slate-100/90 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <main className="flex h-screen flex-col gap-2 p-2">
        <section className="rounded-2xl border border-slate-200/80 bg-white px-3 py-2 shadow-[0_1px_2px_rgba(15,23,42,0.05),0_10px_24px_-20px_rgba(15,23,42,0.25)] dark:border-slate-700 dark:bg-slate-900">
          <div className="grid grid-cols-[300px_300px_1fr] items-center gap-2.5">
            <Select
              value={
                selectedBatchId === null ? undefined : String(selectedBatchId)
              }
              onValueChange={(value) => setSelectedBatchId(Number(value))}
            >
              <SelectTrigger className="h-10 rounded-xl border-slate-200/90 bg-slate-50/60 text-sm font-medium text-slate-900 transition-colors hover:bg-white dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100 dark:hover:bg-slate-850">
                <SelectValue placeholder="档案批次" />
              </SelectTrigger>
              <SelectContent>
                {batchOptions.map((option) => (
                  <SelectItem
                    key={String(option.value)}
                    value={String(option.value)}
                  >
                    {option.label} ({option.completed_count}/
                    {option.total_count})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select
              value={selectedArchiveType}
              onValueChange={setSelectedArchiveType}
            >
              <SelectTrigger className="h-10 rounded-xl border-slate-200/90 bg-slate-50/60 text-sm font-medium text-slate-900 transition-colors hover:bg-white dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100 dark:hover:bg-slate-850">
                <SelectValue placeholder="档案类型" />
              </SelectTrigger>
              <SelectContent>
                {archiveTypeOptions.map((option) => (
                  <SelectItem
                    key={String(option.value)}
                    value={String(option.value)}
                  >
                    {option.label} ({option.completed_count}/
                    {option.total_count})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <div className="text-right text-sm font-medium text-slate-500 dark:text-slate-400">
              当前: {draftBusiness?.businessNo || "-"} · 共{" "}
              {businessItems.length} 笔
            </div>
          </div>
        </section>

        <section className="grid min-h-0 flex-1 grid-cols-[1fr_1fr] gap-2">
          <div className="grid min-h-0 grid-cols-1 gap-2 rounded-2xl border border-slate-200/80 bg-white p-2 shadow-[0_1px_2px_rgba(15,23,42,0.05),0_10px_24px_-20px_rgba(15,23,42,0.25)] dark:border-slate-700 dark:bg-slate-900">
            <div className="min-h-0 overflow-hidden rounded-xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900">
              <div className="border-b border-slate-200 bg-slate-50/70 px-3 py-2 text-[19px] font-semibold tracking-tight dark:border-slate-700 dark:bg-slate-800/60">
                图像预览
              </div>
              <div className="relative h-[calc(100%-44px)] bg-slate-100 p-2 dark:bg-slate-800">
                <div className="relative h-full overflow-hidden rounded-xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900">
                  {imagePreview ? (
                    <img
                      src={imagePreview}
                      alt="OCR 原图"
                      className="h-full w-full object-contain"
                    />
                  ) : (
                    <div className="flex h-full items-center justify-center text-base text-slate-500">
                      暂无图片预览
                    </div>
                  )}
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
                <div className="mt-2 flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50/70 px-2.5 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-900">
                  <div className="text-slate-600 dark:text-slate-300">
                    第 {currentPreview?.page_number ?? 0} /{" "}
                    {maxPreviewPage || 0} 页
                  </div>
                  <div className="flex items-center gap-1">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="h-7 px-2.5"
                      disabled={maxPreviewPage <= 1 || previewPage <= 1}
                      onClick={() =>
                        setPreviewPage((prev) => Math.max(1, prev - 1))
                      }
                    >
                      <ChevronLeft className="h-3.5 w-3.5" />
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="h-7 px-2.5"
                      disabled={
                        maxPreviewPage <= 1 || previewPage >= maxPreviewPage
                      }
                      onClick={() =>
                        setPreviewPage((prev) =>
                          Math.min(maxPreviewPage, prev + 1),
                        )
                      }
                    >
                      <ChevronRight className="h-3.5 w-3.5" />
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <aside className="flex min-h-0 flex-col rounded-2xl border border-slate-200/80 bg-white shadow-[0_1px_2px_rgba(15,23,42,0.05),0_10px_24px_-20px_rgba(15,23,42,0.25)] dark:border-slate-700 dark:bg-slate-900">
            <div className="border-b border-slate-200 px-3 py-2 dark:border-slate-700">
              <div className="flex items-center justify-between">
                <div className="text-[22px] font-semibold tracking-tight text-slate-900 dark:text-slate-100">
                  属性核验
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="outline" className="rounded-full px-2.5">
                    {draftBusiness?.fields.length ?? 0}
                  </Badge>
                  <Button
                    size="sm"
                    variant="default"
                    onClick={submitCurrentBusiness}
                    disabled={!draftBusiness}
                    className="h-9 gap-1.5 rounded-xl border-0 bg-[#0f9d92] px-3.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-[#0d8c82] disabled:bg-slate-300 disabled:text-slate-100 dark:bg-[#0f9d92] dark:hover:bg-[#0d8c82]"
                  >
                    <Send className="h-4 w-4" />
                    提交属性核验
                  </Button>
                </div>
              </div>
            </div>

            <Tabs
              value={selectedTab}
              onValueChange={(value) => setSelectedTab(value as CategoryTabKey)}
              className="flex min-h-0 flex-1 flex-col"
            >
              <div className="border-b border-slate-200 px-3 py-2 dark:border-slate-700">
                <TabsList className="grid h-11 w-full grid-cols-5 rounded-xl border border-slate-200 bg-slate-100/80 p-1 dark:border-slate-700 dark:bg-slate-800/80">
                  <TabsTrigger
                    value="house"
                    className="rounded-lg text-[17px] font-semibold data-[state=active]:shadow-sm"
                  >
                    房屋
                  </TabsTrigger>
                  <TabsTrigger
                    value="parcel"
                    className="rounded-lg text-[17px] font-semibold data-[state=active]:shadow-sm"
                  >
                    宗地
                  </TabsTrigger>
                  <TabsTrigger
                    value="obligee"
                    className="rounded-lg text-[17px] font-semibold data-[state=active]:shadow-sm"
                  >
                    权利人
                  </TabsTrigger>
                  <TabsTrigger
                    value="certificate_business"
                    className="rounded-lg text-[17px] font-semibold data-[state=active]:shadow-sm"
                  >
                    权证及业务
                  </TabsTrigger>
                  <TabsTrigger
                    value="all"
                    className="rounded-lg text-[17px] font-semibold data-[state=active]:shadow-sm"
                  >
                    全部
                  </TabsTrigger>
                </TabsList>
              </div>

              {(
                [
                  "house",
                  "parcel",
                  "obligee",
                  "certificate_business",
                  "all",
                ] as const
              ).map((tab) => (
                <TabsContent
                  key={tab}
                  value={tab}
                  className="m-0 min-h-0 flex-1"
                >
                  <ScrollArea className="h-full">
                    <div className="space-y-2 p-2.5">
                      {(tabGroups[tab] || []).map((group) => {
                        const collapsed = collapsedGroups[group.key] ?? false
                        return (
                          <div
                            key={group.key}
                            className="overflow-hidden rounded-xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900"
                          >
                            <button
                              type="button"
                              onClick={() => toggleGroup(group.key)}
                              className="flex w-full items-center justify-between bg-slate-50/70 px-3 py-2 text-left transition-colors hover:bg-slate-100/70 dark:bg-slate-800/40 dark:hover:bg-slate-800/70"
                            >
                              <div className="flex items-center gap-2">
                                {collapsed ? (
                                  <ChevronRight className="h-4 w-4" />
                                ) : (
                                  <ChevronDown className="h-4 w-4" />
                                )}
                                <span className="text-[18px] font-semibold leading-tight text-slate-900 dark:text-slate-100">
                                  {group.businessFieldName}
                                </span>
                                <Badge
                                  variant="outline"
                                  className="rounded-full px-2.5 text-xs"
                                >
                                  {groupStatus(group)}
                                </Badge>
                              </div>
                              <Badge
                                variant="secondary"
                                className="rounded-full px-2.5"
                              >
                                {group.fields.length}
                              </Badge>
                            </button>
                            {!collapsed && (
                              <div className="border-t border-slate-200 dark:border-slate-700">
                                <div className="grid grid-cols-[1.15fr_1fr_0.75fr_70px] gap-2 bg-slate-100/80 px-3 py-2 text-[19px] font-semibold text-slate-600 dark:bg-slate-700/60 dark:text-slate-200">
                                  <div>档案字段名称</div>
                                  <div>字段值</div>
                                  <div>是否准确</div>
                                  <div>排序</div>
                                </div>
                                {group.fields.map((field) => {
                                  return (
                                    <div
                                      key={field.id}
                                      className={cn(
                                        "grid grid-cols-[1.15fr_1fr_0.75fr_70px] gap-2 border-t border-slate-100 px-3 py-2.5 text-base dark:border-slate-700",
                                        selectedFieldId === field.id &&
                                          "bg-cyan-50/60 dark:bg-cyan-950/20",
                                      )}
                                    >
                                      <button
                                        type="button"
                                        onClick={() =>
                                          setSelectedFieldId(field.id)
                                        }
                                        className="break-words text-left text-[17px] font-medium leading-snug text-slate-900 hover:text-cyan-700 hover:underline dark:text-slate-100 dark:hover:text-cyan-300"
                                      >
                                        {field.sourceName}
                                      </button>
                                      <div className="break-words whitespace-pre-wrap text-[17px] leading-snug text-slate-700 dark:text-slate-200">
                                        {field.fieldValue || "-"}
                                      </div>
                                      <div className="flex gap-1.5">
                                        <button
                                          type="button"
                                          onClick={() => {
                                            setSelectedFieldId(field.id)
                                            updateDraftField(field.id, {
                                              reviewStatus: "confirmed",
                                              issueCategory: "",
                                              reviewNote: "",
                                            })
                                          }}
                                          className={cn(
                                            "rounded-md border px-3 py-1 text-base leading-none transition-colors",
                                            field.reviewStatus === "confirmed"
                                              ? "border-emerald-500 bg-emerald-50 text-emerald-700 dark:bg-emerald-500/15"
                                              : "border-slate-300 bg-white hover:bg-slate-50 dark:border-slate-600 dark:bg-slate-900 dark:hover:bg-slate-800",
                                          )}
                                        >
                                          是
                                        </button>
                                        <button
                                          type="button"
                                          onClick={() => {
                                            setSelectedFieldId(field.id)
                                            updateDraftField(field.id, {
                                              reviewStatus: "rejected",
                                            })
                                          }}
                                          className={cn(
                                            "rounded-md border px-3 py-1 text-base leading-none transition-colors",
                                            field.reviewStatus === "rejected"
                                              ? "border-rose-500 bg-rose-50 text-rose-700 dark:bg-rose-500/15"
                                              : "border-slate-300 bg-white hover:bg-slate-50 dark:border-slate-600 dark:bg-slate-900 dark:hover:bg-slate-800",
                                          )}
                                        >
                                          否
                                        </button>
                                      </div>
                                      <div className="text-[17px] font-medium text-slate-600 dark:text-slate-300">
                                        {field.fieldOrder}
                                      </div>
                                    </div>
                                  )
                                })}
                                {group.fields.some(
                                  (field) => field.reviewStatus === "rejected",
                                ) && (
                                  <div className="border-t border-slate-100 bg-slate-50/50 px-2.5 py-2 dark:border-slate-700 dark:bg-slate-900/50">
                                    {group.fields
                                      .filter(
                                        (field) =>
                                          field.reviewStatus === "rejected",
                                      )
                                      .map((field) => (
                                        <div
                                          key={`reject-${field.id}`}
                                          className="mb-2 rounded-lg border border-rose-200/70 bg-white p-2 shadow-sm dark:border-rose-800/60 dark:bg-slate-900"
                                        >
                                          <div className="mb-1 text-[17px] font-medium text-slate-700 dark:text-slate-200">
                                            {field.sourceName} 问题说明
                                          </div>
                                          <div className="grid grid-cols-[180px_1fr] gap-2">
                                            <Select
                                              value={
                                                field.issueCategory || undefined
                                              }
                                              onValueChange={(value) => {
                                                const category =
                                                  value as IssueCategory
                                                updateDraftField(field.id, {
                                                  reviewStatus: "rejected",
                                                  issueCategory: category,
                                                })
                                              }}
                                            >
                                              <SelectTrigger className="h-10 rounded-lg text-base dark:border-slate-600 dark:bg-slate-900">
                                                <SelectValue placeholder="问题分类" />
                                              </SelectTrigger>
                                              <SelectContent>
                                                {ISSUE_MAIN_CATEGORIES.map(
                                                  (option) => (
                                                    <SelectItem
                                                      key={option}
                                                      value={option}
                                                    >
                                                      {option}
                                                    </SelectItem>
                                                  ),
                                                )}
                                              </SelectContent>
                                            </Select>
                                            <Textarea
                                              value={field.reviewNote}
                                              onChange={(event) =>
                                                updateDraftField(field.id, {
                                                  reviewNote:
                                                    event.target.value,
                                                })
                                              }
                                              className="min-h-[44px] resize-y rounded-lg text-base dark:border-slate-600 dark:bg-slate-900"
                                              placeholder="备注说明"
                                            />
                                          </div>
                                        </div>
                                      ))}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        )
                      })}
                    </div>
                  </ScrollArea>
                </TabsContent>
              ))}
            </Tabs>

            <div className="border-t border-slate-200 bg-slate-50/80 p-2 dark:border-slate-700 dark:bg-slate-900/90">
              <div className="mb-1.5 grid grid-cols-2 gap-1.5 text-xs text-slate-600 dark:text-slate-300">
                <div className="rounded border border-slate-200 px-2 py-1 dark:border-slate-600">
                  业务: {draftBusiness?.businessNo || "-"}
                </div>
                <div className="rounded border border-slate-200 px-2 py-1 dark:border-slate-600">
                  字段数: {draftBusiness?.fields.length ?? 0}
                </div>
              </div>
              <div className="text-xs text-slate-500">
                标记“否”后需填写问题分类，备注说明选填。
              </div>
            </div>
          </aside>
        </section>
      </main>
    </div>
  )
}

export default ReviewWorkbenchPage
