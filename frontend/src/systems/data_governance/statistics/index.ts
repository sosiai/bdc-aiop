/**
 * 统计模块
 *
 * @module systems/data_governance/statistics
 */

// 页面
export { StatisticsDashboardPage } from "./pages/DashboardPage"

// API 客户端
export { statisticsApi } from "./api/client"
export type {
  StatisticsOverviewResponse,
  TaskTrendResponse,
  TaskTrendItem,
  ArchiveTypeStatsResponse,
  ArchiveTypeStatsItem,
  QueueBacklogItem,
} from "./api/client"
