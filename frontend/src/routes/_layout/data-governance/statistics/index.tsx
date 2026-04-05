/**
 * 统计看板页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { StatisticsDashboardPage } from "@/systems/data_governance/statistics"

export const Route = createFileRoute("/_layout/data-governance/statistics/")({
  component: StatisticsDashboardPageWrapper,
})

function StatisticsDashboardPageWrapper() {
  return <StatisticsDashboardPage />
}
