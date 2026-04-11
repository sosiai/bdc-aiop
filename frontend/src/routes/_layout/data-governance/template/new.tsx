/**
 * OCR 新建模板页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { TemplateValidationPage } from "@/systems/data_governance/template/pages/TemplateValidationPage"

export const Route = createFileRoute("/_layout/data-governance/template/new")({
  component: TemplateValidationPage,
})
