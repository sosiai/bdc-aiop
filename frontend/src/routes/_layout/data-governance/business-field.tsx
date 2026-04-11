/**
 * 业务字段管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { BusinessFieldListPage } from "@/systems/data_governance/field/pages/BusinessFieldListPage"

export const Route = createFileRoute("/_layout/data-governance/business-field")(
  {
    component: BusinessFieldListPage,
  },
)
