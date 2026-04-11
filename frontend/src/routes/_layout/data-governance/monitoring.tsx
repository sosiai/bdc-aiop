/**
 * 实时监控页面路由父级
 */
import { createFileRoute, Outlet } from "@tanstack/react-router"

export const Route = createFileRoute("/_layout/data-governance/monitoring")({
  component: MonitoringLayout,
})

function MonitoringLayout() {
  return <Outlet />
}
