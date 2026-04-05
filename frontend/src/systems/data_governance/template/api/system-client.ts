/**
 * 系统主数据 API 客户端
 * 调用 main-api 的业务字段、档案类型、OCR模型接口
 */

import axios from "axios"

const SYSTEM_API_BASE = "/api/v1/dg"
const MAIN_API_URL = import.meta.env.VITE_MAIN_API_URL ?? ""

const systemApiClient = axios.create({
  baseURL: MAIN_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

// 请求拦截器 - 添加 auth token
systemApiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器 - 处理错误
systemApiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

/** 业务字段响应 */
export interface BusinessFieldResponse {
  id: number
  field_code: string
  field_name: string
  field_type: string
  field_category: string | null
  description: string | null
  validation_rule: string | null
  example_value: string | null
  is_enum: boolean
  enum_values: Record<string, unknown> | null
  enum_description: string | null
  is_public: boolean
  division_id: number | null
  sort_order: number
}

/** 档案类型响应 */
export interface ArchiveTypeResponse {
  id: number
  type_code: string
  type_name: string
  category: string | null
  parent_code: string | null
  match_keywords: Record<string, unknown> | null
  match_logic: string
  priority: number
  is_public: boolean
  division_id: number | null
  sort_order: number
}

/** OCR 模型响应 */
export interface OcrModelResponse {
  id: number
  model_name: string
  provider: "ollama" | "internal" | "custom"
  endpoint_url: string | null
  timeout_seconds: number
}

export const systemApi = {
  // ===== 业务字段 =====

  /** 获取业务字段列表 */
  async listBusinessFields(params?: {
    division_id?: number
    is_public?: boolean
    is_active?: boolean
    field_category?: string
  }): Promise<BusinessFieldResponse[]> {
    const { data } = await systemApiClient.get<BusinessFieldResponse[]>(
      `${SYSTEM_API_BASE}/business-fields`,
      { params },
    )
    return data
  },

  /** 获取业务字段详情 */
  async getBusinessField(fieldId: number): Promise<BusinessFieldResponse> {
    const { data } = await systemApiClient.get<BusinessFieldResponse>(
      `${SYSTEM_API_BASE}/business-fields/${fieldId}`,
    )
    return data
  },

  /** 创建业务字段 */
  async createBusinessField(fieldData: {
    field_code: string
    field_name: string
    field_type: string
    field_category?: string | null
    description?: string | null
    validation_rule?: string | null
    example_value?: string | null
    is_enum?: boolean
    enum_values?: Record<string, unknown> | null
    enum_description?: string | null
    is_public?: boolean
    division_id?: number | null
    sort_order?: number
  }): Promise<BusinessFieldResponse> {
    const { data } = await systemApiClient.post<BusinessFieldResponse>(
      `${SYSTEM_API_BASE}/business-fields`,
      fieldData,
    )
    return data
  },

  /** 更新业务字段 */
  async updateBusinessField(
    fieldId: number,
    fieldData: {
      field_code?: string | null
      field_name?: string | null
      field_type?: string | null
      field_category?: string | null
      description?: string | null
      validation_rule?: string | null
      example_value?: string | null
      is_enum?: boolean | null
      enum_values?: Record<string, unknown> | null
      enum_description?: string | null
      is_public?: boolean | null
      division_id?: number | null
      is_active?: boolean | null
      sort_order?: number | null
    },
  ): Promise<BusinessFieldResponse> {
    const { data } = await systemApiClient.put<BusinessFieldResponse>(
      `${SYSTEM_API_BASE}/business-fields/${fieldId}`,
      fieldData,
    )
    return data
  },

  /** 删除业务字段 */
  async deleteBusinessField(fieldId: number): Promise<void> {
    await systemApiClient.delete(
      `${SYSTEM_API_BASE}/business-fields/${fieldId}`,
    )
  },

  // ===== 档案类型 =====

  /** 获取档案类型列表 */
  async listArchiveTypes(params?: {
    division_id?: number
    is_public?: boolean
    is_active?: boolean
    category?: string
  }): Promise<ArchiveTypeResponse[]> {
    const { data } = await systemApiClient.get<ArchiveTypeResponse[]>(
      `${SYSTEM_API_BASE}/archive-types`,
      { params },
    )
    return data
  },

  /** 获取档案类型详情 */
  async getArchiveType(typeId: number): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.get<ArchiveTypeResponse>(
      `${SYSTEM_API_BASE}/archive-types/${typeId}`,
    )
    return data
  },

  /** 创建档案类型 */
  async createArchiveType(typeData: {
    type_code: string
    type_name: string
    category?: string | null
    parent_code?: string | null
    match_keywords?: Record<string, unknown> | null
    match_logic?: string
    priority?: number
    is_public?: boolean
    division_id?: number | null
    sort_order?: number
  }): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.post<ArchiveTypeResponse>(
      `${SYSTEM_API_BASE}/archive-types`,
      typeData,
    )
    return data
  },

  /** 更新档案类型 */
  async updateArchiveType(
    typeId: number,
    typeData: {
      type_code?: string | null
      type_name?: string | null
      category?: string | null
      parent_code?: string | null
      match_keywords?: Record<string, unknown> | null
      match_logic?: string | null
      priority?: number | null
      is_public?: boolean | null
      division_id?: number | null
      is_active?: boolean | null
      sort_order?: number | null
    },
  ): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.put<ArchiveTypeResponse>(
      `${SYSTEM_API_BASE}/archive-types/${typeId}`,
      typeData,
    )
    return data
  },

  /** 删除档案类型 */
  async deleteArchiveType(typeId: number): Promise<void> {
    await systemApiClient.delete(`${SYSTEM_API_BASE}/archive-types/${typeId}`)
  },

  // ===== OCR 模型 =====

  /** 获取 OCR 模型列表 */
  async listOcrModels(params?: {
    provider?: string
    is_active?: boolean
  }): Promise<OcrModelResponse[]> {
    const { data } = await systemApiClient.get<OcrModelResponse[]>(
      `${SYSTEM_API_BASE}/ocr-models`,
      { params },
    )
    return data
  },

  /** 获取 OCR 模型详情 */
  async getOcrModel(modelId: number): Promise<OcrModelResponse> {
    const { data } = await systemApiClient.get<OcrModelResponse>(
      `${SYSTEM_API_BASE}/ocr-models/${modelId}`,
    )
    return data
  },
}

export default systemApi
