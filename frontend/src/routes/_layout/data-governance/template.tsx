/**
 * OCR 模板路由布局
 * 提供 /data-governance/template 下的子路由布局
 */
import { createFileRoute, Outlet } from "@tanstack/react-router"

export const Route = createFileRoute("/_layout/data-governance/template")({
  component: TemplateLayout,
})

function TemplateLayout() {
  return <Outlet />
}
