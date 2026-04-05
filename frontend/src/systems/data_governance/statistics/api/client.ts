/**
 * 统计 API 客户端
 */

export interface QueueBacklogItem {
  high: number
  normal: number
  low: number
}

export interface StatisticsOverviewResponse {
  success: boolean
  data: {
    today_processed: number
    today_total: number
    today_success_rate: number
    avg_processing_time_ms: number
    pending_tasks: number
    processing_tasks: number
    completed_tasks: number
    failed_tasks: number
    queue_backlog: QueueBacklogItem
  }
}

export interface TaskTrendItem {
  date: string
  created_count: number
  completed_count: number
  success_count: number
  failed_count: number
  success_rate: number
}

export interface TaskTrendResponse {
  success: boolean
  data: TaskTrendItem[]
}

export interface ArchiveTypeStatsItem {
  archive_type: string
  total_count: number
  success_count: number
  failed_count: number
  success_rate: number
}

export interface ArchiveTypeStatsResponse {
  success: boolean
  data: ArchiveTypeStatsItem[]
}

const API_BASE = "/api/v1"

export const statisticsApi = {
  async getOverview(): Promise<StatisticsOverviewResponse> {
    const response = await fetch(`${API_BASE}/dg/statistics/overview`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },

  async getTrend(days = 7): Promise<TaskTrendResponse> {
    const response = await fetch(`${API_BASE}/dg/statistics/trend?days=${days}`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },

  async getArchiveTypeStats(): Promise<ArchiveTypeStatsResponse> {
    const response = await fetch(`${API_BASE}/dg/statistics/archive-types`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },
}
