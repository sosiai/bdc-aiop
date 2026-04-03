import type { ColumnDef } from "@tanstack/react-table"

import type { PermissionResponse } from "@/client"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { PermissionActionsMenu } from "./PermissionActionsMenu"

export type PermissionTableData = PermissionResponse

export const columns: ColumnDef<PermissionTableData>[] = [
  {
    accessorKey: "perm_code",
    header: "权限编码",
    cell: ({ row }) => (
      <span className="font-mono text-sm">{row.original.perm_code}</span>
    ),
  },
  {
    accessorKey: "perm_name",
    header: "权限名称",
    cell: ({ row }) => (
      <span className="font-medium">{row.original.perm_name}</span>
    ),
  },
  {
    accessorKey: "resource_type",
    header: "资源类型",
    cell: ({ row }) => (
      <Badge variant="secondary">{row.original.resource_type}</Badge>
    ),
  },
  {
    accessorKey: "action",
    header: "操作",
    cell: ({ row }) => (
      <Badge variant="outline">{row.original.action}</Badge>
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
    id: "actions",
    header: () => <span className="sr-only">操作</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <PermissionActionsMenu permission={row.original} />
      </div>
    ),
  },
]
