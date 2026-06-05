/**
 * 统计 API 客户端
 */

import { useDistrictStore } from "@/hooks/useDistrictStore"
import { getDivisionHeaderValue } from "../../shared/division-headers"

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

export interface BatchOcrStatsItem {
  batch_id: number
  ocr_task_count: number
  ocr_completed_count: number
  ocr_subtask_total: number
  ocr_subtask_completed: number
  ocr_result_count: number
  accuracy_rate: number | null
}

export interface BatchOcrStatsResponse {
  success: boolean
  data: BatchOcrStatsItem[]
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
    const divisionId = useDistrictStore.getState().selectedDivisionId
    const divisionHeader = getDivisionHeaderValue()
    const response = await fetch(
      `${API_BASE}/dg/statistics/overview${divisionId ? `?division_id=${encodeURIComponent(String(divisionId))}` : ""}`,
      {
        headers: divisionHeader
          ? { "x-division-ids": divisionHeader, Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` }
          : { Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` },
      },
    )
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
    const divisionId = useDistrictStore.getState().selectedDivisionId
    const divisionHeader = getDivisionHeaderValue()
    if (divisionId !== null && divisionId !== undefined) {
      searchParams.set("division_id", String(divisionId))
    }
    const query = searchParams.toString()
    const response = await fetch(
      `${API_BASE}/dg/statistics/trend${query ? `?${query}` : ""}`,
      {
        headers: divisionHeader
          ? { "x-division-ids": divisionHeader, Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` }
          : { Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` },
      },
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
    const divisionId = useDistrictStore.getState().selectedDivisionId
    const divisionHeader = getDivisionHeaderValue()
    if (divisionId !== null && divisionId !== undefined) {
      searchParams.set("division_id", String(divisionId))
    }
    const query = searchParams.toString()
    const response = await fetch(
      `${API_BASE}/dg/statistics/archive-types${query ? `?${query}` : ""}`,
      {
        headers: divisionHeader
          ? { "x-division-ids": divisionHeader, Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` }
          : { Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` },
      },
    )
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },

  async getBatchOcrStats(): Promise<BatchOcrStatsResponse> {
    const divisionId = useDistrictStore.getState().selectedDivisionId
    const divisionHeader = getDivisionHeaderValue()
    const response = await fetch(
      `${API_BASE}/dg/statistics/batches${divisionId ? `?division_id=${encodeURIComponent(String(divisionId))}` : ""}`,
      {
        headers: divisionHeader
          ? { "x-division-ids": divisionHeader, Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` }
          : { Authorization: `Bearer ${localStorage.getItem("access_token") || ""}` },
      },
    )
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return response.json()
  },
}
