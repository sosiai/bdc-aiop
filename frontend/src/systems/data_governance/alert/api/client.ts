import axios from "axios"

const BASE_PATH = "/api/v1/dg/alerts"
const MAIN_API_URL = import.meta.env.VITE_MAIN_API_URL ?? ""

const alertApiClient = axios.create({
  baseURL: MAIN_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

alertApiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

alertApiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

export interface AlertRule {
  id: number
  rule_name: string
  alert_type: string
  threshold_value: number
  threshold_period_minutes: number
  enabled: boolean
  division_id: number | null
  notify_emails: string | null
  description: string | null
  created_at: string
  updated_at: string | null
}

export interface AlertRecord {
  id: number
  rule_id: number | null
  alert_type: string
  trigger_value: number
  threshold_value: number
  message: string
  is_resolved: boolean
  resolved_at: string | null
  resolved_by: number | null
  division_id: number | null
  created_at: string
}

export interface AlertRuleCreate {
  rule_name: string
  alert_type: string
  threshold_value: number
  threshold_period_minutes?: number
  enabled?: boolean
  division_id?: number | null
  notify_emails?: string | null
  description?: string | null
}

export interface AlertRuleUpdate {
  rule_name?: string
  alert_type?: string
  threshold_value?: number
  threshold_period_minutes?: number
  enabled?: boolean
  division_id?: number | null
  notify_emails?: string | null
  description?: string | null
}

export const alertApi = {
  async listRules(params?: {
    division_id?: number
    enabled?: boolean
  }): Promise<{ data: AlertRule[]; total: number }> {
    const response = await alertApiClient.get<{
      success: boolean
      data: AlertRule[]
      total: number
    }>(`${BASE_PATH}/rules`, { params })
    return response.data
  },

  async getRule(id: number): Promise<AlertRule> {
    const response = await alertApiClient.get<{
      success: boolean
      data: AlertRule
    }>(`${BASE_PATH}/rules/${id}`)
    return response.data.data
  },

  async createRule(data: AlertRuleCreate): Promise<AlertRule> {
    const response = await alertApiClient.post<{
      success: boolean
      data: AlertRule
    }>(`${BASE_PATH}/rules`, data)
    return response.data.data
  },

  async updateRule(id: number, data: AlertRuleUpdate): Promise<AlertRule> {
    const response = await alertApiClient.put<{
      success: boolean
      data: AlertRule
    }>(`${BASE_PATH}/rules/${id}`, data)
    return response.data.data
  },

  async deleteRule(id: number): Promise<void> {
    await alertApiClient.delete(`${BASE_PATH}/rules/${id}`)
  },

  async listRecords(params?: {
    division_id?: number
    is_resolved?: boolean
    alert_type?: string
    page?: number
    page_size?: number
  }): Promise<{
    data: AlertRecord[]
    total: number
    page: number
    page_size: number
  }> {
    const response = await alertApiClient.get<{
      success: boolean
      data: AlertRecord[]
      total: number
      page: number
      page_size: number
    }>(`${BASE_PATH}/records`, { params })
    return response.data
  },

  async getRecord(id: number): Promise<AlertRecord> {
    const response = await alertApiClient.get<{
      success: boolean
      data: AlertRecord
    }>(`${BASE_PATH}/records/${id}`)
    return response.data.data
  },

  async resolveRecord(id: number): Promise<AlertRecord> {
    const response = await alertApiClient.post<{
      success: boolean
      data: AlertRecord
    }>(`${BASE_PATH}/records/${id}/resolve`)
    return response.data.data
  },

  async testNotification(ruleId: number): Promise<{
    success: boolean
    message: string
  }> {
    const response = await alertApiClient.post<{
      success: boolean
      message: string
    }>(`${BASE_PATH}/rules/${ruleId}/test-notify`)
    return response.data
  },
}

export const ALERT_TYPES = [
  { value: "SUCCESS_RATE", label: "识别成功率" },
  { value: "QUEUE_BACKLOG", label: "队列积压" },
  { value: "PROCESSING_TIME", label: "处理超时" },
] as const

export type AlertType = (typeof ALERT_TYPES)[number]["value"]
