import type { ColumnDef } from "@tanstack/react-table"

import type { RoleResponse } from "@/client"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { RoleActionsMenu } from "./RoleActionsMenu"

export type RoleTableData = RoleResponse & {
  isSystemRole: boolean
}

export const columns: ColumnDef<RoleTableData>[] = [
  {
    accessorKey: "role_name",
    header: "角色名称",
    cell: ({ row }) => {
      const roleName = row.original.role_name
      return (
        <div className="flex items-center gap-2">
          <span className="font-medium">{roleName}</span>
          {row.original.is_system && (
            <Badge variant="outline" className="text-xs">
              系统内置
            </Badge>
          )}
        </div>
      )
    },
  },
  {
    accessorKey: "role_code",
    header: "角色代码",
    cell: ({ row }) => (
      <span className="text-muted-foreground font-mono text-sm">
        {row.original.role_code}
      </span>
    ),
  },
  {
    accessorKey: "description",
    header: "描述",
    cell: ({ row }) => (
      <span
        className={cn(!row.original.description && "text-muted-foreground")}
      >
        {row.original.description || "暂无描述"}
      </span>
    ),
  },
  {
    accessorKey: "created_at",
    header: "创建时间",
    cell: ({ row }) => {
      const date = row.original.created_at
      if (!date) return <span className="text-muted-foreground">-</span>
      return (
        <span className="text-muted-foreground">
          {new Date(date).toLocaleString("zh-CN")}
        </span>
      )
    },
  },
  {
    id: "actions",
    header: () => <span className="sr-only">操作</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <RoleActionsMenu role={row.original} />
      </div>
    ),
  },
]
