/**
 * 档案批次管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { ArchiveBatchListPage } from "@/systems/data_governance/archive-batch"

export const Route = createFileRoute("/_layout/data-governance/archive-batch")({
  component: ArchiveBatchListPage,
})
