/**
 * OCR 识别 Hook
 * 管理 OCR 执行、状态轮询和结果处理
 *
 * @module systems/data_governance/template/hooks/useOCRRecognition
 */

import { useCallback, useRef } from "react"
import { toast } from "sonner"
import { archiveApi, ocrApi } from "../api"
import type {
  OcrTemplateCreate,
  OcrTemplateUpdate,
  SatisfactionRating,
} from "../api/ocr-types"
import { useTemplateStore } from "../stores/templateStore"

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
    clearValidationError,
  } = store

  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  /** 构建 output_schema */
  const buildOutputSchema = useCallback((): Record<string, unknown> => {
    return selectedFields.reduce<Record<string, unknown>>((acc, field) => {
      acc[field.id] = {
        type: field.type,
        description: field.description,
        enum: field.enumValues,
      }
      return acc
    }, {})
  }, [selectedFields])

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
    const { uploadMode: currentMode, uploadArchiveType: currentArchiveType,
      selectedArchiveId: currentArchiveId, uploadedFiles: currentFiles } = useTemplateStore.getState()

    // upload 模式下未选档案类别：自动切换到上传tab并聚焦下拉
    if (currentMode === "upload" && !currentArchiveType) {
      setValidationError({
        section: "archive",
        message: "请先选择档案类别",
        targetSelector: "#btn-upload-mode",
      })
      toast.error("请先选择档案类别")
      return
    }

    // 模式区分校验
    if (currentMode === "existing") {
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
      // upload 模式（档案类别已选）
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

    setProcessState("loading")
    setProgress(0)
    setResult(null)
    setCurrentStep("正在提交验证任务...")
    setValidationId(null)

    try {
      // 再次从 store 读取最新值（用于实际 API 调用）
      const { uploadMode: modeForApi, uploadArchiveType: archiveTypeForApi,
        selectedArchiveId: archiveIdForApi, selectedArchive: archiveForApi,
        uploadedFiles: filesForUpload, selectedDivisionId } = useTemplateStore.getState()

      let finalArchiveId: string | undefined = archiveIdForApi || undefined

      // upload 模式：创建档案并上传文件
      if (modeForApi === "upload" && filesForUpload.length > 0) {
        setCurrentStep("正在上传档案文件...")
        try {
          const result = await archiveApi.createArchiveWithFiles({
            business_id: `TMP_${Date.now()}`,
            business_type: "临时档案",
            division_id: selectedDivisionId ?? 1,
            archive_type: archiveTypeForApi,
            datasource: "1100",
            files: filesForUpload,
          })
          finalArchiveId = String(result.archiveId)
          store.setUploadedArchiveId(result.archiveId)
          store.setUploadedPreviewUrls(result.previewUrls)
        } catch (uploadError) {
          console.error("文件上传失败:", uploadError)
          toast.error("文件上传失败，请重试")
          setProcessState("idle")
          return
        }
      }

      const outputSchema = buildOutputSchema()
      let templateId = currentTemplateId

      if (templateId) {
        // 更新已有模板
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
          archive_type:
            modeForApi === "upload"
              ? archiveTypeForApi
              : (archiveForApi?.archiveType ?? ""),
          model_name: ocrModel,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateCreate)

        if (createResponse.data?.template_id) {
          templateId = createResponse.data.template_id as string
        }
      }

      if (!templateId) throw new Error("模板创建失败")

      setCurrentStep("正在创建验证任务...")

      const validationResponse = await ocrApi.createValidation({
        template_id: templateId,
        archive_id: finalArchiveId,
      })

      if (!validationResponse.data?.validation_id)
        throw new Error("验证创建失败")

      const vId = validationResponse.data.validation_id as string
      const tId = validationResponse.data.task_id as string
      setValidationId(vId)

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

            if (validation.status === "success" && validation.ocr_result_json) {
              setProgress(100)
              setProcessState("success")
              setCurrentStep("识别完成")

              const ocrResult = validation.ocr_result_json
              const fields = Object.entries(ocrResult).map(([key, value]) => ({
                name: key,
                value: String(value),
                confidence: 0.95,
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
              setValidationError({ section: "result", message: "OCR 处理失败，请重试" })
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
      setValidationError({ section: "archive", message: "OCR 执行失败，请重试" })
      toast.error("OCR 执行失败，请重试")
    }
  }, [
    selectedArchiveId,
    uploadedFiles,
    buildOutputSchema,
    currentTemplateId,
    templateName,
    systemPrompt,
    userPrompt,
    ocrModel,
    uploadMode,
    uploadArchiveType,
    selectedArchive,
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
    if (!task?.id) return
    try {
      await ocrApi.submitFeedback(
        task.id,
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
    task,
    store.satisfactionRating,
    store.satisfactionFeedback,
    setValidationError,
  ])

  /** 重置结果状态 */
  const resetResult = useCallback(() => {
    clearPolling()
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
  }
}
