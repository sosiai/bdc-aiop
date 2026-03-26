/**
 * OCR API 客户端
 * 调用 OCR 模板管理、任务管理、验证管理接口
 */

import axios from "axios"

const OCR_API_BASE = "/api/v1/dg/ocr"
const OCR_API_URL = import.meta.env.VITE_OCR_API_URL ?? ""

const ocrApiClient = axios.create({
  // 优先使用显式环境变量；未配置时走同源 + Vite proxy
  baseURL: OCR_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

// 请求拦截器 - 添加 auth token
ocrApiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

import type {
  MessageResponse,
  OcrTaskCreate,
  OcrTaskDetailResponse,
  OcrTaskResponse,
  OcrTemplateCreate,
  OcrTemplateDetailResponse,
  OcrTemplateResponse,
  OcrTemplateUpdate,
  PaginatedResponse,
  SatisfactionRating,
  TemplateValidationResponse,
  ValidationCreate,
} from "./ocr-types"

export const ocrApi = {
  // ===== 模板管理 =====

  /** 获取模板列表 */
  async listTemplates(params?: {
    page?: number
    page_size?: number
    archive_type?: string
    status?: string
  }): Promise<PaginatedResponse<OcrTemplateResponse>> {
    const { data } = await ocrApiClient.get<
      PaginatedResponse<OcrTemplateResponse>
    >(`${OCR_API_BASE}/templates`, { params })
    return data
  },

  /** 获取模板详情 */
  async getTemplate(templateId: string): Promise<OcrTemplateDetailResponse> {
    const { data } = await ocrApiClient.get<OcrTemplateDetailResponse>(
      `${OCR_API_BASE}/templates/${templateId}`,
    )
    return data
  },

  /** 创建模板 */
  async createTemplate(template: OcrTemplateCreate): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/templates`,
      template,
    )
    return data
  },

  /** 更新模板 */
  async updateTemplate(
    templateId: string,
    template: OcrTemplateUpdate,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.put<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}`,
      template,
    )
    return data
  },

  /** 删除模板 */
  async deleteTemplate(templateId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.delete<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}`,
    )
    return data
  },

  /** 发布模板 */
  async publishTemplate(templateId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}/publish`,
    )
    return data
  },

  // ===== 任务管理 =====

  /** 获取任务列表 */
  async listTasks(params?: {
    page?: number
    page_size?: number
    status?: string
    priority?: string
  }): Promise<PaginatedResponse<OcrTaskResponse>> {
    const { data } = await ocrApiClient.get<PaginatedResponse<OcrTaskResponse>>(
      `${OCR_API_BASE}/tasks`,
      { params },
    )
    return data
  },

  /** 获取任务详情 */
  async getTask(taskId: string): Promise<OcrTaskDetailResponse> {
    const { data } = await ocrApiClient.get<OcrTaskDetailResponse>(
      `${OCR_API_BASE}/tasks/${taskId}`,
    )
    return data
  },

  /** 创建OCR任务 */
  async createTask(task: OcrTaskCreate): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks`,
      task,
    )
    return data
  },

  // ===== 验证管理 =====

  /** 获取验证记录列表 */
  async listValidations(params?: {
    page?: number
    page_size?: number
    template_id?: string
  }): Promise<PaginatedResponse<TemplateValidationResponse>> {
    const { data } = await ocrApiClient.get<
      PaginatedResponse<TemplateValidationResponse>
    >(`${OCR_API_BASE}/validations`, { params })
    return data
  },

  /** 获取验证详情 */
  async getValidation(
    validationId: string,
  ): Promise<TemplateValidationResponse> {
    const { data } = await ocrApiClient.get<TemplateValidationResponse>(
      `${OCR_API_BASE}/validations/${validationId}`,
    )
    return data
  },

  /** 提交满意度反馈 */
  async submitFeedback(
    validationId: string,
    rating: SatisfactionRating,
    feedback?: string,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations/${validationId}/feedback`,
      { satisfaction_rating: rating, satisfaction_feedback: feedback },
    )
    return data
  },

  /** 创建模板验证 */
  async createValidation(
    validation: ValidationCreate,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations`,
      validation,
    )
    return data
  },
}

export default ocrApi
