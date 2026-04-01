/**
 * OCR 任务路由布局
 * 提供 /data-governance/ocr/tasks 下的子路由布局
 */
import { createFileRoute, Outlet } from "@tanstack/react-router"

export const Route = createFileRoute("/_layout/data-governance/ocr/tasks")({
  component: TasksLayout,
})

function TasksLayout() {
  return <Outlet />
}
