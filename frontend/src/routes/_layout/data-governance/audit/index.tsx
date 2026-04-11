/**
 * 审计日志页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { AuditLogListPage } from "@/systems/data_governance/audit/pages/AuditLogListPage"

export const Route = createFileRoute("/_layout/data-governance/audit/")({
  component: AuditLogListPage,
})
