/**
 * 验证任务队列页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { VerificationQueuePage } from "@/systems/data_governance/verification"

export const Route = createFileRoute("/_layout/data-governance/verification")({
  component: VerificationQueuePage,
})
