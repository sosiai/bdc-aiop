/**
 * 统计页面路由父级
 */
import { createFileRoute, Outlet } from "@tanstack/react-router"

export const Route = createFileRoute("/_layout/data-governance/statistics")({
  component: StatisticsLayout,
})

function StatisticsLayout() {
  return <Outlet />
}
