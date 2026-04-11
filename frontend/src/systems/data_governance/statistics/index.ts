/**
 * 统计模块
 *
 * @module systems/data_governance/statistics
 */

export type {
  ArchiveTypeStatsItem,
  ArchiveTypeStatsResponse,
  QueueBacklogItem,
  StatisticsOverviewResponse,
  TaskTrendItem,
  TaskTrendResponse,
} from "./api/client"

// API 客户端
export { statisticsApi } from "./api/client"
// 页面
export { StatisticsDashboardPage } from "./pages/DashboardPage"
