/**
 * 预警记录页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { AlertRecordListPage } from "@/systems/data_governance/alert"

export const Route = createFileRoute("/_layout/data-governance/alert-records")({
  component: AlertRecordListPage,
})
