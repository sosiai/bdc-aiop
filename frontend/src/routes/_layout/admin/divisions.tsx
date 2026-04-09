import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense, useEffect, useState } from "react"
import { Rbac权限模块Service, type DivisionResponse, UsersService } from "@/client"
import { usePageTitle } from "@/routes/_layout"
import { Badge } from "@/components/ui/badge"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import PendingUsers from "@/components/Pending/PendingUsers"
import { Input } from "@/components/ui/input"

function getDivisionsQueryOptions() {
  return {
    queryFn: () => Rbac权限模块Service.getDivisions({ skip: 0, limit: 100 }),
    queryKey: ["divisions"],
  }
}

export const Route = createFileRoute("/_layout/admin/divisions")({
  component: DivisionsPage,
  beforeLoad: async () => {
    const user = await UsersService.readUserMe()
    if (!user.is_superuser) {
      throw redirect({ to: "/" })
    }
  },
  head: () => ({
    meta: [{ title: "区县管理 - 不动产AIOP平台" }],
  }),
})

function DivisionsTableContent() {
  const [search, setSearch] = useState("")
  const { data: divisions } = useSuspenseQuery(getDivisionsQueryOptions())

  const filtered = (divisions ?? []).filter((d: DivisionResponse) => {
    if (!search) return true
    const q = search.toLowerCase()
    return (
      d.division_name?.toLowerCase().includes(q) ||
      d.division_code?.toLowerCase().includes(q)
    )
  })

  return (
    <div className="flex flex-col gap-4">
      <Input
        placeholder="搜索区县名称或编码..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="max-w-sm"
      />
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>ID</TableHead>
            <TableHead>区县编码</TableHead>
            <TableHead>区县名称</TableHead>
            <TableHead>层级</TableHead>
            <TableHead>状态</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {filtered.length === 0 ? (
            <TableRow>
              <TableCell colSpan={5} className="text-center p-8 text-muted-foreground">
                暂无区县数据
              </TableCell>
            </TableRow>
          ) : (
            filtered.map((d: DivisionResponse) => (
              <TableRow key={d.id}>
                <TableCell className="font-mono text-xs">{d.id}</TableCell>
                <TableCell>
                  <Badge variant="outline">{d.division_code}</Badge>
                </TableCell>
                <TableCell className="font-medium">{d.division_name}</TableCell>
                <TableCell>{d.level === 1 ? "市" : d.level === 2 ? "区" : "街道"}</TableCell>
                <TableCell>
                  <Badge variant={d.is_active ? "default" : "secondary"}>
                    {d.is_active ? "启用" : "禁用"}
                  </Badge>
                </TableCell>
              </TableRow>
            ))
          )}
        </TableBody>
      </Table>
    </div>
  )
}

function DivisionsTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <DivisionsTableContent />
    </Suspense>
  )
}

function DivisionsPage() {
  const { setTitle } = usePageTitle()

  useEffect(() => {
    setTitle("区县管理")
    return () => setTitle("")
  }, [setTitle])

  return (
    <div className="flex flex-col gap-6">
      <DivisionsTable />
    </div>
  )
}
