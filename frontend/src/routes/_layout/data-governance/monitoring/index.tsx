/**
 * 实时监控页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { MonitoringPage } from "@/systems/data_governance/monitoring"

export const Route = createFileRoute("/_layout/data-governance/monitoring/")({
  component: MonitoringPageWrapper,
})

function MonitoringPageWrapper() {
  return <MonitoringPage />
}
