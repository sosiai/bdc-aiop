import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { UsersService, 菜单管理模块Service } from "@/client"
import AddMenu from "@/components/Admin/Menus/AddMenu"
import { MenuTree } from "@/components/Admin/Menus/MenuTree"
import PendingUsers from "@/components/Pending/PendingUsers"

function getMenuTreeQueryOptions() {
  return {
    queryFn: () => 菜单管理模块Service.getMenuTree(),
    queryKey: ["menus-tree"],
  }
}

export const Route = createFileRoute("/_layout/admin/menus")({
  component: MenusPage,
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
        title: "菜单管理 - 不动产AIOP平台",
      },
    ],
  }),
})

function MenuTreeContent() {
  const { data: menuTree, refetch } = useSuspenseQuery(
    getMenuTreeQueryOptions(),
  )

  return <MenuTree menus={menuTree ?? []} onRefresh={() => refetch()} />
}

function MenuTreeWrapper() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <MenuTreeContent />
    </Suspense>
  )
}

function MenusPage() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">菜单管理</h1>
          <p className="text-muted-foreground">管理系统菜单和权限</p>
        </div>
        <AddMenu onSuccess={() => {}} />
      </div>
      <div className="rounded-lg border bg-card">
        <MenuTreeWrapper />
      </div>
    </div>
  )
}
