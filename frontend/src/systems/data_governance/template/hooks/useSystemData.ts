/**
 * 主数据 Hook
 * 获取业务字段、档案类型、OCR模型等主数据
 *
 * @module systems/data_governance/template/hooks/useSystemData
 */

import { useCallback, useEffect, useState } from "react"
import { systemApi } from "../api"
import type { BusinessField, OcrModel } from "../types"

/**
 * 将 API 业务字段转换为前端类型
 */
function convertBusinessField(apiField: {
  id: number
  field_code: string
  field_name: string
  field_type: string
  description: string | null
  is_enum: boolean
  enum_values: Record<string, unknown> | null
}): BusinessField {
  return {
    id: apiField.field_code,
    name: apiField.field_name,
    type: apiField.field_type as "string" | "number" | "date" | "boolean",
    description: apiField.description ?? "",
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
  provider: "ollama" | "internal" | "custom"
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
  const [businessFieldsError, setBusinessFieldsError] = useState<string | null>(null)

  // 档案类型
  const [archiveTypes, setArchiveTypes] = useState<string[]>([])
  const [loadingArchiveTypes, setLoadingArchiveTypes] = useState(false)
  const [archiveTypesError, setArchiveTypesError] = useState<string | null>(null)

  // OCR 模型
  const [ocrModels, setOcrModels] = useState<OcrModel[]>([])
  const [loadingOcrModels, setLoadingOcrModels] = useState(false)
  const [ocrModelsError, setOcrModelsError] = useState<string | null>(null)

  /** 加载业务字段 */
  const loadBusinessFields = useCallback(async () => {
    setLoadingBusinessFields(true)
    setBusinessFieldsError(null)
    try {
      const fields = await systemApi.listBusinessFields({ is_active: true })
      setBusinessFields(fields.map(convertBusinessField))
    } catch (error) {
      console.error("加载业务字段失败:", error)
      setBusinessFieldsError("加载业务字段失败")
    } finally {
      setLoadingBusinessFields(false)
    }
  }, [])

  /** 加载档案类型 */
  const loadArchiveTypes = useCallback(async () => {
    setLoadingArchiveTypes(true)
    setArchiveTypesError(null)
    try {
      const types = await systemApi.listArchiveTypes({ is_active: true })
      setArchiveTypes(types.map((t) => t.type_name))
    } catch (error) {
      console.error("加载档案类型失败:", error)
      setArchiveTypesError("加载档案类型失败")
    } finally {
      setLoadingArchiveTypes(false)
    }
  }, [])

  /** 加载 OCR 模型 */
  const loadOcrModels = useCallback(async () => {
    setLoadingOcrModels(true)
    setOcrModelsError(null)
    try {
      const models = await systemApi.listOcrModels({ is_active: true })
      setOcrModels(models.map(convertOcrModel))
    } catch (error) {
      console.error("加载 OCR 模型失败:", error)
      setOcrModelsError("加载 OCR 模型失败")
    } finally {
      setLoadingOcrModels(false)
    }
  }, [])

  /** 加载所有主数据 */
  const loadAll = useCallback(async () => {
    await Promise.all([loadBusinessFields(), loadArchiveTypes(), loadOcrModels()])
  }, [loadBusinessFields, loadArchiveTypes, loadOcrModels])

  // 初始加载
  useEffect(() => {
    loadAll()
  }, [loadAll])

  return {
    // 业务字段
    businessFields,
    loadingBusinessFields,
    businessFieldsError,
    loadBusinessFields,
    // 档案类型
    archiveTypes,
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
