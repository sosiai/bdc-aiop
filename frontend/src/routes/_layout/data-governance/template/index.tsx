/**
 * OCR 模板列表页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { TemplateListPage } from "@/systems/data_governance/template/pages/TemplateListPage"

export const Route = createFileRoute("/_layout/data-governance/template/")({
  component: TemplateListPage,
})
