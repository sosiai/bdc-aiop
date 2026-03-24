/**
 * 档案管理列表页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { ArchiveListPage } from "@/systems/data_governance/archive/pages/ArchiveListPage"

export const Route = createFileRoute("/_layout/data-governance/archive/")({
  component: ArchiveListPage,
})
