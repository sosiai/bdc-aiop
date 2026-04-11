/**
 * 档案类型管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { ArchiveTypeListPage } from "@/systems/data_governance/archive-type/pages/ArchiveTypeListPage"

export const Route = createFileRoute("/_layout/data-governance/archive-type")({
  component: ArchiveTypeListPage,
})
