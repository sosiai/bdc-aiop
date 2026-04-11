import { createFileRoute } from "@tanstack/react-router"
import { useEffect } from "react"

import { UserGroupListPage } from "@/systems/data_governance/user/pages/UserGroupListPage"
import { usePageTitle } from "@/routes/_layout"

export const Route = createFileRoute("/_layout/admin/user-group")({
  component: UserGroupPage,
  head: () => ({
    meta: [{ title: "用户组管理 - 不动产AIOP平台" }],
  }),
})

function UserGroupPage() {
  const { setTitle } = usePageTitle()

  useEffect(() => {
    setTitle("用户组管理")
    return () => setTitle("")
  }, [setTitle])

  return <UserGroupListPage />
}
