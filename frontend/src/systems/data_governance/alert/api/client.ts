import { apiClient } from "@/api/client"

const BASE_PATH = "/dg/alerts"

// ===== Types =====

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

// ===== API Client =====

export const alertApi = {
  // 预警规则
  async listRules(params?: {
    division_id?: number
    enabled?: boolean
  }): Promise<{ data: AlertRule[]; total: number }> {
    const response = await apiClient.get<{ success: boolean; data: AlertRule[]; total: number }>(
      `${BASE_PATH}/rules`,
      { params }
    )
    return response.data
  },

  async getRule(id: number): Promise<AlertRule> {
    const response = await apiClient.get<{ success: boolean; data: AlertRule }>(
      `${BASE_PATH}/rules/${id}`
    )
    return response.data.data
  },

  async createRule(data: AlertRuleCreate): Promise<AlertRule> {
    const response = await apiClient.post<{ success: boolean; data: AlertRule }>(
      `${BASE_PATH}/rules`,
      data
    )
    return response.data
  },

  async updateRule(id: number, data: AlertRuleUpdate): Promise<AlertRule> {
    const response = await apiClient.put<{ success: boolean; data: AlertRule }>(
      `${BASE_PATH}/rules/${id}`,
      data
    )
    return response.data
  },

  async deleteRule(id: number): Promise<void> {
    await apiClient.delete(`${BASE_PATH}/rules/${id}`)
  },

  // 预警记录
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
    const response = await apiClient.get<{
      success: boolean
      data: AlertRecord[]
      total: number
      page: number
      page_size: number
    }>(`${BASE_PATH}/records`, { params })
    return response.data
  },

  async getRecord(id: number): Promise<AlertRecord> {
    const response = await apiClient.get<{ success: boolean; data: AlertRecord }>(
      `${BASE_PATH}/records/${id}`
    )
    return response.data
  },

  async resolveRecord(id: number): Promise<AlertRecord> {
    const response = await apiClient.post<{ success: boolean; data: AlertRecord }>(
      `${BASE_PATH}/records/${id}/resolve`
    )
    return response.data
  },
}

// ===== 常量 =====

export const ALERT_TYPES = [
  { value: "SUCCESS_RATE", label: "识别成功率" },
  { value: "QUEUE_BACKLOG", label: "队列积压" },
  { value: "PROCESSING_TIME", label: "处理超时" },
] as const

export type AlertType = (typeof ALERT_TYPES)[number]["value"]
