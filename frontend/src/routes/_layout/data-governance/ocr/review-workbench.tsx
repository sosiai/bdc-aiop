/**
 * OCR 审阅工作台页面路由
 */

import { createFileRoute } from "@tanstack/react-router"

import ReviewWorkbenchPage from "@/systems/data_governance/ocr/pages/ReviewWorkbenchPage"

export const Route = createFileRoute(
  "/_layout/data-governance/ocr/review-workbench",
)({
  component: ReviewWorkbenchPage,
})
