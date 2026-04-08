/**
 * 用户组管理页面路由
 */
import { createFileRoute } from "@tanstack/react-router"

import { UserGroupListPage } from "@/systems/data_governance/user/pages/UserGroupListPage"

export const Route = createFileRoute("/_layout/data-governance/user/group")({
  component: UserGroupListPage,
})
