import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import {
  type PermissionResponse,
  Rbac权限模块Service,
  UsersService,
} from "@/client"
import AddPermission from "@/components/Admin/Permissions/AddPermission"
import {
  columns,
  type PermissionTableData,
} from "@/components/Admin/Permissions/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"

function getPermissionsQueryOptions() {
  return {
    queryFn: () => Rbac权限模块Service.getPermissions({ skip: 0, limit: 100 }),
    queryKey: ["permissions"],
  }
}

export const Route = createFileRoute("/_layout/admin/permissions")({
  component: PermissionsPage,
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
        title: "权限管理 - 不动产AIOP平台",
      },
    ],
  }),
})

function PermissionsTableContent() {
  const { data: permissions } = useSuspenseQuery(getPermissionsQueryOptions())

  const tableData: PermissionTableData[] = (permissions ?? []).map(
    (permission: PermissionResponse) => permission,
  )

  return <DataTable columns={columns} data={tableData} />
}

function PermissionsTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <PermissionsTableContent />
    </Suspense>
  )
}

function PermissionsPage() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">权限管理</h1>
          <p className="text-muted-foreground">管理系统权限</p>
        </div>
        <AddPermission />
      </div>
      <PermissionsTable />
    </div>
  )
}
