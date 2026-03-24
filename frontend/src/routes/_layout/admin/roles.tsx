import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"
import { Rbac权限模块Service, type RoleResponse, UsersService } from "@/client"
import AddRole from "@/components/Admin/Roles/AddRole"
import { columns, type RoleTableData } from "@/components/Admin/Roles/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"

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
      throw redirect({
        to: "/",
      })
    }
  },
  head: () => ({
    meta: [
      {
        title: "角色管理 - 不动产AIOP平台",
      },
    ],
  }),
})

function RolesTableContent() {
  const { data: rolesResponse } = useSuspenseQuery(getRolesQueryOptions())

  const tableData: RoleTableData[] = (rolesResponse ?? []).map(
    (role: RoleResponse) => ({
      ...role,
      isSystemRole: role.is_system ?? false,
    }),
  )

  return <DataTable columns={columns} data={tableData} />
}

function RolesTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <RolesTableContent />
    </Suspense>
  )
}

function RolesPage() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">角色管理</h1>
          <p className="text-muted-foreground">管理系统角色和权限</p>
        </div>
        <AddRole />
      </div>
      <RolesTable />
    </div>
  )
}
