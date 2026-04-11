import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense, useEffect, useState } from "react"
import { Rbac权限模块Service, type RoleResponse, UsersService } from "@/client"
import { usePageTitle } from "@/routes/_layout"
import AddRole from "@/components/Admin/Roles/AddRole"
import { columns, type RoleTableData } from "@/components/Admin/Roles/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"
import { Input } from "@/components/ui/input"

function getRolesQueryOptions() {
  return {
    queryFn: () => Rbac权限模块Service.getRoles({ skip: 0, limit: 100 }),
    queryKey: ["roles"],
  }
}

export const Route = createFileRoute("/_layout/admin/roles")({
  component: RolesPage,
  beforeLoad: async () => {
    const user = await UsersService.readUserMe()
    if (!user.is_superuser) {
      throw redirect({ to: "/" })
    }
  },
  head: () => ({
    meta: [{ title: "角色管理 - 不动产AIOP平台" }],
  }),
})

function RolesTableContent() {
  const [search, setSearch] = useState("")
  const { data: rolesResponse } = useSuspenseQuery(getRolesQueryOptions())

  const tableData: RoleTableData[] = (rolesResponse ?? [])
    .map((role: RoleResponse) => ({
      ...role,
      isSystemRole: role.is_system ?? false,
    }))
    .filter((r) => {
      if (!search) return true
      const q = search.toLowerCase()
      return (
        r.role_name?.toLowerCase().includes(q) ||
        r.role_code?.toLowerCase().includes(q)
      )
    })

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-end gap-2">
        <Input
          placeholder="搜索角色名称或编码..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
        <AddRole />
      </div>
      <DataTable columns={columns} data={tableData} />
    </div>
  )
}

function RolesTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <RolesTableContent />
    </Suspense>
  )
}

function RolesPage() {
  const { setTitle } = usePageTitle()

  useEffect(() => {
    setTitle("角色管理")
    return () => setTitle("")
  }, [setTitle])

  return (
    <div className="flex flex-col gap-6">
      <RolesTable />
    </div>
  )
}
