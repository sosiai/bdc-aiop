/**
 * 模板管理 Hook
 * 管理模板的创建、更新、加载和草稿自动保存
 *
 * @module systems/data_governance/template/hooks/useTemplate
 */

import { useCallback, useEffect, useRef, useState } from "react"
import { toast } from "sonner"
import { archiveApi, ocrApi } from "../api"
import type { OcrTemplateCreate, OcrTemplateUpdate } from "../api/ocr-types"
import { useTemplateStore } from "../stores/templateStore"
import type { TemplateStatus } from "../types"
import { buildTemplateOutputSchema } from "../utils/outputSchema"
import {
  buildTemplateCreatePayload,
  buildTemplateUpdatePayload,
} from "../utils/templatePayload"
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
  selectedArchiveType: string
  selectedArchiveId: string
  savedAt: string
}

export type DraftStatus = "idle" | "dirty" | "saving" | "saved" | "error"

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
  const lastDraftSignatureRef = useRef<string>("")
  const [draftStatus, setDraftStatus] = useState<DraftStatus>("idle")

  const {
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
    selectedArchiveType,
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
    setSelectedFieldIds,
    setExpandedFieldIds,
    setUploadMode,
    setUploadArchiveType,
    setSelectedArchiveId,
    setSelectedArchiveType,
    setValidationError,
  } = store

  const normalizeTemplateStatus = useCallback(
    (status?: string): TemplateStatus => {
      if (!status) return "DRAFT"
      const normalized = status.toUpperCase()
      if (
        normalized === "DRAFT" ||
        normalized === "OFFICIAL" ||
        normalized === "DEPRECATED"
      ) {
        return normalized as TemplateStatus
      }
      return "DRAFT"
    },
    [],
  )

  const buildDraft = useCallback(
    (): TemplateDraft => ({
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
      selectedArchiveType,
      selectedArchiveId,
      savedAt: new Date().toISOString(),
    }),
    [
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
      selectedArchiveType,
      selectedArchiveId,
    ],
  )

  const getDraftSignature = useCallback((draft: TemplateDraft): string => {
    return JSON.stringify({
      templateName: draft.templateName,
      templateStatus: draft.templateStatus,
      changeDescription: draft.changeDescription,
      systemPrompt: draft.systemPrompt,
      userPrompt: draft.userPrompt,
      ocrModel: draft.ocrModel,
      selectedFieldIds: draft.selectedFieldIds,
      fieldMappings: draft.fieldMappings,
      uploadMode: draft.uploadMode,
      uploadArchiveType: draft.uploadArchiveType,
      selectedArchiveType: draft.selectedArchiveType,
      selectedArchiveId: draft.selectedArchiveId,
    })
  }, [])

  useEffect(() => {
    const signature = getDraftSignature(buildDraft())
    if (!signature || signature === lastDraftSignatureRef.current) return
    setDraftStatus((current) => (current === "saving" ? current : "dirty"))
  }, [buildDraft, getDraftSignature])

  /** 保存模板 */
  const saveTemplate = useCallback(async () => {
    try {
      // 直接从 store 获取最新状态，避免闭包陷阱
      const state = useTemplateStore.getState()
      const {
        uploadMode,
        uploadArchiveType,
        selectedArchiveType,
        selectedArchiveId,
        uploadedArchiveId,
        archiveTypeNameToCode,
        templateName,
        ocrModel,
        systemPrompt,
        userPrompt,
        selectedFieldIds,
        fieldMappings,
        businessFields,
      } = state

      // 1. 校验档案类型
      // 上传模式：用 uploadArchiveType
      // 选择已有档案模式：用 selectedArchiveType（用户选择的档案类别）
      const archiveTypeName =
        uploadMode === "upload" ? uploadArchiveType : selectedArchiveType

      // 获取 archive_id：上传模式用 uploadedArchiveId，选择已有档案模式用 selectedArchiveId
      const archiveId =
        uploadMode === "upload"
          ? uploadedArchiveId
          : selectedArchiveId
            ? Number(selectedArchiveId)
            : undefined

      if (!archiveTypeName) {
        setValidationError({ section: "save", message: "请选择或输入档案类型" })
        toast.error("请选择或输入档案类型")
        return false
      }

      // 获取档案类型 code（API 需要的是 code 而不是 name）
      const archiveType =
        archiveTypeNameToCode[archiveTypeName] ?? archiveTypeName

      if (!archiveType) {
        setValidationError({ section: "save", message: "请选择或输入档案类型" })
        toast.error("请选择或输入档案类型")
        return false
      }

      // 2. 校验模板名称
      if (!templateName || !templateName.trim()) {
        setValidationError({ section: "save", message: "请输入模板名称" })
        toast.error("请输入模板名称")
        return false
      }

      // 3. 校验 OCR 模型
      if (!ocrModel || !ocrModel.trim()) {
        setValidationError({ section: "save", message: "请选择 OCR 模型" })
        toast.error("请选择 OCR 模型")
        return false
      }

      // 4. 校验系统提示词
      if (!systemPrompt || !systemPrompt.trim()) {
        setValidationError({ section: "save", message: "请输入系统提示词" })
        toast.error("请输入系统提示词")
        return false
      }

      // 5. 校验用户提示词
      if (!userPrompt || !userPrompt.trim()) {
        setValidationError({
          section: "save",
          message: "请至少选择一个业务字段以生成用户提示词",
        })
        toast.error("请至少选择一个业务字段以生成用户提示词")
        return false
      }

      // 6. 校验业务字段数据是否已加载
      if (businessFields.length === 0) {
        setValidationError({
          section: "save",
          message: "业务字段数据加载中，请稍后重试",
        })
        toast.error("业务字段数据加载中，请稍后重试")
        return false
      }

      // 7. 校验业务字段
      if (selectedFieldIds.length === 0) {
        setValidationError({
          section: "save",
          message: "请至少选择一个业务字段",
        })
        toast.error("请至少选择一个业务字段")
        return false
      }

      // 直接计算 selectedFields（不使用解构的 stateSelectedFields，因为 Zustand getter 在解构时可能有 bug）
      const computedSelectedFields = businessFields.filter((f) =>
        selectedFieldIds.includes(f.id),
      )

      // 8. 校验每个业务字段的提取关键字
      for (const fieldId of selectedFieldIds) {
        const mappings = fieldMappings[fieldId] ?? []
        if (mappings.length === 0) {
          const field = computedSelectedFields.find((f) => f.id === fieldId)
          const errorMsg = `业务字段"${field?.name ?? fieldId}"至少需要一个提取关键字`
          setValidationError({ section: "save", message: errorMsg })
          toast.error(errorMsg)
          return false
        }
        // 检查每个映射是否都有有效的 label
        for (const mapping of mappings) {
          if (!mapping.label || !mapping.label.trim()) {
            setValidationError({
              section: "save",
              message: "提取关键字的标签不能为空",
            })
            toast.error("提取关键字的标签不能为空")
            return false
          }
        }
      }

      const outputSchema = buildTemplateOutputSchema(
        businessFields,
        selectedFieldIds,
        fieldMappings,
      )

      if (state.currentTemplateId) {
        await ocrApi.updateTemplate(
          state.currentTemplateId,
          buildTemplateUpdatePayload({
            name: templateName,
            archiveType,
            ocrModel,
            systemPrompt,
            userPrompt,
            outputSchema,
            workflowId: state.workflowId,
            changeDescription: state.changeDescription,
          }),
        )
        toast.success("模板更新成功！")
      } else {
        const response = await ocrApi.createTemplate(
          buildTemplateCreatePayload({
            name: templateName,
            archiveType,
            ocrModel,
            systemPrompt,
            userPrompt,
            outputSchema,
            workflowId: state.workflowId,
            changeDescription: state.changeDescription,
          }),
        )

        if (response.data?.template_id) {
          setCurrentTemplateId(response.data.template_id as string)
        }
        toast.success("模板创建成功！")
      }
      localStorage.removeItem(STORAGE_KEY)
      const savedDraft = buildDraft()
      lastDraftSignatureRef.current = getDraftSignature(savedDraft)
      setDraftStatus("saved")
      return true
    } catch (error: unknown) {
      console.error("保存模板失败:", error)

      // 提取后端错误信息
      let errorMessage = "保存失败，请重试"
      if (error && typeof error === "object" && "response" in error) {
        const axiosError = error as {
          response?: { data?: { detail?: string } }
        }
        if (axiosError.response?.data?.detail) {
          errorMessage = axiosError.response.data.detail
        }
      }

      setValidationError({ section: "save", message: errorMessage })
      toast.error(errorMessage)
      return false
    }
  }, [buildDraft, getDraftSignature, setCurrentTemplateId, setValidationError])

  /** 保存并测试（保存后执行 OCR） */
  const saveAndTest = useCallback(
    async (executeOcrFn: () => Promise<void>) => {
      const saved = await saveTemplate()
      if (!saved) return
      setTimeout(() => executeOcrFn(), 500)
    },
    [saveTemplate],
  )

  /** 加载模板进行编辑 */
  const loadTemplate = useCallback(
    async (templateId: string, onArchiveTypeSet?: () => void) => {
      try {
        const template = await ocrApi.getTemplate(templateId)

        if (template) {
          setCurrentTemplateId(templateId)
          setTemplateName(template.name ?? "")
          setTemplateStatus(normalizeTemplateStatus(template.status))
          setSystemPrompt(template.system_prompt ?? "")
          setUserPrompt(template.user_prompt ?? "")

          // 设置 OCR 模型（等待 ocrModels 加载完成后再匹配）
          const setOcrModelWhenReady = async () => {
            const { ocrModels } = useTemplateStore.getState()
            if (ocrModels.length === 0) {
              // ocrModels 还没加载，等待后重试（最多等待 10 秒）
              setTimeout(() => {
                void setOcrModelWhenReady()
              }, 100)
              return
            }
            let matchedModel = template.model_name ?? ""
            if (matchedModel) {
              // 如果模型名称不精确匹配，尝试前缀匹配
              if (!ocrModels.some((m) => m.name === matchedModel)) {
                const baseName = matchedModel.split(":")[0] // 去掉 ":latest" 等后缀
                const found = ocrModels.find(
                  (m) => m.name === baseName || m.name.startsWith(baseName),
                )
                if (found) {
                  matchedModel = found.name
                }
              }
            }
            setOcrModel(matchedModel || "本地多模态模型")
          }
          void setOcrModelWhenReady()

          // 设置档案类型（默认使用上传模式）
          if (template.archive_type) {
            // 等待 archiveTypeCodeToName 加载完成后再设置
            const setArchiveTypeWhenReady = async () => {
              const {
                archiveTypeCodeToName,
                archiveTypeNameToCode,
                setUploadMode,
              } =
                useTemplateStore.getState()
              if (Object.keys(archiveTypeCodeToName).length === 0) {
                // archiveTypeCodeToName 还没加载，等待后重试（最多等待 10 秒）
                setTimeout(() => {
                  void setArchiveTypeWhenReady()
                }, 100)
                return
              }
              // template.archive_type 存储的是 code，需要转换为 name 才能在下拉框显示
              const archiveTypeName =
                archiveTypeCodeToName[template.archive_type] ??
                template.archive_type
              const archiveTypeCode =
                archiveTypeNameToCode[archiveTypeName] ?? template.archive_type

              // 如果有绑定的档案 ID，恢复选择已有档案模式和档案 ID
              if (template.archive_id) {
                // 使用"选择已有档案"模式，因为档案是从已有档案中选择的
                setUploadMode("existing")
                setUploadArchiveType(archiveTypeName)
                // 设置 selectedArchiveType 用于显示档案类型下拉框
                useTemplateStore
                  .getState()
                  .setSelectedArchiveType(archiveTypeName)
                // 设置 selectedArchiveId 供后续保存使用
                useTemplateStore
                  .getState()
                  .setSelectedArchiveId(String(template.archive_id))

                // 通过业务号搜索加载档案（利用现有的搜索流程）
                try {
                  // 先获取档案详情，获取实际的 business_id
                  const archiveDetail = await archiveApi.getArchive(
                    template.archive_id,
                  )
                  const store = useTemplateStore.getState()
                  // 设置业务号到搜索框
                  store.setArchiveKeyword(archiveDetail.business_id)
                  // 设置档案类型筛选
                  store.setSelectedArchiveType(archiveTypeName)
                  // 然后调用搜索 API（直接内联 unwrap 逻辑）
                  const rawResponse = await archiveApi.listArchives({
                    page: 1,
                    page_size: 5,
                    archive_type: archiveTypeCode || undefined,
                    business_id: archiveDetail.business_id,
                  })
                  // 兼容包装格式 {success, data} 和直接数据格式
                  const listResponse =
                    rawResponse &&
                    typeof rawResponse === "object" &&
                    "success" in rawResponse
                      ? rawResponse.success && rawResponse.data
                        ? rawResponse.data
                        : null
                      : rawResponse
                  // 检查是否有匹配的档案
                  if (listResponse?.items && listResponse.items.length > 0) {
                    const matchedArchive = listResponse.items[0]
                    store.setArchives([
                      {
                        id: String(matchedArchive.id),
                        businessId: matchedArchive.business_id,
                        archiveType: matchedArchive.archive_type,
                        archiveTypeName:
                          matchedArchive.archive_type_name ?? archiveTypeName,
                        pages: matchedArchive.page_count ?? 0,
                        dataSourceId: String(matchedArchive.division_id),
                      },
                    ])
                    store.setArchiveTotal(listResponse.total ?? 1)
                    store.setArchiveTotalPages(listResponse.total_pages ?? 1)
                    store.setArchivePage(1)
                    store.setSelectedArchiveId(String(matchedArchive.id))
                    // 加载档案文件预览
                    const archiveFiles = await archiveApi.getArchiveFiles(
                      matchedArchive.id,
                    )
                    const previewUrls = archiveFiles.items.map(
                      (f) => `/api/v1/dg/archive/files/${f.id}/preview`,
                    )
                    store.setUploadedPreviewUrls(previewUrls)
                  }
                } catch (e) {
                  console.warn("加载档案信息失败:", e)
                }
              } else {
                // 没有绑定档案时，也需要设置档案类型用于显示
                // 设置为选择已有档案模式，并设置档案类型筛选
                setUploadMode("existing")
                // 设置档案类型筛选（用于搜索已有档案）
                const store = useTemplateStore.getState()
                store.setSelectedArchiveType(archiveTypeName)
                // 同时设置上传模式的档案类型（用于切换到上传模式时显示）
                setUploadArchiveType(archiveTypeName)
                // 清除之前选择的档案
                store.setSelectedArchiveId("")
              }
              // 档案类型设置完成，触发查询
              onArchiveTypeSet?.()
            }
            void setArchiveTypeWhenReady()
          }

          // 从 output_schema 提取字段配置（兼容新旧格式）
          if (template.output_schema) {
            const schema = template.output_schema as Record<string, unknown>

            // 检测新旧格式并提取字段标识（field ID 或 field name）
            let schemaFieldKeys: string[]
            let isNewGroupedFormat = false

            if (
              schema.type === "object" &&
              schema.properties &&
              typeof schema.properties === "object"
            ) {
              // 新格式：{ type: "object", properties: { 分组名: { type: "array", items: { properties: { 字段名: ... } } } } }
              isNewGroupedFormat = true
              schemaFieldKeys = []
              const props = schema.properties as Record<string, unknown>
              for (const group of Object.values(props)) {
                const g = group as { items?: { properties?: Record<string, unknown> } }
                if (g.items?.properties) {
                  schemaFieldKeys.push(...Object.keys(g.items.properties))
                }
              }
            } else {
              // 旧格式：{ fieldId: { type, description, mappings, ... } }
              schemaFieldKeys = Object.keys(schema)
            }

            // 将 schema 中的字段标识解析为 businessField IDs
            const resolveToFieldIds = (
              keys: string[],
              businessFields: typeof store.businessFields,
              isNewFormat: boolean,
            ): string[] => {
              if (isNewFormat) {
                // 新格式 key 是 field.name，匹配 by name 回退到 by id
                return keys
                  .map((key) => {
                    const field =
                      businessFields.find((f) => f.name === key) ??
                      businessFields.find((f) => f.id === key)
                    return field?.id ?? null
                  })
                  .filter((id): id is string => id !== null)
              }
              // 旧格式 key 就是 field ID
              return keys.filter((key) =>
                businessFields.some((f) => f.id === key),
              )
            }

            // 构建字段映射
            const buildMappings = (
              fieldIds: string[],
              businessFields: typeof store.businessFields,
            ) => {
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
                const businessField = businessFields.find(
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
              return newMappings
            }

            // 设置字段映射（等待 businessFields 加载完成后再设置）
            const setFieldsWhenReady = () => {
              const { businessFields } = useTemplateStore.getState()
              if (businessFields.length === 0) {
                setTimeout(setFieldsWhenReady, 100)
                return
              }
              const fieldIds = resolveToFieldIds(
                schemaFieldKeys,
                businessFields,
                isNewGroupedFormat,
              )
              setFieldMappings(buildMappings(fieldIds, businessFields))
              setSelectedFieldIds(fieldIds)
              setExpandedFieldIds(new Set(fieldIds))
            }

            // 检查当前 businessFields 是否已加载
            const { businessFields } = useTemplateStore.getState()
            if (businessFields.length === 0) {
              setFieldsWhenReady()
            } else {
              const fieldIds = resolveToFieldIds(
                schemaFieldKeys,
                businessFields,
                isNewGroupedFormat,
              )
              setFieldMappings(buildMappings(fieldIds, businessFields))
              setSelectedFieldIds(fieldIds)
              setExpandedFieldIds(new Set(fieldIds))
            }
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
      normalizeTemplateStatus,
      setTemplateStatus,
      setOcrModel,
      setSystemPrompt,
      setUserPrompt,
      setUploadArchiveType,
      setFieldMappings,
      setSelectedFieldIds,
      setExpandedFieldIds,
    ],
  )

  /** 保存草稿到 localStorage */
  const saveDraft = useCallback(() => {
    const draft = buildDraft()
    setDraftStatus("saving")
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(draft))
      lastDraftSignatureRef.current = getDraftSignature(draft)
      setDraftStatus("saved")
    } catch (error) {
      console.error("保存草稿失败:", error)
      setDraftStatus("error")
    }
  }, [buildDraft, getDraftSignature])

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
    lastDraftSignatureRef.current = ""
  }, [])

  /** 恢复草稿并应用到 store */
  const restoreDraftState = useCallback((): boolean => {
    const draft = restoreDraft()
    if (!draft) return false

    setTemplateName(draft.templateName)
    setTemplateStatus(draft.templateStatus)
    setChangeDescription(draft.changeDescription)
    setSystemPrompt(draft.systemPrompt)
    setUserPrompt(draft.userPrompt)
    setOcrModel(draft.ocrModel)
    setSelectedFieldIds(draft.selectedFieldIds)
    setFieldMappings(draft.fieldMappings)
    setUploadMode(draft.uploadMode)
    setUploadArchiveType(draft.uploadArchiveType)
    setSelectedArchiveType(draft.selectedArchiveType)
    setSelectedArchiveId(draft.selectedArchiveId)

    lastDraftSignatureRef.current = getDraftSignature(draft)
    setDraftStatus("saved")
    return true
  }, [
    getDraftSignature,
    restoreDraft,
    setChangeDescription,
    setFieldMappings,
    setOcrModel,
    setSelectedArchiveId,
    setSelectedArchiveType,
    setSelectedFieldIds,
    setSystemPrompt,
    setTemplateName,
    setTemplateStatus,
    setUploadArchiveType,
    setUploadMode,
    setUserPrompt,
  ])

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
    draftStatus,
    // Actions
    saveTemplate,
    saveAndTest,
    loadTemplate,
    setTemplateName,
    setTemplateStatus,
    setChangeDescription,
    setDraftStatus,
    // Draft
    saveDraft,
    restoreDraft,
    restoreDraftState,
    clearDraft,
    startAutoSave,
    stopAutoSave,
  }
}
