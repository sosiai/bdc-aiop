/**
 * 预警规则管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { AlertRuleListPage } from "@/systems/data_governance/alert"

export const Route = createFileRoute("/_layout/data-governance/alert-rules")({
  component: AlertRuleListPage,
})
