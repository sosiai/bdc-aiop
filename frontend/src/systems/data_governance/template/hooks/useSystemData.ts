/**
 * 主数据 Hook
 * 获取业务字段、档案类型、OCR模型等主数据
 *
 * @module systems/data_governance/template/hooks/useSystemData
 */

import { useEffect, useRef, useState } from "react"
import { systemApi } from "../api"
import { useTemplateStore } from "../stores/templateStore"
import type { BusinessField, OcrModel } from "../types"

/**
 * 将 API 业务字段转换为前端类型
 */
function convertBusinessField(apiField: {
  id: number
  field_code: string
  field_name: string
  field_type: string
  field_category?: string | null
  description: string | null
  is_enum: boolean
  enum_values: Record<string, unknown> | null
}): BusinessField {
  return {
    id: apiField.field_code,
    name: apiField.field_name,
    type: apiField.field_type as "string" | "number" | "date" | "boolean",
    description: apiField.description ?? "",
    category: apiField.field_category ?? "",
    isEnum: apiField.is_enum,
    enumValues: apiField.enum_values
      ? (Object.values(apiField.enum_values) as string[])
      : undefined,
  }
}

/**
 * 将 API OCR 模型转换为前端类型
 */
function convertOcrModel(apiModel: {
  id: number
  model_name: string
  provider: "ollama" | "internal" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
}): OcrModel {
  return {
    id: String(apiModel.id),
    name: apiModel.model_name,
    provider: apiModel.provider,
  }
}

/**
 * 主数据 Hook
 */
export function useSystemData() {
  // 业务字段
  const [businessFields, setBusinessFields] = useState<BusinessField[]>([])
  const [loadingBusinessFields, setLoadingBusinessFields] = useState(false)
  const [businessFieldsError, setBusinessFieldsError] = useState<string | null>(
    null,
  )

  // 档案类型
  const [archiveTypes, setArchiveTypes] = useState<string[]>([])
  /** 档案类型名称到 code 的映射 */
  const [archiveTypeNameToCode, setArchiveTypeNameToCode] = useState<
    Record<string, string>
  >({})
  /** 档案类型 code 到名称的反向映射 */
  const [archiveTypeCodeToName, setArchiveTypeCodeToName] = useState<
    Record<string, string>
  >({})
  const [loadingArchiveTypes, setLoadingArchiveTypes] = useState(false)
  const [archiveTypesError, setArchiveTypesError] = useState<string | null>(
    null,
  )

  // OCR 模型
  const [ocrModels, setOcrModels] = useState<OcrModel[]>([])
  const [loadingOcrModels, setLoadingOcrModels] = useState(false)
  const [ocrModelsError, setOcrModelsError] = useState<string | null>(null)

  // 使用 ref 跟踪是否已加载，避免重复加载
  const hasLoadedRef = useRef(false)

  /** 加载业务字段 */
  const loadBusinessFields = async () => {
    setLoadingBusinessFields(true)
    setBusinessFieldsError(null)
    try {
      const fields = await systemApi.listBusinessFields({ is_active: true })
      const convertedFields = fields.map(convertBusinessField)
      setBusinessFields(convertedFields)

      // 同步到 store：设置业务字段
      const store = useTemplateStore.getState()
      store.setBusinessFields(convertedFields)
    } catch (error) {
      console.error("加载业务字段失败:", error)
      setBusinessFieldsError("加载业务字段失败")
    } finally {
      setLoadingBusinessFields(false)
    }
  }

  /** 加载档案类型 */
  const loadArchiveTypes = async () => {
    setLoadingArchiveTypes(true)
    setArchiveTypesError(null)
    try {
      const { selectedDivisionId } = useTemplateStore.getState()
      const [activeRawTypes, inactiveRawTypes] = await Promise.all([
        systemApi.listArchiveTypes({
          division_id: selectedDivisionId ?? undefined,
          is_active: true,
        }),
        systemApi.listArchiveTypes({
          division_id: selectedDivisionId ?? undefined,
          is_active: false,
        }),
      ])
      const activeTypes = Array.isArray(activeRawTypes)
        ? activeRawTypes
        : ((activeRawTypes as { data?: typeof activeRawTypes }).data ?? [])
      const inactiveTypes = Array.isArray(inactiveRawTypes)
        ? inactiveRawTypes
        : ((inactiveRawTypes as { data?: typeof inactiveRawTypes }).data ?? [])
      const uniqueTypeNames: string[] = []
      const seenTypeNames = new Set<string>()
      // 构建 type_name -> type_code 的映射（仅使用启用项，保存时写回当前有效 code）
      const nameToCode: Record<string, string> = {}
      // 构建 type_code -> type_name 的反向映射（包含停用历史项，兼容老模板 code 回显）
      const codeToName: Record<string, string> = {}

      activeTypes.forEach((t) => {
        if (t.type_name && !seenTypeNames.has(t.type_name)) {
          seenTypeNames.add(t.type_name)
          uniqueTypeNames.push(t.type_name)
        }
        if (t.type_name) {
          nameToCode[t.type_name] = t.type_code
        }
      })

      ;[...activeTypes, ...inactiveTypes].forEach((t) => {
        codeToName[t.type_code] = t.type_name
      })

      setArchiveTypes(uniqueTypeNames)
      setArchiveTypeNameToCode(nameToCode)
      setArchiveTypeCodeToName(codeToName)

      // 同步到 store
      const store = useTemplateStore.getState()
      store.setArchiveTypeNameToCode(nameToCode)
      store.setArchiveTypeCodeToName(codeToName)
    } catch (error) {
      console.error("加载档案类型失败:", error)
      setArchiveTypesError("加载档案类型失败")
    } finally {
      setLoadingArchiveTypes(false)
    }
  }

  /** 加载 OCR 模型 */
  const loadOcrModels = async () => {
    setLoadingOcrModels(true)
    setOcrModelsError(null)
    try {
      const models = await systemApi.listOcrModels({ is_active: true })
      const convertedModels = models.map(convertOcrModel)
      setOcrModels(convertedModels)

      // 同步到 store
      const store = useTemplateStore.getState()
      store.setOcrModels(convertedModels)

      // 如果当前没有选中模型或选中的模型不在列表中，默认选中第一个
      const currentModel = store.ocrModel
      if (
        !currentModel ||
        !convertedModels.some((m) => m.name === currentModel)
      ) {
        if (convertedModels.length > 0) {
          store.setOcrModel(convertedModels[0].name)
        }
      }
    } catch (error) {
      console.error("加载 OCR 模型失败:", error)
      setOcrModelsError("加载 OCR 模型失败")
    } finally {
      setLoadingOcrModels(false)
    }
  }

  /** 加载所有主数据 */
  const loadAll = async () => {
    // 避免重复加载
    if (hasLoadedRef.current) return
    hasLoadedRef.current = true

    await Promise.all([
      loadBusinessFields(),
      loadArchiveTypes(),
      loadOcrModels(),
    ])
  }

  // 初始加载 - 只在组件首次挂载时执行
  // biome-ignore lint/correctness/useExhaustiveDependencies: load once on mount, guarded by hasLoadedRef
  useEffect(() => {
    if (hasLoadedRef.current) return
    hasLoadedRef.current = true
    void Promise.all([
      loadBusinessFields(),
      loadArchiveTypes(),
      loadOcrModels(),
    ])
  }, [])

  return {
    // 业务字段
    businessFields,
    loadingBusinessFields,
    businessFieldsError,
    loadBusinessFields,
    // 档案类型
    archiveTypes,
    archiveTypeNameToCode,
    archiveTypeCodeToName,
    loadingArchiveTypes,
    archiveTypesError,
    loadArchiveTypes,
    // OCR 模型
    ocrModels,
    loadingOcrModels,
    ocrModelsError,
    loadOcrModels,
    // 全部加载
    loadAll,
  }
}
