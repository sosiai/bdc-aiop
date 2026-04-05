/**
 * OCR 任务详情页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { TaskDetailPage } from "@/systems/data_governance/ocr/pages/TaskDetailPage"

export const Route = createFileRoute(
  "/_layout/data-governance/ocr/tasks/$taskId",
)({
  component: TaskDetailPageWrapper,
})

function TaskDetailPageWrapper() {
  const { taskId } = Route.useParams()
  return <TaskDetailPage taskId={taskId} />
}
