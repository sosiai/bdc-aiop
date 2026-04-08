/**
 * 接口配置管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { InterfaceConfigListPage } from "@/systems/data_governance/interface-config/pages/InterfaceConfigListPage"

export const Route = createFileRoute(
  "/_layout/data-governance/interface-config",
)({
  component: InterfaceConfigListPage,
})
