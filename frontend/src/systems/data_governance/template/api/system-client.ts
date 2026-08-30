/**
 * 系统主数据 API 客户端
 * 调用 main-api 的业务字段、档案类型、OCR模型接口
 */

import axios from "axios"
import { useDistrictStore } from "@/hooks/useDistrictStore"
import { getDivisionRequestHeaders } from "../../shared/division-headers"

const SYSTEM_API_BASE = "/api/v1/dg"
const systemApiClient = axios.create({
  baseURL: "/api/v1/dg",
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

function resolveDivisionId(explicit?: number | null): number | undefined {
  if (explicit !== undefined && explicit !== null) return explicit
  const { selectedDivisionId } = useDistrictStore.getState()
  return selectedDivisionId ?? undefined
}

// 请求拦截器 - 添加 auth token
systemApiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  const divisionHeaders = getDivisionRequestHeaders()
  if (divisionHeaders) {
    Object.assign(config.headers ?? {}, divisionHeaders)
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
  exclude_keywords: Record<string, unknown> | null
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
  provider: "ollama" | "internal" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
  endpoint_url: string | null
  timeout_seconds: number
}

/** 数据源响应 */
export interface DataSourceResponse {
  id: number
  name: string
  division_id: number | null
  is_public: boolean
  db_type: "oracle" | "sqlserver" | "postgresql" | "mysql"
  host: string
  port: number
  database_name: string
  username: string
  schema_name: string | null
  is_active: boolean
  last_test_at: string | null
  last_test_status: string | null
}

/** SQL 模板响应 */
export interface DataSourceSqlResponse {
  id: number
  data_source_id: number
  source_type: string
  archive_type: string
  sql_template: string
  params_schema: Record<string, unknown> | null
  result_schema: Record<string, unknown> | null
  description: string | null
  is_active: boolean
}

/** 接口配置响应 */
export interface InterfaceConfigResponse {
  id: number
  interface_code: string
  interface_name: string
  interface_type: "ocr" | "archive" | "storage"
  endpoint_url: string
  request_method: string
  request_headers: Record<string, unknown> | null
  auth_type: string | null
  auth_config: Record<string, unknown> | null
  timeout_seconds: number
  retry_count: number
  is_active: boolean
}

/** 提示词模板响应 */
export interface PromptTemplateResponse {
  id: number
  template_name: string
  template_type: "system" | "user"
  content: string
  archive_type: string | null
  is_public: boolean
  division_id: number | null
  is_active: boolean
}

/** 测试连接响应 */
export interface TestConnectionResponse {
  success: boolean
  message: string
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
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<BusinessFieldResponse[]>(
      `/business-fields`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取业务字段详情 */
  async getBusinessField(fieldId: number): Promise<BusinessFieldResponse> {
    const { data } = await systemApiClient.get<BusinessFieldResponse>(
      `/business-fields/${fieldId}`,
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
      `/business-fields`,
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
      `/business-fields/${fieldId}`,
      fieldData,
    )
    return data
  },

  /** 删除业务字段 */
  async deleteBusinessField(fieldId: number): Promise<void> {
    await systemApiClient.delete(
      `/business-fields/${fieldId}`,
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
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<ArchiveTypeResponse[]>(
      `/archive-types`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取档案类型详情 */
  async getArchiveType(typeId: number): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.get<ArchiveTypeResponse>(
      `/archive-types/${typeId}`,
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
    exclude_keywords?: Record<string, unknown> | null
    match_logic?: string
    priority?: number
    is_public?: boolean
    division_id?: number | null
    sort_order?: number
  }): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.post<ArchiveTypeResponse>(
      `/archive-types`,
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
      exclude_keywords?: Record<string, unknown> | null
      match_logic?: string | null
      priority?: number | null
      is_public?: boolean | null
      division_id?: number | null
      is_active?: boolean | null
      sort_order?: number | null
    },
  ): Promise<ArchiveTypeResponse> {
    const { data } = await systemApiClient.put<ArchiveTypeResponse>(
      `/archive-types/${typeId}`,
      typeData,
    )
    return data
  },

  /** 删除档案类型 */
  async deleteArchiveType(typeId: number): Promise<void> {
    await systemApiClient.delete(`/archive-types/${typeId}`)
  },

  // ===== OCR 模型 =====

  /** 获取 OCR 模型列表 */
  async listOcrModels(params?: {
    division_id?: number
    provider?: string
    is_active?: boolean
  }): Promise<OcrModelResponse[]> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<OcrModelResponse[]>(
      `/ocr-models`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取 OCR 模型详情 */
  async getOcrModel(modelId: number): Promise<OcrModelResponse> {
    const { data } = await systemApiClient.get<OcrModelResponse>(
      `/ocr-models/${modelId}`,
    )
    return data
  },

  // ===== 数据源 =====

  /** 获取数据源列表 */
  async listDataSources(params?: {
    division_id?: number
    is_public?: boolean
    is_active?: boolean
    db_type?: string
  }): Promise<DataSourceResponse[]> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<DataSourceResponse[]>(
      `/data-sources`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取数据源详情 */
  async getDataSource(sourceId: number): Promise<DataSourceResponse> {
    const { data } = await systemApiClient.get<DataSourceResponse>(
      `/data-sources/${sourceId}`,
    )
    return data
  },

  /** 创建数据源 */
  async createDataSource(sourceData: {
    name: string
    db_type: string
    host: string
    port: number
    database_name: string
    username: string
    password_enc?: string
    connection_url?: string | null
    schema_name?: string | null
    is_public?: boolean
    division_id?: number | null
  }): Promise<DataSourceResponse> {
    const { data } = await systemApiClient.post<DataSourceResponse>(
      `/data-sources`,
      sourceData,
    )
    return data
  },

  /** 更新数据源 */
  async updateDataSource(
    sourceId: number,
    sourceData: {
      name?: string | null
      db_type?: string | null
      host?: string | null
      port?: number | null
      database_name?: string | null
      username?: string | null
      password_enc?: string | null
      connection_url?: string | null
      schema_name?: string | null
      is_public?: boolean | null
      division_id?: number | null
      is_active?: boolean | null
    },
  ): Promise<DataSourceResponse> {
    const { data } = await systemApiClient.put<DataSourceResponse>(
      `/data-sources/${sourceId}`,
      sourceData,
    )
    return data
  },

  /** 删除数据源 */
  async deleteDataSource(sourceId: number): Promise<void> {
    await systemApiClient.delete(`/data-sources/${sourceId}`)
  },

  /** 测试数据源连接 */
  async testDataSource(sourceId: number): Promise<TestConnectionResponse> {
    const { data } = await systemApiClient.post<TestConnectionResponse>(
      `/data-sources/${sourceId}/test`,
    )
    return data
  },

  // ===== SQL 模板 =====

  /** 获取 SQL 模板列表 */
  async listDataSourceSqls(params?: {
    division_id?: number
    data_source_id?: number
    source_type?: string
    archive_type?: string
    is_active?: boolean
  }): Promise<DataSourceSqlResponse[]> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<DataSourceSqlResponse[]>(
      `/data-source-sqls`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取 SQL 模板详情 */
  async getDataSourceSql(sqlId: number): Promise<DataSourceSqlResponse> {
    const { data } = await systemApiClient.get<DataSourceSqlResponse>(
      `/data-source-sqls/${sqlId}`,
    )
    return data
  },

  /** 创建 SQL 模板 */
  async createDataSourceSql(sqlData: {
    data_source_id: number
    source_type: string
    archive_type: string
    sql_template: string
    params_schema?: Record<string, unknown> | null
    result_schema?: Record<string, unknown> | null
    description?: string | null
  }): Promise<DataSourceSqlResponse> {
    const { data } = await systemApiClient.post<DataSourceSqlResponse>(
      `/data-source-sqls`,
      sqlData,
    )
    return data
  },

  /** 更新 SQL 模板 */
  async updateDataSourceSql(
    sqlId: number,
    sqlData: {
      data_source_id?: number | null
      source_type?: string | null
      archive_type?: string | null
      sql_template?: string | null
      params_schema?: Record<string, unknown> | null
      result_schema?: Record<string, unknown> | null
      description?: string | null
      is_active?: boolean | null
    },
  ): Promise<DataSourceSqlResponse> {
    const { data } = await systemApiClient.put<DataSourceSqlResponse>(
      `/data-source-sqls/${sqlId}`,
      sqlData,
    )
    return data
  },

  /** 删除 SQL 模板 */
  async deleteDataSourceSql(sqlId: number): Promise<void> {
    await systemApiClient.delete(`/data-source-sqls/${sqlId}`)
  },

  // ===== 接口配置 =====

  /** 获取接口配置列表 */
  async listInterfaceConfigs(params?: {
    division_id?: number
    interface_type?: string
    is_active?: boolean
  }): Promise<InterfaceConfigResponse[]> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<InterfaceConfigResponse[]>(
      `/interface-configs`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取接口配置详情 */
  async getInterfaceConfig(configId: number): Promise<InterfaceConfigResponse> {
    const { data } = await systemApiClient.get<InterfaceConfigResponse>(
      `/interface-configs/${configId}`,
    )
    return data
  },

  /** 创建接口配置 */
  async createInterfaceConfig(configData: {
    interface_code: string
    interface_name: string
    interface_type: string
    endpoint_url: string
    request_method?: string
    request_headers?: Record<string, unknown> | null
    auth_type?: string | null
    auth_config?: Record<string, unknown> | null
    timeout_seconds?: number
    retry_count?: number
  }): Promise<InterfaceConfigResponse> {
    const { data } = await systemApiClient.post<InterfaceConfigResponse>(
      `/interface-configs`,
      configData,
    )
    return data
  },

  /** 更新接口配置 */
  async updateInterfaceConfig(
    configId: number,
    configData: {
      interface_code?: string | null
      interface_name?: string | null
      interface_type?: string | null
      endpoint_url?: string | null
      request_method?: string | null
      request_headers?: Record<string, unknown> | null
      auth_type?: string | null
      auth_config?: Record<string, unknown> | null
      timeout_seconds?: number | null
      retry_count?: number | null
      is_active?: boolean | null
    },
  ): Promise<InterfaceConfigResponse> {
    const { data } = await systemApiClient.put<InterfaceConfigResponse>(
      `/interface-configs/${configId}`,
      configData,
    )
    return data
  },

  /** 删除接口配置 */
  async deleteInterfaceConfig(configId: number): Promise<void> {
    await systemApiClient.delete(
      `/interface-configs/${configId}`,
    )
  },

  /** 测试接口连接 */
  async testInterfaceConfig(configId: number): Promise<TestConnectionResponse> {
    const { data } = await systemApiClient.post<TestConnectionResponse>(
      `/interface-configs/${configId}/test`,
    )
    return data
  },

  // ===== 提示词模板 =====

  /** 获取提示词模板列表 */
  async listPromptTemplates(params?: {
    template_type?: string
    archive_type?: string
    division_id?: number
    is_active?: boolean
  }): Promise<PromptTemplateResponse[]> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await systemApiClient.get<PromptTemplateResponse[]>(
      `/prompt-templates`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取提示词模板详情 */
  async getPromptTemplate(templateId: number): Promise<PromptTemplateResponse> {
    const { data } = await systemApiClient.get<PromptTemplateResponse>(
      `/prompt-templates/${templateId}`,
    )
    return data
  },

  /** 创建提示词模板 */
  async createPromptTemplate(templateData: {
    template_name: string
    template_type: string
    content: string
    archive_type?: string | null
    is_public?: boolean
    division_id?: number | null
  }): Promise<PromptTemplateResponse> {
    const { data } = await systemApiClient.post<PromptTemplateResponse>(
      `/prompt-templates`,
      templateData,
    )
    return data
  },

  /** 更新提示词模板 */
  async updatePromptTemplate(
    templateId: number,
    templateData: {
      template_name?: string | null
      template_type?: string | null
      content?: string | null
      archive_type?: string | null
      is_public?: boolean | null
      division_id?: number | null
      is_active?: boolean | null
    },
  ): Promise<PromptTemplateResponse> {
    const { data } = await systemApiClient.put<PromptTemplateResponse>(
      `/prompt-templates/${templateId}`,
      templateData,
    )
    return data
  },

  /** 删除提示词模板 */
  async deletePromptTemplate(templateId: number): Promise<void> {
    await systemApiClient.delete(
      `/prompt-templates/${templateId}`,
    )
  },
}

export default systemApi
