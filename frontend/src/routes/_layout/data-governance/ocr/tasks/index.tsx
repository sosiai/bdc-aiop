/**
 * OCR 任务列表页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { TaskListPage } from "@/systems/data_governance/ocr/pages/TaskListPage"

export const Route = createFileRoute("/_layout/data-governance/ocr/tasks/")({
  component: TaskListPage,
})
