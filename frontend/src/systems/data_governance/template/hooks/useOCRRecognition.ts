/**
 * OCR 识别 Hook
 * 管理 OCR 执行、状态轮询和结果处理
 *
 * @module systems/data_governance/template/hooks/useOCRRecognition
 */

import { useCallback, useRef } from "react"
import { toast } from "sonner"
import { archiveApi, ocrApi } from "../api"
import type { SatisfactionRating } from "../api/ocr-types"
import { useTemplateStore } from "../stores/templateStore"
import type { OcrResult } from "../types"
import { buildTemplateOutputSchema } from "../utils/outputSchema"
import {
  buildTemplateCreatePayload,
  buildTemplateUpdatePayload,
} from "../utils/templatePayload"

function normalizeFieldValue(value: unknown): string | number | boolean {
  if (
    typeof value === "string" ||
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return value
  }

  if (value && typeof value === "object") {
    return (value as { text?: string }).text ?? JSON.stringify(value)
  }

  return ""
}

function normalizeFieldStatus(
  value: string | number | boolean,
  confidence: number,
): "success" | "low_confidence" | "empty" {
  if (value === "") {
    return "empty"
  }

  return confidence >= 0.8 ? "success" : "low_confidence"
}

function normalizeBBox(rawBBox: unknown, fallbackPage?: number) {
  if (!rawBBox) {
    return undefined
  }

  // 数组格式 [x1, y1, x2, y2] → 转为对象格式
  if (Array.isArray(rawBBox) && rawBBox.length === 4) {
    const [x1, y1, x2, y2] = rawBBox
    if (
      typeof x1 !== "number" ||
      typeof y1 !== "number" ||
      typeof x2 !== "number" ||
      typeof y2 !== "number"
    ) {
      return undefined
    }
    const width = x2 - x1
    const height = y2 - y1
    if (width <= 0 || height <= 0) {
      return undefined
    }
    return {
      x: x1,
      y: y1,
      width,
      height,
      page: typeof fallbackPage === "number" ? fallbackPage : undefined,
    }
  }

  if (typeof rawBBox !== "object") {
    return undefined
  }

  const bbox = rawBBox as Record<string, unknown>
  const x = typeof bbox.x === "number" ? bbox.x : undefined
  const y = typeof bbox.y === "number" ? bbox.y : undefined
  const width = typeof bbox.width === "number" ? bbox.width : undefined
  const height = typeof bbox.height === "number" ? bbox.height : undefined

  if (
    x === undefined ||
    y === undefined ||
    width === undefined ||
    height === undefined
  ) {
    return undefined
  }

  // 零面积 bbox 视为无效，触发 fallback 到 collection 级标注
  if (width <= 0 || height <= 0) {
    return undefined
  }

  const page =
    typeof bbox.page === "number"
      ? bbox.page
      : typeof fallbackPage === "number"
        ? fallbackPage
        : undefined

  return { x, y, width, height, page }
}

/** 从新格式的分组结果中提取字段列表 */
function extractGroupedOcrFields(
  ocrResult: Record<string, unknown>,
): Array<{
  name: string
  value: string | number | boolean
  confidence: number
  sourceFieldName?: string
  bbox?: { x: number; y: number; width: number; height: number; page?: number }
  page: number
  status: "success" | "low_confidence" | "empty"
}> {
  const fields: Array<{
    name: string
    value: string | number | boolean
    confidence: number
    sourceFieldName?: string
    bbox?: { x: number; y: number; width: number; height: number; page?: number }
    page: number
    status: "success" | "low_confidence" | "empty"
  }> = []

  for (const [, groupValue] of Object.entries(ocrResult)) {
    // 每个分组是数组
    if (!Array.isArray(groupValue)) continue
    for (const record of groupValue) {
      if (!record || typeof record !== "object") continue
      for (const [fieldName, fieldValue] of Object.entries(
        record as Record<string, unknown>,
      )) {
        if (!fieldValue || typeof fieldValue !== "object") continue
        const fv = fieldValue as Record<string, unknown>
        // 检测 {name, value, bbox, page} 结构
        if (!("value" in fv)) continue

        const value = normalizeFieldValue(fv.value)
        const page = typeof fv.page === "number" ? fv.page : 1
        const bbox = normalizeBBox(fv.bbox, page)

        fields.push({
          name: fieldName,
          value,
          confidence: 0.95,
          bbox,
          page,
          status: normalizeFieldStatus(value, 0.95),
        })
      }
    }
  }

  // 如果没有匹配到任何字段，回退到旧的扁平格式
  if (fields.length === 0) {
    return Object.entries(ocrResult).map(([key, value]) => ({
      name: key,
      value: normalizeFieldValue(value),
      confidence: 0.95,
      page: 1,
      status: normalizeFieldStatus(normalizeFieldValue(value), 0.95),
    }))
  }

  return fields
}

function parseOcrResult(rawResult: unknown): OcrResult | null {
  if (!rawResult || typeof rawResult !== "object") {
    return null
  }

  const ocrResult = rawResult as Record<string, unknown>
  const ocrFields = Array.isArray(ocrResult.fields)
    ? (ocrResult.fields as Array<Record<string, unknown>>)
    : []
  const bboxCandidates = Array.isArray(ocrResult.bboxes)
    ? (ocrResult.bboxes as Array<Record<string, unknown>>)
    : []

  const fields =
    ocrFields.length > 0
      ? ocrFields.map((field, index) => {
          const fieldName =
            typeof field.field_name === "string"
              ? field.field_name
              : typeof field.name === "string"
                ? field.name
                : `field_${index + 1}`
          const page =
            typeof field.page === "number"
              ? field.page
              : typeof field.page_number === "number"
                ? field.page_number
                : 1
          const bboxFromField = normalizeBBox(
            field.field_bbox ?? field.bbox,
            page,
          )
          const bboxFromCollection = normalizeBBox(
            bboxCandidates.find((candidate) => {
              const candidateField =
                typeof candidate.field === "string"
                  ? candidate.field
                  : typeof candidate.field_name === "string"
                    ? candidate.field_name
                    : undefined
              return candidateField === fieldName
            }),
            page,
          )
          const value = normalizeFieldValue(field.field_value ?? field.value)
          const confidence =
            typeof field.confidence === "number" ? field.confidence : 0.95
          const sourceFieldName =
            typeof field.source_field_name === "string"
              ? field.source_field_name
              : typeof field.source_field_id === "string"
                ? field.source_field_id
                : undefined

          return {
            name: fieldName,
            value,
            confidence,
            sourceFieldName,
            bbox: bboxFromField ?? bboxFromCollection,
            page,
            status: normalizeFieldStatus(value, confidence),
          }
        })
      : extractGroupedOcrFields(ocrResult)

  return {
    fields,
    rawJson: ocrResult,
  }
}

/** 验证状态存储 key */
const VALIDATION_STATE_KEY = "ocr_validation_state"

/** 验证状态数据结构 */
interface ValidationState {
  validationId: string
  taskId: string
  templateId?: string
  savedAt: string
}

/** 保存验证状态到 sessionStorage */
function saveValidationState(state: ValidationState): void {
  try {
    sessionStorage.setItem(VALIDATION_STATE_KEY, JSON.stringify(state))
  } catch (error) {
    console.error("保存验证状态失败:", error)
  }
}

/** 从 sessionStorage 获取验证状态 */
function getValidationState(): ValidationState | null {
  try {
    const saved = sessionStorage.getItem(VALIDATION_STATE_KEY)
    if (!saved) return null
    return JSON.parse(saved) as ValidationState
  } catch {
    return null
  }
}

/** 清除 sessionStorage 中的验证状态 */
function clearValidationState(): void {
  try {
    sessionStorage.removeItem(VALIDATION_STATE_KEY)
  } catch (error) {
    console.error("清除验证状态失败:", error)
  }
}

/** 检查验证状态是否过期（超过 30 分钟） */
function isValidationStateExpired(state: ValidationState): boolean {
  const savedTime = new Date(state.savedAt).getTime()
  const now = Date.now()
  const THIRTY_MINUTES = 30 * 60 * 1000
  return now - savedTime > THIRTY_MINUTES
}

/**
 * OCR 识别 Hook
 *
 * @example
 * ```tsx
 * function ResultSection() {
 *   const {
 *     executeOcr,
 *     submitFeedback,
 *     processState,
 *     progress,
 *     currentStep,
 *     result,
 *   } = useOCRRecognition()
 *
 *   return <ResultViewer {...} />
 * }
 * ```
 */
export function useOCRRecognition() {
  const store = useTemplateStore()

  const {
    currentTemplateId,
    processState,
    task,
    result,
    validationId,
    setTask,
    setResult,
    setProcessState,
    setProgress,
    setCurrentStep,
    setValidationId,
    setSatisfactionRating,
    setSatisfactionFeedback,
    setValidationError,
  } = store

  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  /** 清理轮询 */
  const clearPolling = useCallback(() => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current)
      pollIntervalRef.current = null
    }
  }, [])

  /** 执行 OCR */
  const executeOcr = useCallback(async () => {
    // 从 store 读取最新状态，避免闭包 stale 值问题
    const {
      uploadMode: currentMode,
      uploadArchiveType: currentArchiveType,
      selectedArchiveId: currentArchiveId,
      uploadedFiles: currentFiles,
      selectedFieldIds,
      ocrModel,
      systemPrompt,
      userPrompt,
      templateName,
    } = useTemplateStore.getState()

    // ===== 1. 档案类型校验 =====
    // upload 模式需要档案类别，existing 模式需要从已有档案获取
    if (currentMode === "upload" && !currentArchiveType) {
      setValidationError({
        section: "archive",
        message: "请先选择档案类别",
        targetSelector: "#select-upload-archive-type",
      })
      toast.error("请先选择档案类别")
      return
    }

    // ===== 2. 档案文件校验（区分模式） =====
    if (currentMode === "existing") {
      // 选择已有档案模式
      if (!currentArchiveId) {
        setValidationError({
          section: "archive",
          message: "请先选择一个已有档案",
          targetSelector: "#section-archive input",
        })
        toast.error("请先选择档案")
        return
      }
    } else {
      // 上传新档案模式
      if (currentFiles.length === 0) {
        setValidationError({
          section: "archive",
          message: "请先上传文件",
          targetSelector: "#file-upload-input",
        })
        toast.error("请先上传文件")
        return
      }
    }

    // ===== 3. 业务字段校验 =====
    if (selectedFieldIds.length === 0) {
      setValidationError({
        section: "field",
        message: "请至少选择一个业务字段",
        targetSelector: "#section-field",
      })
      toast.error("请至少选择一个业务字段")
      return
    }

    // ===== 4. OCR 模型校验 =====
    if (!ocrModel || ocrModel.trim() === "") {
      setValidationError({
        section: "model",
        message: "请选择一个 OCR 模型",
        targetSelector: "#section-model",
      })
      toast.error("请选择一个 OCR 模型")
      return
    }

    // ===== 5. 系统提示词校验 =====
    if (!systemPrompt || systemPrompt.trim() === "") {
      setValidationError({
        section: "model",
        message: "系统提示词不能为空",
        targetSelector: "#section-model",
      })
      toast.error("系统提示词不能为空")
      return
    }

    // ===== 5. 用户提示词校验 =====
    if (!userPrompt || userPrompt.trim() === "") {
      setValidationError({
        section: "model",
        message: "用户提示词不能为空",
        targetSelector: "#section-model",
      })
      toast.error("用户提示词不能为空")
      return
    }

    setProcessState("loading")
    setProgress(0)
    setResult(null)
    setCurrentStep("正在提交验证任务...")
    setValidationId(null)

    try {
      // 再次从 store 读取最新值（用于实际 API 调用）
      const {
        uploadMode: modeForApi,
        uploadArchiveType: archiveTypeForApi,
        selectedArchiveId: archiveIdForApi,
        selectedArchive: archiveForApi,
        uploadedFiles: filesForUpload,
        selectedDivisionId,
      } = useTemplateStore.getState()

      let finalArchiveId: string | undefined = archiveIdForApi || undefined

      // upload 模式：创建档案并上传文件
      if (modeForApi === "upload" && filesForUpload.length > 0) {
        setCurrentStep("正在上传档案文件...")
        try {
          // 将 archive_type 从 name 转换为 code
          const { archiveTypeNameToCode } = useTemplateStore.getState()
          const archiveTypeCode =
            archiveTypeNameToCode[archiveTypeForApi] ?? archiveTypeForApi

          console.log("[OCR] 创建档案请求:", {
            business_id: `TMP_${Date.now()}`,
            business_type: "临时档案",
            division_id: selectedDivisionId ?? undefined,
            archive_type: archiveTypeCode,
            datasource: "1100",
            files_count: filesForUpload.length,
          })

          const result = await archiveApi.createArchiveWithFiles({
            business_id: `TMP_${Date.now()}`,
            business_type: "临时档案",
            division_id: selectedDivisionId ?? undefined,
            archive_type: archiveTypeCode,
            datasource: "1100",
            files: filesForUpload,
          })
          console.log("[OCR] 创建档案成功:", result)
          finalArchiveId = String(result.archiveId)
          useTemplateStore.getState().setUploadedArchiveId(result.archiveId)
          useTemplateStore.getState().setUploadedPreviewUrls(result.previewUrls)
          // 更新 archiveFiles，使用真实文件信息（包括预处理后的文件名）
          useTemplateStore.getState().setArchiveFiles(
            result.files.map((f) => ({
              id: f.id,
              file_path: f.file_path,
              file_name: f.file_name,
              page_number: f.page_number,
            })),
          )
        } catch (uploadError: unknown) {
          // 详细错误日志
          const errorMessage =
            uploadError instanceof Error
              ? uploadError.message
              : String(uploadError)
          const errorResponse = (
            uploadError as { response?: { data?: unknown } }
          )?.response?.data
          console.error("[OCR] 文件上传失败:", {
            error: errorMessage,
            response: errorResponse,
          })
          toast.error("文件上传失败，请重试")
          setProcessState("idle")
          return
        }
      }

      const {
        businessFields: latestBusinessFields,
        selectedFieldIds: latestSelectedFieldIds,
        fieldMappings: latestFieldMappings,
      } = useTemplateStore.getState()
      const outputSchema = buildTemplateOutputSchema(
        latestBusinessFields,
        latestSelectedFieldIds,
        latestFieldMappings,
      )
      let templateId = currentTemplateId
      const { workflowId: wfId, archiveTypeNameToCode } = useTemplateStore.getState()
      const archiveTypeCodeForTemplate =
        modeForApi === "upload"
          ? (archiveTypeNameToCode[archiveTypeForApi] ?? archiveTypeForApi)
          : (archiveForApi?.archiveType ?? "")

      if (templateId) {
        // 更新已有模板
        await ocrApi.updateTemplate(
          templateId,
          buildTemplateUpdatePayload({
            name: templateName,
            archiveType: archiveTypeCodeForTemplate,
            ocrModel,
            systemPrompt,
            userPrompt,
            outputSchema,
            workflowId: wfId,
            changeDescription: "验证测试",
          }),
        )
      } else {
        // 创建新模板
        const createResponse = await ocrApi.createTemplate(
          buildTemplateCreatePayload({
            name: templateName,
            archiveType: archiveTypeCodeForTemplate,
            ocrModel,
            systemPrompt,
            userPrompt,
            outputSchema,
            workflowId: wfId,
            changeDescription: "验证测试",
          }),
        )

        if (createResponse.data?.template_id) {
          templateId = createResponse.data.template_id as string
        }
      }

      if (!templateId) throw new Error("模板创建失败")

      setCurrentStep("正在创建验证任务...")

      const store = useTemplateStore.getState()
      const validationResponse = await ocrApi.createValidation({
        template_id: parseInt(templateId, 10),
        archive_id: finalArchiveId ? parseInt(finalArchiveId, 10) : undefined,
        division_id: store.selectedDivisionId ?? undefined,
      })

      if (!validationResponse.data?.validation_id)
        throw new Error("验证创建失败")

      const vId = validationResponse.data.validation_id as string
      const tId = validationResponse.data.task_id as string
      setValidationId(vId)

      // 保存验证状态到 sessionStorage，以便刷新页面后恢复
      saveValidationState({
        validationId: vId,
        taskId: tId,
        templateId,
        savedAt: new Date().toISOString(),
      })

      setCurrentStep("正在等待 OCR 处理结果...")

      // 开始轮询
      pollIntervalRef.current = setInterval(async () => {
        try {
          const validation = await ocrApi.getValidation(vId)

          setProgress(validation.progress)
          setCurrentStep(
            validation.progress < 30
              ? "正在理解档案结构..."
              : validation.progress < 60
                ? "调用 OCR 模型识别..."
                : validation.progress < 100
                  ? "处理识别结果..."
                  : "识别完成",
          )

          if (
            validation.status === "success" ||
            validation.status === "failed"
          ) {
            clearPolling()
            clearValidationState()

            if (validation.status === "success" && validation.ocr_result_json) {
              setProgress(100)
              setProcessState("success")
              setCurrentStep("识别完成")

              const parsedResult = parseOcrResult(validation.ocr_result_json)
              if (parsedResult) {
                setResult(parsedResult)
              }

              setTask({
                id: tId,
                status: "SUCCESS",
                queueName: "ocr.normal",
                progress: 100,
              })
            } else if (validation.status === "failed") {
              setProcessState("error")
              setCurrentStep("OCR 处理失败")
              setValidationError({
                section: "result",
                message: "OCR 处理失败，请重试",
              })
              toast.error("OCR 处理失败，请重试")
            }
          }
        } catch (error) {
          console.error("轮询验证状态失败:", error)
        }
      }, 2000)

      // 10 分钟超时
      setTimeout(() => {
        clearPolling()
        clearValidationState()
        if (processState === "loading") {
          setProcessState("error")
          setCurrentStep("处理超时")
          setValidationError({ section: "result", message: "处理超时，请重试" })
          toast.error("处理超时，请重试")
        }
      }, 600000)
    } catch (error) {
      console.error("OCR 执行失败:", error)
      setProcessState("idle")
      setValidationError({
        section: "archive",
        message: "OCR 执行失败，请重试",
      })
      toast.error("OCR 执行失败，请重试")
    }
  }, [
    currentTemplateId,
    processState,
    clearPolling,
    setProcessState,
    setProgress,
    setResult,
    setCurrentStep,
    setValidationId,
    setTask,
    setValidationError,
  ])

  /** 提交满意度反馈 */
  const submitFeedback = useCallback(async () => {
    if (!validationId) return
    try {
      await ocrApi.submitFeedback(
        validationId,
        store.satisfactionRating as SatisfactionRating,
        store.satisfactionFeedback,
      )
      toast.success("反馈提交成功！")
    } catch (error) {
      console.error("提交反馈失败:", error)
      setValidationError({ section: "result", message: "提交失败，请重试" })
      toast.error("提交失败，请重试")
    }
  }, [
    validationId,
    store.satisfactionRating,
    store.satisfactionFeedback,
    setValidationError,
  ])

  /** 重置结果状态 */
  const resetResult = useCallback(() => {
    clearPolling()
    clearValidationState()
    setProcessState("idle")
    setProgress(0)
    setCurrentStep("正在处理...")
    setResult(null)
    setTask(null)
    setValidationId(null)
    setSatisfactionRating(undefined)
    setSatisfactionFeedback("")
  }, [
    clearPolling,
    setProcessState,
    setProgress,
    setCurrentStep,
    setResult,
    setTask,
    setValidationId,
    setSatisfactionRating,
    setSatisfactionFeedback,
  ])

  /** 加载模板的最新验证结果（从列表页进入编辑模式时调用） */
  const loadLatestValidation = useCallback(
    async (templateId: string): Promise<boolean> => {
      try {
        // 获取该模板的最新验证记录
        const response = await ocrApi.listValidations({
          template_id: templateId,
          page: 1,
          page_size: 1,
        })
        const validations = response.data || []
        if (validations.length === 0) {
          return false
        }
        // 取最新的一条
        const latest = validations[0]
        if (latest.status === "success" && latest.ocr_result_json) {
          setProgress(100)
          setProcessState("success")
          setCurrentStep("识别完成")
          setValidationId(String(latest.id))
          setTask({
            id: String(latest.task_id ?? 0),
            status: "SUCCESS",
            queueName: "ocr.normal",
            progress: 100,
          })
          const parsedResult = parseOcrResult(latest.ocr_result_json)
          if (parsedResult) {
            setResult(parsedResult)
          }
          return true
        }
        if (latest.status === "failed") {
          setProcessState("error")
          setCurrentStep("上次验证失败")
          setValidationId(String(latest.id))
          return true
        }
        return false
      } catch (error) {
        console.error("加载最新验证结果失败:", error)
        return false
      }
    },
    [
      setProgress,
      setProcessState,
      setCurrentStep,
      setValidationId,
      setTask,
      setResult,
    ],
  )

  /** 恢复验证状态（刷新页面后调用） */
  const resumeValidation = useCallback(async (): Promise<boolean> => {
    const savedState = getValidationState()

    // 如果没有保存的验证状态或已过期，返回 false
    if (!savedState || isValidationStateExpired(savedState)) {
      clearValidationState()
      return false
    }

    const { validationId: savedValidationId, taskId: savedTaskId } = savedState

    // 设置验证状态
    setValidationId(savedValidationId)
    setTask({
      id: savedTaskId,
      status: "PROCESSING",
      queueName: "ocr.normal",
      progress: 0,
    })
    setProcessState("loading")
    setCurrentStep("正在恢复验证状态...")

    try {
      // 获取当前验证状态
      const validation = await ocrApi.getValidation(savedValidationId)

      // 如果已经完成，直接设置结果
      if (validation.status === "success" || validation.status === "failed") {
        if (validation.status === "success" && validation.ocr_result_json) {
          setProgress(100)
          setProcessState("success")
          setCurrentStep("识别完成")

          const parsedResult = parseOcrResult(validation.ocr_result_json)
          if (parsedResult) {
            setResult(parsedResult)
          }

          setTask({
            id: savedTaskId,
            status: "SUCCESS",
            queueName: "ocr.normal",
            progress: 100,
          })
        } else if (validation.status === "failed") {
          setProcessState("error")
          setCurrentStep("OCR 处理失败")
        }
        clearValidationState()
        return true
      }

      // 如果还在处理中，开始轮询
      setProgress(validation.progress)
      setCurrentStep("正在等待 OCR 处理结果...")

      // 启动轮询
      pollIntervalRef.current = setInterval(async () => {
        try {
          const validation = await ocrApi.getValidation(savedValidationId)

          setProgress(validation.progress)
          setCurrentStep(
            validation.progress < 30
              ? "正在理解档案结构..."
              : validation.progress < 60
                ? "调用 OCR 模型识别..."
                : validation.progress < 100
                  ? "处理识别结果..."
                  : "识别完成",
          )

          if (
            validation.status === "success" ||
            validation.status === "failed"
          ) {
            clearPolling()
            clearValidationState()

            if (validation.status === "success" && validation.ocr_result_json) {
              setProgress(100)
              setProcessState("success")
              setCurrentStep("识别完成")

              const parsedResult = parseOcrResult(validation.ocr_result_json)
              if (parsedResult) {
                setResult(parsedResult)
              }

              setTask({
                id: savedTaskId,
                status: "SUCCESS",
                queueName: "ocr.normal",
                progress: 100,
              })
            } else if (validation.status === "failed") {
              setProcessState("error")
              setCurrentStep("OCR 处理失败")
              setValidationError({
                section: "result",
                message: "OCR 处理失败，请重试",
              })
              toast.error("OCR 处理失败，请重试")
            }
          }
        } catch (error) {
          console.error("轮询验证状态失败:", error)
        }
      }, 2000)

      return true
    } catch (error) {
      console.error("恢复验证状态失败:", error)
      // 如果恢复失败，清除状态
      clearValidationState()
      setProcessState("idle")
      return false
    }
  }, [
    clearPolling,
    setProcessState,
    setProgress,
    setCurrentStep,
    setResult,
    setTask,
    setValidationId,
    setValidationError,
  ])

  return {
    // State
    processState,
    progress: store.progress,
    currentStep: store.currentStep,
    estimatedTime: store.estimatedTime,
    result,
    task,
    validationId,
    satisfactionRating: store.satisfactionRating,
    satisfactionFeedback: store.satisfactionFeedback,
    // Actions
    executeOcr,
    submitFeedback,
    resetResult,
    setSatisfactionRating: store.setSatisfactionRating,
    setSatisfactionFeedback: store.setSatisfactionFeedback,
    // 恢复验证
    resumeValidation,
    // 加载最新验证结果
    loadLatestValidation,
  }
}
