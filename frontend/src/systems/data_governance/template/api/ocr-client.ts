/**
 * OCR API 客户端
 * 调用 OCR 模板管理、任务管理、验证管理接口
 */

import axios from "axios"
import { useDistrictStore } from "@/hooks/useDistrictStore"

const OCR_API_BASE = "/api/v1/dg/ocr"
const OCR_API_URL = import.meta.env.VITE_OCR_API_URL ?? ""

function resolveDivisionId(explicit?: number | string): number | string | undefined {
  if (explicit !== undefined && explicit !== null && explicit !== "") return explicit
  const { selectedDivisionId } = useDistrictStore.getState()
  return selectedDivisionId ?? undefined
}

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
  const { userDivisionIds, loading } = useDistrictStore.getState()
  if (!loading) {
    config.headers["x-division-ids"] = userDivisionIds.join(",")
  }
  return config
})

// 响应拦截器 - 处理 401 未授权，自动退出登录
ocrApiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

import type {
  BatchConflictResolveRequest,
  ConflictResolveRequest,
  FieldConflictResponse,
  MessageResponse,
  OcrSubtaskResultResponse,
  OcrTaskCreate,
  OcrTaskDetailResponse,
  OcrTaskResponse,
  OcrTemplateCreate,
  OcrTemplateDetailResponse,
  OcrTemplateResponse,
  OcrTemplateUpdate,
  PaginatedResponse,
  PromptTemplateCreate,
  PromptTemplateListResponse,
  PromptTemplateResponse,
  PromptTemplateUpdate,
  ReviewWorkbenchBatchUpdateRequest,
  ReviewWorkbenchBusinessResponse,
  ReviewWorkbenchOptionsResponse,
  SatisfactionRating,
  TemplateValidationResponse,
  ValidationCreate,
  ValidationResultResponse,
} from "./ocr-types"

export const ocrApi = {
  // ===== 模板管理 =====

  /** 获取模板列表 */
  async listTemplates(params?: {
    page?: number
    page_size?: number
    division_id?: number
    archive_type?: string
    status?: string
  }): Promise<PaginatedResponse<OcrTemplateResponse>> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<
      PaginatedResponse<OcrTemplateResponse>
    >(`${OCR_API_BASE}/templates`, { params: mergedParams })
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

  /** 获取模板字段映射配置 */
  async getTemplateFields(templateId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.get<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}/fields`,
    )
    return data
  },

  /** 更新模板字段映射配置 */
  async updateTemplateFields(
    templateId: string,
    fields: Array<{
      business_field_id: string
      business_field_name: string
      field_type: string
      field_priority?: number
      archive_type_priority?: number
      description?: string | null
      enum_values?: string[] | null
      return_fields: Array<{
        label: string
        json_key: string
        priority?: number
      }>
    }>,
    changeDescription?: string,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.put<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}/fields`,
      fields,
      { params: { change_description: changeDescription } },
    )
    return data
  },

  /** 回滚模板到指定版本 */
  async rollbackTemplateVersion(
    templateId: string,
    versionId: number,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/templates/${templateId}/rollback/${versionId}`,
    )
    return data
  },

  // ===== 任务管理 =====

  /** 获取任务列表 */
  async listTasks(params?: {
    page?: number
    page_size?: number
    division_id?: number
    status?: string
    priority?: string
    batch_id?: number
  }): Promise<PaginatedResponse<OcrTaskResponse>> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<PaginatedResponse<OcrTaskResponse>>(
      `${OCR_API_BASE}/tasks`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取任务详情 */
  async getTask(
    taskId: string,
    params?: { division_id?: number },
  ): Promise<OcrTaskDetailResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<OcrTaskDetailResponse>(
      `${OCR_API_BASE}/tasks/${taskId}`,
      { params: mergedParams },
    )
    return data
  },

  /** 创建OCR任务 */
  async createTask(task: OcrTaskCreate): Promise<MessageResponse> {
    const payload = {
      ...task,
      division_id: resolveDivisionId(task.division_id),
    }
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks`,
      payload,
    )
    return data
  },

  /** 暂停任务 */
  async pauseTask(taskId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks/${taskId}/pause`,
    )
    return data
  },

  /** 恢复任务 */
  async resumeTask(taskId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks/${taskId}/resume`,
    )
    return data
  },

  /** 取消任务 */
  async cancelTask(taskId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks/${taskId}/cancel`,
    )
    return data
  },

  /** 重试失败的任务 */
  async retryTask(taskId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks/${taskId}/retry`,
    )
    return data
  },

  /** 重试失败的子任务 */
  async retrySubtask(subtaskId: string): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/tasks/subtasks/${subtaskId}/retry`,
    )
    return data
  },

  /** 获取子任务的OCR解析结果 */
  async getSubtaskResult(subtaskId: number): Promise<OcrSubtaskResultResponse> {
    const { data } = await ocrApiClient.get<OcrSubtaskResultResponse>(
      `${OCR_API_BASE}/tasks/subtasks/${subtaskId}/result`,
    )
    return data
  },

  // ===== 验证管理 =====

  /** 获取验证记录列表 */
  async listValidations(params?: {
    page?: number
    page_size?: number
    template_id?: string
    status?: string
    division_id?: string
  }): Promise<PaginatedResponse<TemplateValidationResponse>> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<
      PaginatedResponse<TemplateValidationResponse>
    >(`${OCR_API_BASE}/validations`, { params: mergedParams })
    return data
  },

  /** 获取验证详情 */
  async getValidation(
    validationId: string,
    divisionId?: string,
  ): Promise<TemplateValidationResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.get<TemplateValidationResponse>(
      `${OCR_API_BASE}/validations/${validationId}`,
      { params },
    )
    return data
  },

  /** 获取验证结果详情（包含任务、子任务、字段结果） */
  async getValidationResults(
    validationId: string,
    divisionId?: string,
  ): Promise<ValidationResultResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.get<ValidationResultResponse>(
      `${OCR_API_BASE}/validations/${validationId}/results`,
      { params },
    )
    return data
  },

  /** 提交满意度反馈 */
  async submitFeedback(
    validationId: string,
    rating: SatisfactionRating,
    feedback?: string,
    validatedBy?: string,
    divisionId?: string,
  ): Promise<MessageResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations/${validationId}/feedback`,
      {
        satisfaction_rating: rating,
        satisfaction_feedback: feedback,
        validated_by: validatedBy,
      },
      { params },
    )
    return data
  },

  /** 创建模板验证 */
  async createValidation(
    validation: ValidationCreate,
  ): Promise<MessageResponse> {
    const payload = {
      ...validation,
      division_id: resolveDivisionId(validation.division_id),
    }
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations`,
      payload,
    )
    return data
  },

  // ===== 审阅工作台 =====

  /** 获取审阅工作台筛选项 */
  async getReviewWorkbenchOptions(params?: {
    batch_id?: number
    division_id?: number
  }): Promise<ReviewWorkbenchOptionsResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<ReviewWorkbenchOptionsResponse>(
      `${OCR_API_BASE}/review-workbench/options`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取审阅业务列表 */
  async listReviewWorkbenchBusinesses(params?: {
    batch_id?: number
    archive_type?: string
    division_id?: number
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<ReviewWorkbenchBusinessResponse>> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<
      PaginatedResponse<ReviewWorkbenchBusinessResponse>
    >(`${OCR_API_BASE}/review-workbench/businesses`, { params: mergedParams })
    return data
  },

  /** 获取单笔业务审阅详情 */
  async getReviewWorkbenchBusiness(
    resultId: number,
    params?: { division_id?: number },
  ): Promise<ReviewWorkbenchBusinessResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<ReviewWorkbenchBusinessResponse>(
      `${OCR_API_BASE}/review-workbench/businesses/${resultId}`,
      { params: mergedParams },
    )
    return data
  },

  /** 批量更新字段审阅结果 */
  async updateReviewWorkbenchFields(
    resultId: number,
    request: ReviewWorkbenchBatchUpdateRequest,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.put<MessageResponse>(
      `${OCR_API_BASE}/review-workbench/businesses/${resultId}/fields`,
      request,
    )
    return data
  },

  // ===== 冲突管理 =====

  /** 获取验证记录的冲突列表 */
  async listValidationConflicts(
    validationId: string,
    params?: { page?: number; page_size?: number },
  ): Promise<PaginatedResponse<FieldConflictResponse>> {
    const { data } = await ocrApiClient.get<
      PaginatedResponse<FieldConflictResponse>
    >(`${OCR_API_BASE}/validations/${validationId}/conflicts`, { params })
    return data
  },

  /** 解决单个冲突 */
  async resolveConflict(
    validationId: string,
    conflictId: string,
    resolveData: ConflictResolveRequest,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations/${validationId}/conflicts/${conflictId}/resolve`,
      resolveData,
    )
    return data
  },

  /** 批量解决冲突 */
  async batchResolveConflicts(
    validationId: string,
    resolveData: BatchConflictResolveRequest,
  ): Promise<MessageResponse> {
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/validations/${validationId}/conflicts/batch-resolve`,
      resolveData,
    )
    return data
  },

  // ===== 提示词模板 =====

  /** 获取提示词模板列表 */
  async listPromptTemplates(params?: {
    category?: string
    search?: string
    page?: number
    page_size?: number
    division_id?: string
  }): Promise<PromptTemplateListResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await ocrApiClient.get<PromptTemplateListResponse>(
      `${OCR_API_BASE}/prompt-templates`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取提示词模板详情 */
  async getPromptTemplate(
    promptTemplateId: number,
    divisionId?: string,
  ): Promise<PromptTemplateResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.get<PromptTemplateResponse>(
      `${OCR_API_BASE}/prompt-templates/${promptTemplateId}`,
      { params },
    )
    return data
  },

  /** 创建提示词模板 */
  async createPromptTemplate(
    template: PromptTemplateCreate,
    divisionId?: string,
  ): Promise<MessageResponse> {
    const payload = {
      ...template,
      division_id: resolveDivisionId(template.division_id ?? divisionId),
    }
    const { data } = await ocrApiClient.post<MessageResponse>(
      `${OCR_API_BASE}/prompt-templates`,
      payload,
    )
    return data
  },

  /** 更新提示词模板 */
  async updatePromptTemplate(
    promptTemplateId: number,
    template: PromptTemplateUpdate,
    divisionId?: string,
  ): Promise<MessageResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.put<MessageResponse>(
      `${OCR_API_BASE}/prompt-templates/${promptTemplateId}`,
      template,
      { params },
    )
    return data
  },

  /** 删除提示词模板 */
  async deletePromptTemplate(
    promptTemplateId: number,
    divisionId?: string,
  ): Promise<MessageResponse> {
    const params = {
      division_id: resolveDivisionId(divisionId),
    }
    const { data } = await ocrApiClient.delete<MessageResponse>(
      `${OCR_API_BASE}/prompt-templates/${promptTemplateId}`,
      { params },
    )
    return data
  },
}

export default ocrApi
