/**
 * 冲突解决页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { ConflictResolvePage } from "@/systems/data_governance/conflict/pages/ConflictResolvePage"

export const Route = createFileRoute(
  "/_layout/data-governance/conflict/$validationId",
)({
  component: ConflictResolvePageWrapper,
})

function ConflictResolvePageWrapper() {
  const { validationId } = Route.useParams()
  return <ConflictResolvePage validationId={validationId} />
}
