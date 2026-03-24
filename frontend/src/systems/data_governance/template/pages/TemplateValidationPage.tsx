/**
 * OCR 模板验证主页面
 * 整合所有子组件，实现完整的模板验证流程
 *
 * @module systems/data_governance/template/pages/TemplateValidationPage
 */

import { useCallback, useEffect, useMemo, useState } from "react"
import { Card } from "@/components/ui/card"
import { ScrollArea } from "@/components/ui/scroll-area"
import { ArchiveSelector } from "../components/ArchiveSelector"
import { FieldConfiguration } from "../components/FieldConfiguration"
import { ImagePreview } from "../components/ImagePreview"
import { ModelSettings } from "../components/ModelSettings"
import { ResultViewer } from "../components/ResultViewer"
import { TemplateSaver } from "../components/TemplateSaver"
import { archiveApi, ocrApi } from "../api"
import type { ArchiveBatchResponse, ArchiveResponse } from "../api/types"
import type {
  OcrTemplateCreate,
  OcrTemplateUpdate,
  SatisfactionRating,
} from "../api/ocr-types"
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
 * API 类型转换为本地类型
 */
function convertBatch(apiBatch: ArchiveBatchResponse): ArchiveBatch {
  return {
    id: String(apiBatch.id),
    name: apiBatch.batch_name,
  }
}

function convertArchive(apiArchive: ArchiveResponse): Archive {
  return {
    id: String(apiArchive.id),
    businessId: apiArchive.business_id,
    archiveType: apiArchive.archive_type,
    pages: apiArchive.page_count,
    dataSourceId: String(apiArchive.division_id),
  }
}

/**
 * OCR 模板验证主页面
 */
export function TemplateValidationPage() {
  // ===== 档案选择状态 =====
  const [uploadMode, setUploadMode] = useState<"existing" | "upload">("existing")
  const [archiveBatches, setArchiveBatches] = useState<ArchiveBatch[]>([])
  const [selectedBatchId, setSelectedBatchId] = useState("")
  const [selectedArchiveType, setSelectedArchiveType] = useState("")
  const [archiveKeyword, setArchiveKeyword] = useState("")
  const [archives, setArchives] = useState<Archive[]>([])
  const [archivePage, setArchivePage] = useState(1)
  const [archiveTotal, setArchiveTotal] = useState(0)
  const [archiveTotalPages, setArchiveTotalPages] = useState(1)
  const [selectedArchiveId, setSelectedArchiveId] = useState("")
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([])
  const [uploadDragOver, setUploadDragOver] = useState(false)
  const [uploadArchiveType, setUploadArchiveType] = useState("")

  // ===== 加载状态 =====
  const [loadingBatches, setLoadingBatches] = useState(false)
  const [loadingArchives, setLoadingArchives] = useState(false)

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
  const [validationId, setValidationId] = useState<string | null>(null)

  // ===== 图片预览状态 =====
  const [previewPage, setPreviewPage] = useState(1)
  const [zoom, setZoom] = useState(1)
  const [rotation, setRotation] = useState(0)
  const [showAnnotations, setShowAnnotations] = useState(true)

  // ===== 模板保存状态 =====
  const [templateName, setTemplateName] = useState("买卖合同 OCR 模板 v1.0")
  const [templateStatus, setTemplateStatus] = useState<TemplateStatus>("draft")
  const [changeDescription, setChangeDescription] = useState("")
  const [currentTemplateId, setCurrentTemplateId] = useState<string | null>(null)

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

  // ===== 初始化加载 =====
  useEffect(() => {
    loadBatches()
  }, [])

  // ===== 批次变化时加载档案 =====
  useEffect(() => {
    if (selectedBatchId) {
      loadArchives(1)
    }
  }, [selectedBatchId])

  // ===== 加载档案批次 =====
  const loadBatches = useCallback(async () => {
    setLoadingBatches(true)
    try {
      const response = await archiveApi.listBatches({ page_size: 100 })
      setArchiveBatches(response.items.map(convertBatch))
    } catch (error) {
      console.error("加载批次失败:", error)
    } finally {
      setLoadingBatches(false)
    }
  }, [])

  // ===== 加载档案 =====
  const loadArchives = useCallback(async (page = 1) => {
    setLoadingArchives(true)
    try {
      const response = await archiveApi.listArchives({
        page,
        page_size: 20,
        batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
        archive_type: selectedArchiveType || undefined,
      })
      setArchives(response.items.map(convertArchive))
      setArchivePage(page)
      setArchiveTotal(response.total)
      setArchiveTotalPages(response.total_pages)
    } catch (error) {
      console.error("加载档案失败:", error)
    } finally {
      setLoadingArchives(false)
    }
  }, [selectedBatchId, selectedArchiveType])

  // ===== 重置档案搜索 =====
  const resetArchiveSearch = useCallback(() => {
    setSelectedBatchId("")
    setSelectedArchiveType("")
    setArchiveKeyword("")
    setSelectedArchiveId("")
    loadArchives(1)
  }, [loadArchives])

  // ===== 切换字段选择 =====
  const toggleFieldSelection = useCallback((fieldId: string) => {
    setSelectedFieldIds((prev) => {
      const newIds = prev.includes(fieldId) ? prev.filter((id) => id !== fieldId) : [...prev, fieldId]
      // 更新用户提示词
      const newFields = BUSINESS_FIELDS.filter((f) => newIds.includes(f.id))
      setUserPrompt(generateUserPrompt(newFields))
      return newIds
    })
  }, [])

  // ===== 添加字段映射 =====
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

  // ===== 删除字段映射 =====
  const removeMapping = useCallback((fieldId: string, mappingId: string) => {
    setFieldMappings((prev) => ({
      ...prev,
      [fieldId]: (prev[fieldId] ?? []).filter((m) => m.id !== mappingId),
    }))
  }, [])

  // ===== 移动字段映射 =====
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

  // ===== 更新字段映射 =====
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

  // ===== 切换字段展开状态 =====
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

  // ===== 执行 OCR =====
  const executeOcr = useCallback(async () => {
    if (!selectedArchiveId && uploadedFiles.length === 0) {
      alert("请先选择档案或上传文件")
      return
    }

    setProcessState("loading")
    setProgress(0)
    setResult(null)
    setCurrentStep("正在提交验证任务...")
    setValidationId(null)

    try {
      // 构建 output_schema
      const outputSchema: Record<string, unknown> = {}
      selectedFields.forEach((field) => {
        outputSchema[field.id] = {
          type: field.type,
          description: field.description,
          enum: field.enumValues,
        }
      })

      let templateId = currentTemplateId

      // 如果有已保存的模板，先更新
      if (templateId) {
        await ocrApi.updateTemplate(templateId, {
          name: templateName,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
          change_description: "验证测试",
        } as OcrTemplateUpdate)
      } else {
        // 创建新模板
        const createResponse = await ocrApi.createTemplate({
          name: templateName,
          archive_type: uploadMode === "upload" ? uploadArchiveType : selectedArchive?.archiveType ?? "",
          model_name: ocrModel,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateCreate)

        if (createResponse.data?.template_id) {
          templateId = createResponse.data.template_id as string
          setCurrentTemplateId(templateId)
        }
      }

      if (!templateId) {
        throw new Error("模板创建失败")
      }

      setCurrentStep("正在创建验证任务...")

      // 创建验证任务
      const validationResponse = await ocrApi.createValidation({
        template_id: templateId,
        archive_id: selectedArchiveId || undefined,
      })

      if (!validationResponse.data?.validation_id) {
        throw new Error("验证创建失败")
      }

      const vId = validationResponse.data.validation_id as string
      const tId = validationResponse.data.task_id as string
      setValidationId(vId)

      setCurrentStep("正在等待 OCR 处理结果...")

      // 轮询验证状态
      const pollInterval = setInterval(async () => {
        try {
          const validation = await ocrApi.getValidation(vId)

          // 更新进度
          setProgress(validation.progress)
          setCurrentStep(
            validation.progress < 30
              ? "正在理解档案结构..."
              : validation.progress < 60
                ? "调用 OCR 模型识别..."
                : validation.progress < 100
                  ? "处理识别结果..."
                  : "识别完成"
          )

          // 检查是否完成
          if (validation.status === "success" || validation.status === "failed") {
            clearInterval(pollInterval)

            if (validation.status === "success" && validation.ocr_result_json) {
              setProgress(100)
              setProcessState("success")
              setCurrentStep("识别完成")

              // 转换结果
              const ocrResult = validation.ocr_result_json
              const fields = Object.entries(ocrResult).map(([key, value]) => ({
                name: key,
                value: String(value),
                confidence: 0.95, // TODO: 从后端获取真实置信度
              }))

              setResult({
                fields,
                rawJson: ocrResult as Record<string, unknown>,
              })

              setTask({
                id: tId,
                status: "SUCCESS",
                queueName: "ocr.normal",
                progress: 100,
              })
            } else if (validation.status === "failed") {
              setProcessState("error")
              setCurrentStep("OCR 处理失败")
              alert("OCR 处理失败，请重试")
            }
          }
        } catch (error) {
          console.error("轮询验证状态失败:", error)
        }
      }, 2000)

      // 10 分钟超时
      setTimeout(() => {
        clearInterval(pollInterval)
        if (processState === "loading") {
          setProcessState("error")
          setCurrentStep("处理超时")
          alert("处理超时，请重试")
        }
      }, 600000)

    } catch (error) {
      console.error("OCR 执行失败:", error)
      setProcessState("idle")
      alert("OCR 执行失败，请重试")
    }
  }, [
    selectedArchiveId,
    uploadedFiles,
    selectedFields,
    currentTemplateId,
    templateName,
    systemPrompt,
    userPrompt,
    ocrModel,
    uploadMode,
    uploadArchiveType,
    selectedArchive,
    processState,
  ])

  // ===== 保存模板 =====
  const saveTemplate = useCallback(async () => {
    try {
      const outputSchema: Record<string, unknown> = {}
      selectedFields.forEach((field) => {
        outputSchema[field.id] = {
          type: field.type,
          description: field.description,
          enum: field.enumValues,
        }
      })

      if (currentTemplateId) {
        await ocrApi.updateTemplate(currentTemplateId, {
          name: templateName,
          description: changeDescription,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateUpdate)
        alert("模板更新成功！")
      } else {
        const response = await ocrApi.createTemplate({
          name: templateName,
          archive_type: uploadMode === "upload" ? uploadArchiveType : selectedArchive?.archiveType ?? "",
          description: changeDescription,
          model_name: ocrModel,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateCreate)

        if (response.data?.template_id) {
          setCurrentTemplateId(response.data.template_id as string)
        }
        alert("模板创建成功！")
      }
    } catch (error) {
      console.error("保存模板失败:", error)
      alert("保存失败，请重试")
    }
  }, [
    selectedFields,
    currentTemplateId,
    templateName,
    changeDescription,
    systemPrompt,
    userPrompt,
    ocrModel,
    uploadMode,
    uploadArchiveType,
    selectedArchive,
  ])

  // ===== 保存并测试 =====
  const saveAndTest = useCallback(() => {
    saveTemplate()
    setTimeout(() => executeOcr(), 500)
  }, [saveTemplate, executeOcr])

  // ===== 提交满意度反馈 =====
  const submitFeedback = useCallback(async () => {
    if (!task?.id) return
    try {
      // 从任务ID提取验证ID（实际应该从验证API获取）
      await ocrApi.submitFeedback(
        task.id,
        satisfactionRating as SatisfactionRating,
        satisfactionFeedback
      )
      alert("反馈提交成功！")
    } catch (error) {
      console.error("提交反馈失败:", error)
      alert("提交失败，请重试")
    }
  }, [task, satisfactionRating, satisfactionFeedback])

  // ===== 添加上传文件 =====
  const addFiles = useCallback((files: File[]) => {
    setUploadedFiles((prev) => [...prev, ...files].slice(0, 10))
  }, [])

  // ===== 移除上传文件 =====
  const removeFile = useCallback((index: number) => {
    setUploadedFiles((prev) => prev.filter((_, i) => i !== index))
  }, [])

  // ===== 切换模块展开状态 =====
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

  // ===== 旋转图片 =====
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
