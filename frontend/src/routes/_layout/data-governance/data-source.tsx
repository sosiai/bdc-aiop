/**
 * 数据源配置管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { DataSourceListPage } from "@/systems/data_governance/data-source/pages/DataSourceListPage"

export const Route = createFileRoute("/_layout/data-governance/data-source")({
  component: DataSourceListPage,
})
