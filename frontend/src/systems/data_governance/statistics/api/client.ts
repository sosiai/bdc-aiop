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
  data: StatisticsOverviewData
}

export interface StatisticsOverviewData {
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

function normalizeOverviewResponse(
  payload: StatisticsOverviewResponse | StatisticsOverviewData,
): StatisticsOverviewResponse {
  if ("data" in payload) {
    return payload
  }
  return { success: true, data: payload }
}

export const statisticsApi = {
  async getOverview(): Promise<StatisticsOverviewResponse> {
    const response = await fetch(`${API_BASE}/dg/statistics/overview`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return normalizeOverviewResponse(await response.json())
  },

  async getTrend(
    params: { days?: number; start_date?: string; end_date?: string } = {},
  ): Promise<TaskTrendResponse> {
    const searchParams = new URLSearchParams()
    if (params.days) searchParams.set("days", String(params.days))
    if (params.start_date) searchParams.set("start_date", params.start_date)
    if (params.end_date) searchParams.set("end_date", params.end_date)
    const query = searchParams.toString()
    const response = await fetch(
      `${API_BASE}/dg/statistics/trend${query ? `?${query}` : ""}`,
    )
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },

  async getArchiveTypeStats(
    params: { start_date?: string; end_date?: string } = {},
  ): Promise<ArchiveTypeStatsResponse> {
    const searchParams = new URLSearchParams()
    if (params.start_date) searchParams.set("start_date", params.start_date)
    if (params.end_date) searchParams.set("end_date", params.end_date)
    const query = searchParams.toString()
    const response = await fetch(
      `${API_BASE}/dg/statistics/archive-types${query ? `?${query}` : ""}`,
    )
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },
}
