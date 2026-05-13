/**
 * Verification API 客户端
 * 调用 archive-api 的验证任务接口
 */

import axios from "axios"
import { useDistrictStore } from "@/hooks/useDistrictStore"
import { getDivisionRequestHeaders } from "../../shared/division-headers"

const VERIFICATION_API_BASE = "/api/v1/dg/verification"
const ARCHIVE_API_URL = import.meta.env.VITE_ARCHIVE_API_URL ?? ""

const verificationApiClient = axios.create({
  baseURL: ARCHIVE_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

function resolveDivisionId(explicit?: number): number | undefined {
  if (explicit !== undefined) return explicit
  const { selectedDivisionId } = useDistrictStore.getState()
  return selectedDivisionId ?? undefined
}

// 请求拦截器 - 添加 auth token
verificationApiClient.interceptors.request.use((config) => {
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

// 响应拦截器 - 处理 401 未授权
verificationApiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

/** 验证任务响应 */
export interface VerificationTaskResponse {
  id: number
  validation_id: number
  archive_id: number
  field_name: string
  ocr_value: string
  confidence: number
  verified_value: string | null
  status: "pending" | "verified" | "rejected"
  verified_by: number | null
  verified_at: string | null
  notes: string | null
  created_at: string | null
}

/** 验证任务创建 */
export interface VerificationTaskCreate {
  validation_id: number
  archive_id: number
  field_name: string
  ocr_value: string
  confidence: number
}

/** 验证任务更新 */
export interface VerificationTaskUpdate {
  verified_value?: string | null
  status?: "pending" | "verified" | "rejected"
  notes?: string | null
}

/** 验证队列响应 */
export interface VerificationQueueResponse {
  total: number
  page: number
  page_size: number
  total_pages: number
  items: VerificationTaskResponse[]
}

export const verificationApi = {
  /** 获取验证任务队列 */
  async listTasks(params?: {
    page?: number
    page_size?: number
    division_id?: number
    status?: string
  }): Promise<VerificationQueueResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await verificationApiClient.get<VerificationQueueResponse>(
      `${VERIFICATION_API_BASE}/tasks`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取单个验证任务 */
  async getTask(taskId: number): Promise<VerificationTaskResponse> {
    const { data } = await verificationApiClient.get<VerificationTaskResponse>(
      `${VERIFICATION_API_BASE}/tasks/${taskId}`,
    )
    return data
  },

  /** 创建验证任务 */
  async createTask(task: VerificationTaskCreate): Promise<VerificationTaskResponse> {
    const { data } = await verificationApiClient.post<VerificationTaskResponse>(
      `${VERIFICATION_API_BASE}/tasks`,
      task,
    )
    return data
  },

  /** 更新验证任务 */
  async updateTask(
    taskId: number,
    update: VerificationTaskUpdate,
  ): Promise<VerificationTaskResponse> {
    const { data } = await verificationApiClient.patch<VerificationTaskResponse>(
      `${VERIFICATION_API_BASE}/tasks/${taskId}`,
      update,
    )
    return data
  },

  /** 删除验证任务 */
  async deleteTask(taskId: number): Promise<{ success: boolean }> {
    const { data } = await verificationApiClient.delete<{ success: boolean }>(
      `${VERIFICATION_API_BASE}/tasks/${taskId}`,
    )
    return data
  },
}

export default verificationApi
