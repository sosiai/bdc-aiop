/**
 * 模板管理 Hook
 * 管理模板的创建、更新、加载和草稿自动保存
 *
 * @module systems/data_governance/template/hooks/useTemplate
 */

import { useCallback, useRef } from "react"
import { toast } from "sonner"
import { ocrApi } from "../api"
import type { OcrTemplateCreate, OcrTemplateUpdate } from "../api/ocr-types"
import { BUSINESS_FIELDS, useTemplateStore } from "../stores/templateStore"
import type { TemplateStatus } from "../types"
import { toPinyin } from "../utils/pinyin"

const AUTOSAVE_INTERVAL = 30000 // 30 秒
const STORAGE_KEY = "template_draft"

/** 草稿数据结构 */
interface TemplateDraft {
  templateName: string
  templateStatus: TemplateStatus
  changeDescription: string
  systemPrompt: string
  userPrompt: string
  ocrModel: string
  selectedFieldIds: string[]
  fieldMappings: Record<
    string,
    { id: string; label: string; jsonKey: string; description?: string }[]
  >
  uploadMode: "existing" | "upload"
  uploadArchiveType: string
  selectedArchiveId: string
  savedAt: string
}

/**
 * 模板管理 Hook
 *
 * @example
 * ```tsx
 * function TemplateSection() {
 *   const {
 *     saveTemplate,
 *     saveAndTest,
 *     loadTemplate,
 *     clearDraft,
 *     startAutoSave,
 *     stopAutoSave,
 *   } = useTemplate()
 *
 *   return <TemplateSaver {...} />
 * }
 * ```
 */
export function useTemplate() {
  const store = useTemplateStore()
  const autoSaveTimerRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const {
    selectedFields,
    fieldMappings,
    currentTemplateId,
    templateName,
    templateStatus,
    changeDescription,
    systemPrompt,
    userPrompt,
    ocrModel,
    uploadMode,
    uploadArchiveType,
    selectedArchive,
    selectedArchiveId,
    selectedFieldIds,
    setCurrentTemplateId,
    setTemplateName,
    setTemplateStatus,
    setChangeDescription,
    setOcrModel,
    setSystemPrompt,
    setUserPrompt,
    setFieldMappings,
    toggleFieldSelection,
    setValidationError,
  } = store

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

  /** 保存模板 */
  const saveTemplate = useCallback(async () => {
    try {
      const outputSchema = buildOutputSchema()

      if (currentTemplateId) {
        await ocrApi.updateTemplate(currentTemplateId, {
          name: templateName,
          description: changeDescription,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateUpdate)
        toast.success("模板更新成功！")
      } else {
        const response = await ocrApi.createTemplate({
          name: templateName,
          archive_type:
            uploadMode === "upload"
              ? uploadArchiveType
              : (selectedArchive?.archiveType ?? ""),
          description: changeDescription,
          model_name: ocrModel,
          system_prompt: systemPrompt,
          user_prompt: userPrompt,
          output_schema: outputSchema,
        } as OcrTemplateCreate)

        if (response.data?.template_id) {
          setCurrentTemplateId(response.data.template_id as string)
        }
        toast.success("模板创建成功！")
      }
    } catch (error) {
      console.error("保存模板失败:", error)
      setValidationError({ section: "save", message: "保存失败，请重试" })
      toast.error("保存失败，请重试")
    }
  }, [
    currentTemplateId,
    templateName,
    changeDescription,
    systemPrompt,
    userPrompt,
    buildOutputSchema,
    uploadMode,
    uploadArchiveType,
    selectedArchive,
    ocrModel,
    setCurrentTemplateId,
    setValidationError,
  ])

  /** 保存并测试（保存后执行 OCR） */
  const saveAndTest = useCallback(
    async (executeOcrFn: () => Promise<void>) => {
      await saveTemplate()
      setTimeout(() => executeOcrFn(), 500)
    },
    [saveTemplate],
  )

  /** 加载模板进行编辑 */
  const loadTemplate = useCallback(
    async (templateId: string) => {
      try {
        const template = await ocrApi.getTemplate(templateId)

        if (template) {
          setCurrentTemplateId(templateId)
          setTemplateName(template.name ?? "")
          setTemplateStatus((template.status ?? "draft") as TemplateStatus)
          setOcrModel(template.model_name ?? "本地多模态模型")
          setSystemPrompt(template.system_prompt ?? "")
          setUserPrompt(template.user_prompt ?? "")

          // 从 output_schema 提取字段配置
          if (template.output_schema) {
            const schema = template.output_schema as Record<
              string,
              { description?: string; type?: string; enum?: string[] }
            >
            const fieldIds = Object.keys(schema)

            // 设置字段映射
            const newMappings: Record<
              string,
              {
                id: string
                label: string
                jsonKey: string
                description?: string
              }[]
            > = {}
            fieldIds.forEach((fieldId) => {
              const businessField = BUSINESS_FIELDS.find(
                (f) => f.id === fieldId,
              )
              newMappings[fieldId] = [
                {
                  id: `${fieldId}-1`,
                  label: businessField?.name ?? fieldId,
                  jsonKey: toPinyin(businessField?.name ?? fieldId),
                  description: businessField?.description ?? "",
                },
              ]
            })
            setFieldMappings(newMappings)
          }
        }
      } catch (error) {
        console.error("加载模板失败:", error)
        toast.error("加载模板失败，请重试")
      }
    },
    [
      setCurrentTemplateId,
      setTemplateName,
      setTemplateStatus,
      setOcrModel,
      setSystemPrompt,
      setUserPrompt,
      setFieldMappings,
    ],
  )

  /** 保存草稿到 localStorage */
  const saveDraft = useCallback(() => {
    const draft: TemplateDraft = {
      templateName,
      templateStatus,
      changeDescription,
      systemPrompt,
      userPrompt,
      ocrModel,
      selectedFieldIds,
      fieldMappings,
      uploadMode,
      uploadArchiveType,
      selectedArchiveId,
      savedAt: new Date().toISOString(),
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(draft))
    } catch (error) {
      console.error("保存草稿失败:", error)
    }
  }, [
    templateName,
    templateStatus,
    changeDescription,
    systemPrompt,
    userPrompt,
    ocrModel,
    selectedFieldIds,
    fieldMappings,
    uploadMode,
    uploadArchiveType,
    selectedArchiveId,
  ])

  /** 从 localStorage 恢复草稿 */
  const restoreDraft = useCallback((): TemplateDraft | null => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (!saved) return null
      return JSON.parse(saved) as TemplateDraft
    } catch {
      return null
    }
  }, [])

  /** 清除草稿 */
  const clearDraft = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY)
  }, [])

  /** 停止自动保存 */
  const stopAutoSave = useCallback(() => {
    if (autoSaveTimerRef.current) {
      clearInterval(autoSaveTimerRef.current)
      autoSaveTimerRef.current = null
    }
  }, [])

  /** 启动自动保存（30 秒间隔） */
  const startAutoSave = useCallback(() => {
    stopAutoSave()
    autoSaveTimerRef.current = setInterval(() => {
      saveDraft()
    }, AUTOSAVE_INTERVAL)
  }, [saveDraft, stopAutoSave])

  return {
    // State
    currentTemplateId,
    templateName,
    templateStatus,
    changeDescription,
    // Actions
    saveTemplate,
    saveAndTest,
    loadTemplate,
    setTemplateName,
    setTemplateStatus,
    setChangeDescription,
    // Draft
    saveDraft,
    restoreDraft,
    clearDraft,
    startAutoSave,
    stopAutoSave,
  }
}
