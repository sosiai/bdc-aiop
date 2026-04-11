import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { RoleResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import AssignMenus from "./AssignMenus"
import AssignPermissions from "./AssignPermissions"
import DeleteRole from "./DeleteRole"
import EditRole from "./EditRole"

interface RoleActionsMenuProps {
  role: RoleResponse
}

export const RoleActionsMenu = ({ role }: RoleActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  if (role.is_system) {
    return null
  }

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <EditRole role={role} onSuccess={() => setOpen(false)} />
        <AssignPermissions role={role} onSuccess={() => setOpen(false)} />
        <AssignMenus role={role} onSuccess={() => setOpen(false)} />
        <DeleteRole id={role.id!} onSuccess={() => setOpen(false)} />
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
