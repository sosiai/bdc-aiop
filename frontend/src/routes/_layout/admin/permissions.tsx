import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense, useEffect, useState } from "react"
import { type PermissionResponse, Rbac权限模块Service, UsersService } from "@/client"
import AddPermission from "@/components/Admin/Permissions/AddPermission"
import { columns, type PermissionTableData } from "@/components/Admin/Permissions/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"
import { Input } from "@/components/ui/input"
import { usePageTitle } from "@/routes/_layout"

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
      throw redirect({ to: "/" })
    }
  },
  head: () => ({
    meta: [{ title: "权限管理 - 不动产AIOP平台" }],
  }),
})

function PermissionsTableContent() {
  const [search, setSearch] = useState("")
  const { data: permissions } = useSuspenseQuery(getPermissionsQueryOptions())

  const tableData: PermissionTableData[] = (permissions ?? [])
    .map((permission: PermissionResponse) => permission)
    .filter((p) => {
      if (!search) return true
      const q = search.toLowerCase()
      return (
        p.perm_name?.toLowerCase().includes(q) ||
        p.perm_code?.toLowerCase().includes(q)
      )
    })

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-end gap-2">
        <Input
          placeholder="搜索权限名称或编码..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
        <AddPermission />
      </div>
      <DataTable columns={columns} data={tableData} />
    </div>
  )
}

function PermissionsTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <PermissionsTableContent />
    </Suspense>
  )
}

function PermissionsPage() {
  const { setTitle } = usePageTitle()

  useEffect(() => {
    setTitle("权限管理")
    return () => setTitle("")
  }, [setTitle])

  return (
    <div className="flex flex-col gap-6">
      <PermissionsTable />
    </div>
  )
}
