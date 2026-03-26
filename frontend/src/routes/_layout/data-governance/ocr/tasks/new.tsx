/**
 * OCR 任务创建页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { TaskCreatePage } from "@/systems/data_governance/ocr/pages/TaskCreatePage"

export const Route = createFileRoute("/_layout/data-governance/ocr/tasks/new")({
  component: TaskCreatePage,
})
