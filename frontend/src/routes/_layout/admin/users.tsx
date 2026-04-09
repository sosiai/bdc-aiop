import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Suspense, useEffect, useState } from "react"
import { 用户管理模块Service } from "@/client"
import AddUser from "@/components/Admin/AddUser"
import { columns, type UserTableData } from "@/components/Admin/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"
import { Input } from "@/components/ui/input"
import { usePageTitle } from "@/routes/_layout"
import useAuth from "@/hooks/useAuth"

function getUsersQueryOptions() {
  return {
    queryFn: () => 用户管理模块Service.getUsers({ page: 1, pageSize: 100 }),
    queryKey: ["users"],
  }
}

export const Route = createFileRoute("/_layout/admin/users")({
  component: UsersPage,
  head: () => ({
    meta: [{ title: "用户管理 - 不动产AIOP平台" }],
  }),
})

function UsersTableContent() {
  const [search, setSearch] = useState("")
  const { user: currentUser } = useAuth()
  const { data: users } = useSuspenseQuery(getUsersQueryOptions())

  const tableData: UserTableData[] = users.items
    .map((user) => ({
      id: String(user.id),
      full_name: user.real_name,
      email: user.email ?? "",
      is_active: user.is_active,
      is_superuser: false,
      created_at: user.created_at,
      isCurrentUser: currentUser?.id === String(user.id),
    }))
    .filter((u) => {
      if (!search) return true
      const q = search.toLowerCase()
      return (
        u.full_name?.toLowerCase().includes(q) ||
        u.email?.toLowerCase().includes(q)
      )
    })

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-end gap-2">
        <Input
          placeholder="搜索用户名或邮箱..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
        <AddUser />
      </div>
      <DataTable columns={columns} data={tableData} />
    </div>
  )
}

function UsersTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <UsersTableContent />
    </Suspense>
  )
}

function UsersPage() {
  const { setTitle } = usePageTitle()

  useEffect(() => {
    setTitle("用户管理")
    return () => setTitle("")
  }, [setTitle])

  return (
    <div className="flex flex-col gap-6">
      <UsersTable />
    </div>
  )
}
