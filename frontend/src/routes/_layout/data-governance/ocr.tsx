/**
 * OCR 路由布局
 * 提供 /data-governance/ocr 下的子路由布局
 */
import { createFileRoute, Outlet } from "@tanstack/react-router"

export const Route = createFileRoute("/_layout/data-governance/ocr")({
  component: OCRLayout,
})

function OCRLayout() {
  return <Outlet />
}
