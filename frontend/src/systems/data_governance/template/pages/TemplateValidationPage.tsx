/**
 * OCR 模板验证主页面
 * 整合所有子组件，实现完整的模板验证流程
 *
 * @module systems/data_governance/template/pages/TemplateValidationPage
 */

import { useCallback, useMemo, useState } from "react"
import { Card } from "@/components/ui/card"
import { ScrollArea } from "@/components/ui/scroll-area"
import { ArchiveSelector } from "../components/ArchiveSelector"
import { FieldConfiguration } from "../components/FieldConfiguration"
import { ImagePreview } from "../components/ImagePreview"
import { ModelSettings } from "../components/ModelSettings"
import { ResultViewer } from "../components/ResultViewer"
import { TemplateSaver } from "../components/TemplateSaver"
import type {
  Archive,
  ArchiveBatch,
  BusinessField,
  OcrResult,
  OcrReturnField,
  OcrTask,
  ProcessState,
  TemplateStatus,
} from "../types"
import { generateUserPrompt } from "../utils/promptGenerator"
import { toPinyin } from "../utils/pinyin"

/** 业务字段常量 */
const BUSINESS_FIELDS: BusinessField[] = [
  {
    id: "registration_date",
    name: "登记时间",
    type: "date",
    description: "不动产登记的登记时间，格式 YYYY-MM-DD。",
  },
  {
    id: "transaction_price",
    name: "交易价格",
    type: "number",
    description: "房屋交易合同中的总价，单位元。",
  },
  {
    id: "property_type",
    name: "房屋性质",
    type: "string",
    description:
      "结合盖章内容选择房屋性质；按 xx 价出售，请选择「房改房（xx 价）」；经济适用住房和按经济适用住房管理是两种类型，不要混淆。",
    isEnum: true,
    enumValues: [
      "房改房（成本价）",
      "房改房（优惠价）",
      "房改房（标准价）",
      "按经济适用住房管理",
      "经济适用住房",
    ],
  },
]

/** 档案批次模拟数据 */
const MOCK_BATCHES: ArchiveBatch[] = [
  { id: "batch-1", name: "2024年第一批" },
  { id: "batch-2", name: "2024年第二批" },
]

/** 档案模拟数据 */
const MOCK_ARCHIVES: Archive[] = [
  { id: "1", businessId: "2024-001", archiveType: "买卖合同", pages: 5, dataSourceId: "ds-1" },
  { id: "2", businessId: "2024-002", archiveType: "产权证", pages: 3, dataSourceId: "ds-1" },
  { id: "3", businessId: "2024-003", archiveType: "登记申请书", pages: 8, dataSourceId: "ds-1" },
]

/**
 * 创建默认字段映射
 */
function createDefaultMappings(fields: BusinessField[]): Record<string, OcrReturnField[]> {
  return fields.reduce<Record<string, OcrReturnField[]>>((acc, field) => {
    acc[field.id] = [
      { id: `${field.id}-1`, label: field.name, jsonKey: toPinyin(field.name) },
    ]
    return acc
  }, {})
}

/**
 * 模块配置
 */
const MODULES = [
  { key: "archive", label: "档案选择", component: ArchiveSelector },
  { key: "field", label: "字段设置", component: FieldConfiguration },
  { key: "model", label: "模型设置", component: ModelSettings },
  { key: "result", label: "处理结果", component: ResultViewer },
  { key: "save", label: "保存模板", component: TemplateSaver },
] as const

type ModuleKey = (typeof MODULES)[number]["key"]

/**
 * OCR 模板验证主页面
 */
export function TemplateValidationPage() {
  // ===== 档案选择状态 =====
  const [uploadMode, setUploadMode] = useState<"existing" | "upload">("existing")
  const [archiveBatches] = useState<ArchiveBatch[]>(MOCK_BATCHES)
  const [selectedBatchId, setSelectedBatchId] = useState("")
  const [selectedArchiveType, setSelectedArchiveType] = useState("")
  const [archiveKeyword, setArchiveKeyword] = useState("")
  const [archives, setArchives] = useState<Archive[]>(MOCK_ARCHIVES)
  const [archivePage, setArchivePage] = useState(1)
  const [archiveTotal, setArchiveTotal] = useState(3)
  const [archiveTotalPages, setArchiveTotalPages] = useState(1)
  const [selectedArchiveId, setSelectedArchiveId] = useState("")
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([])
  const [uploadDragOver, setUploadDragOver] = useState(false)
  const [uploadArchiveType, setUploadArchiveType] = useState("")

  // ===== 字段配置状态 =====
  const [selectedFieldIds, setSelectedFieldIds] = useState<string[]>(
    BUSINESS_FIELDS.slice(0, 3).map((f) => f.id)
  )
  const [fieldMappings, setFieldMappings] = useState<Record<string, OcrReturnField[]>>(
    createDefaultMappings(BUSINESS_FIELDS)
  )
  const [expandedFieldIds, setExpandedFieldIds] = useState<Set<string>>(
    new Set(BUSINESS_FIELDS.map((f) => f.id))
  )

  // ===== 模型设置状态 =====
  const [ocrModel, setOcrModel] = useState("本地多模态模型")
  const [systemPrompt, setSystemPrompt] = useState(
    `## Role 你是一位有多年经验的 OCR 识别专家\n## Goal 需要通过给定的内容按照 JSON SCHEMA 要求输出结果\n## Rule 生成时，请遵循 json schema 中的 description 和 pattern 的指引；严禁输出没有指明的内容，严禁编造不存在的值`
  )
  const [userPrompt, setUserPrompt] = useState(generateUserPrompt(BUSINESS_FIELDS.slice(0, 3)))

  // ===== 结果查看状态 =====
  const [task, setTask] = useState<OcrTask | null>(null)
  const [result, setResult] = useState<OcrResult | null>(null)
  const [processState, setProcessState] = useState<ProcessState>("idle")
  const [progress, setProgress] = useState(0)
  const [currentStep, setCurrentStep] = useState("正在处理...")
  const [estimatedTime, setEstimatedTime] = useState(0)
  const [satisfactionRating, setSatisfactionRating] = useState<
    "satisfied" | "neutral" | "unsatisfied" | undefined
  >()
  const [satisfactionFeedback, setSatisfactionFeedback] = useState("")

  // ===== 图片预览状态 =====
  const [previewPage, setPreviewPage] = useState(1)
  const [zoom, setZoom] = useState(1)
  const [rotation, setRotation] = useState(0)
  const [showAnnotations, setShowAnnotations] = useState(true)

  // ===== 模板保存状态 =====
  const [templateName, setTemplateName] = useState("买卖合同 OCR 模板 v1.0")
  const [templateStatus, setTemplateStatus] = useState<TemplateStatus>("draft")
  const [changeDescription, setChangeDescription] = useState("")

  // ===== UI 状态 =====
  const [expandedModules, setExpandedModules] = useState<Set<ModuleKey>>(
    new Set(MODULES.map((m) => m.key))
  )

  // ===== 计算属性 =====
  const selectedFields = useMemo(
    () => BUSINESS_FIELDS.filter((field) => selectedFieldIds.includes(field.id)),
    [selectedFieldIds]
  )

  const selectedArchive = useMemo(
    () => archives.find((item) => item.id === selectedArchiveId) ?? null,
    [archives, selectedArchiveId]
  )

  const previewTotalPages = useMemo(
    () =>
      uploadMode === "upload"
        ? Math.max(1, uploadedFiles.length)
        : selectedArchive?.pages ?? 1,
    [uploadMode, uploadedFiles.length, selectedArchive]
  )

  // ===== 回调函数 =====

  /** 加载档案 */
  const loadArchives = useCallback((page = 1) => {
    // 模拟 API 调用
    setArchivePage(page)
    setArchives(MOCK_ARCHIVES)
    setArchiveTotal(3)
    setArchiveTotalPages(1)
  }, [])

  /** 重置档案搜索 */
  const resetArchiveSearch = useCallback(() => {
    setSelectedBatchId("")
    setSelectedArchiveType("")
    setArchiveKeyword("")
    loadArchives(1)
  }, [loadArchives])

  /** 切换字段选择 */
  const toggleFieldSelection = useCallback((fieldId: string) => {
    setSelectedFieldIds((prev) => {
      const newIds = prev.includes(fieldId) ? prev.filter((id) => id !== fieldId) : [...prev, fieldId]
      // 更新用户提示词
      const newFields = BUSINESS_FIELDS.filter((f) => newIds.includes(f.id))
      setUserPrompt(generateUserPrompt(newFields))
      return newIds
    })
  }, [])

  /** 添加字段映射 */
  const addMapping = useCallback((fieldId: string) => {
    setFieldMappings((prev) => {
      const list = [...(prev[fieldId] ?? [])]
      list.push({
        id: `${fieldId}-${Date.now()}`,
        label: "新字段",
        jsonKey: "新字段",
      })
      return { ...prev, [fieldId]: list }
    })
  }, [])

  /** 删除字段映射 */
  const removeMapping = useCallback((fieldId: string, mappingId: string) => {
    setFieldMappings((prev) => ({
      ...prev,
      [fieldId]: (prev[fieldId] ?? []).filter((m) => m.id !== mappingId),
    }))
  }, [])

  /** 移动字段映射 */
  const moveMapping = useCallback(
    (fieldId: string, mappingId: string, direction: "up" | "down") => {
      setFieldMappings((prev) => {
        const list = [...(prev[fieldId] ?? [])]
        const idx = list.findIndex((m) => m.id === mappingId)
        if (idx < 0) return prev
        const newIdx = direction === "up" ? idx - 1 : idx + 1
        if (newIdx < 0 || newIdx >= list.length) return prev
        ;[list[idx], list[newIdx]] = [list[newIdx], list[idx]]
        return { ...prev, [fieldId]: list }
      })
    },
    []
  )

  /** 更新字段映射 */
  const updateMapping = useCallback(
    (fieldId: string, mappingId: string, patch: Partial<OcrReturnField>) => {
      setFieldMappings((prev) => ({
        ...prev,
        [fieldId]: (prev[fieldId] ?? []).map((mapping) =>
          mapping.id === mappingId ? { ...mapping, ...patch } : mapping
        ),
      }))
    },
    []
  )

  /** 切换字段展开状态 */
  const toggleExpand = useCallback((fieldId: string) => {
    setExpandedFieldIds((prev) => {
      const next = new Set(prev)
      if (next.has(fieldId)) {
        next.delete(fieldId)
      } else {
        next.add(fieldId)
      }
      return next
    })
  }, [])

  /** 执行 OCR */
  const executeOcr = useCallback(async () => {
    setProcessState("loading")
    setProgress(0)
    setResult(null)

    // 模拟进度
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval)
          setProcessState("success")
          setResult({
            fields: selectedFields.map((f) => ({
              name: f.name,
              value: f.type === "number" ? 5800000 : "2024-01-15",
              confidence: 0.95,
            })),
            rawJson: {
              登记时间: "2024-01-15",
              交易价格: 5800000,
              房屋性质: "房改房（成本价）",
            },
          })
          return 100
        }
        setCurrentStep(prev < 30 ? "正在理解档案结构..." : prev < 60 ? "调用 OCR 模型识别..." : "处理识别结果...")
        setEstimatedTime(Math.max(0, Math.round((100 - prev) / 10)))
        return prev + 10
      })
    }, 500)

    // 模拟任务创建
    setTask({
      id: `task-${Date.now()}`,
      status: "PROCESSING",
      queueName: "ocr.normal",
      progress: 0,
    })
  }, [selectedFields])

  /** 保存模板 */
  const saveTemplate = useCallback(() => {
    console.log("保存模板:", {
      name: templateName,
      status: templateStatus,
      description: changeDescription,
      fields: selectedFields,
      model: ocrModel,
    })
    alert("模板保存成功！")
  }, [templateName, templateStatus, changeDescription, selectedFields, ocrModel])

  /** 保存并测试 */
  const saveAndTest = useCallback(() => {
    saveTemplate()
    executeOcr()
  }, [saveTemplate, executeOcr])

  /** 提交满意度反馈 */
  const submitFeedback = useCallback(() => {
    console.log("提交反馈:", {
      rating: satisfactionRating,
      feedback: satisfactionFeedback,
    })
    alert("反馈提交成功！")
  }, [satisfactionRating, satisfactionFeedback])

  /** 添加上传文件 */
  const addFiles = useCallback((files: File[]) => {
    setUploadedFiles((prev) => [...prev, ...files].slice(0, 10))
  }, [])

  /** 移除上传文件 */
  const removeFile = useCallback((index: number) => {
    setUploadedFiles((prev) => prev.filter((_, i) => i !== index))
  }, [])

  /** 切换模块展开状态 */
  const toggleModule = useCallback((key: ModuleKey) => {
    setExpandedModules((prev) => {
      const next = new Set(prev)
      if (next.has(key)) {
        next.delete(key)
      } else {
        next.add(key)
      }
      return next
    })
  }, [])

  /** 旋转图片 */
  const rotateImage = useCallback(() => {
    setRotation((prev) => (prev + 90) % 360)
  }, [])

  // ===== 渲染 =====
  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
      <header className="h-14 bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-400 dark:text-slate-500 font-bold">业务治理</span>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">OCR 模板验证</span>
        </div>
      </header>

      {/* 主内容区 */}
      <div className="flex-1 flex gap-3 p-4 overflow-hidden">
        {/* 左侧配置面板 */}
        <div className="w-1/2 overflow-y-auto pr-1 space-y-2 scrollbar-thin scrollbar-thumb-slate-200">
          <ScrollArea className="h-full">
            {/* 模块 1: 档案选择 */}
            {expandedModules.has("archive") && (
              <ArchiveSelector
                archiveBatches={archiveBatches}
                archives={archives}
                archiveTotal={archiveTotal}
                archivePage={archivePage}
                archiveTotalPages={archiveTotalPages}
                selectedArchiveId={selectedArchiveId}
                selectedArchiveType={selectedArchiveType}
                selectedBatchId={selectedBatchId}
                archiveKeyword={archiveKeyword}
                uploadMode={uploadMode}
                uploadArchiveType={uploadArchiveType}
                uploadedFiles={uploadedFiles}
                uploadDragOver={uploadDragOver}
                onLoadArchives={loadArchives}
                onResetSearch={resetArchiveSearch}
                onSelectArchive={setSelectedArchiveId}
                onSetUploadMode={setUploadMode}
                onSetBatchId={setSelectedBatchId}
                onSetArchiveType={setSelectedArchiveType}
                onSetKeyword={setArchiveKeyword}
                onSetUploadArchiveType={setUploadArchiveType}
                onSetDragOver={setUploadDragOver}
                onAddFiles={addFiles}
                onRemoveFile={removeFile}
              />
            )}

            {/* 模块 2: 字段配置 */}
            {expandedModules.has("field") && (
              <FieldConfiguration
                businessFields={BUSINESS_FIELDS}
                selectedFieldIds={selectedFieldIds}
                fieldMappings={fieldMappings}
                expandedFieldIds={expandedFieldIds}
                onToggleField={toggleFieldSelection}
                onAddMapping={addMapping}
                onRemoveMapping={removeMapping}
                onMoveMapping={moveMapping}
                onUpdateMapping={updateMapping}
                onToggleExpand={toggleExpand}
              />
            )}

            {/* 模块 3: 模型设置 */}
            {expandedModules.has("model") && (
              <ModelSettings
                ocrModel={ocrModel}
                systemPrompt={systemPrompt}
                userPrompt={userPrompt}
                onSetOcrModel={setOcrModel}
                onSetSystemPrompt={setSystemPrompt}
                onSetUserPrompt={setUserPrompt}
              />
            )}

            {/* 模块 4: 结果查看 */}
            {expandedModules.has("result") && (
              <ResultViewer
                processState={processState}
                progress={progress}
                currentStep={currentStep}
                estimatedTime={estimatedTime}
                result={result}
                satisfactionRating={satisfactionRating}
                satisfactionFeedback={satisfactionFeedback}
                onExecute={executeOcr}
                onSetSatisfactionRating={setSatisfactionRating}
                onSetSatisfactionFeedback={setSatisfactionFeedback}
                onSubmitFeedback={submitFeedback}
              />
            )}

            {/* 模块 5: 模板保存 */}
            {expandedModules.has("save") && (
              <TemplateSaver
                templateName={templateName}
                templateStatus={templateStatus}
                changeDescription={changeDescription}
                fieldCount={selectedFields.length}
                archiveType={uploadMode === "upload" ? uploadArchiveType : selectedArchive?.archiveType ?? ""}
                onSetTemplateName={setTemplateName}
                onSetTemplateStatus={setTemplateStatus}
                onSetChangeDescription={setChangeDescription}
                onSave={saveTemplate}
                onSaveAndTest={saveAndTest}
              />
            )}
          </ScrollArea>
        </div>

        {/* 右侧预览区域 */}
        <div className="w-1/2 flex flex-col gap-3">
          {/* 上方：图片预览 */}
          <Card className="flex-1 overflow-hidden">
            <ImagePreview
              imageUrl={selectedArchiveId ? "/api/placeholder/800/600" : undefined}
              currentPage={previewPage}
              totalPages={previewTotalPages}
              zoom={zoom}
              rotation={rotation}
              showAnnotations={showAnnotations}
              annotations={[
                {
                  id: "1",
                  label: "登记时间",
                  confidence: 0.95,
                  bbox: { x: 0.15, y: 0.25, width: 0.2, height: 0.05 },
                },
                {
                  id: "2",
                  label: "交易价格",
                  confidence: 0.88,
                  bbox: { x: 0.5, y: 0.4, width: 0.15, height: 0.05 },
                },
              ]}
              imageWidth={800}
              imageHeight={600}
              onPrevPage={() => setPreviewPage((p) => Math.max(1, p - 1))}
              onNextPage={() => setPreviewPage((p) => Math.min(previewTotalPages, p + 1))}
              onZoom={setZoom}
              onRotate={rotateImage}
              onToggleAnnotations={() => setShowAnnotations((v) => !v)}
            />
          </Card>

          {/* 下方：结果预览（简化版） */}
          <Card className="h-1/3 overflow-hidden">
            <div className="p-3 border-b border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800">
              <h4 className="text-xs font-bold text-slate-700 dark:text-slate-200">
                识别结果预览
              </h4>
            </div>
            <div className="p-3 text-xs text-slate-500">
              {result ? (
                <div className="space-y-1">
                  {result.fields.map((field, i) => (
                    <div key={i} className="flex justify-between">
                      <span>{field.name}:</span>
                      <span className="font-medium">{String(field.value)}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p>执行提取后将在此显示识别结果</p>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}
