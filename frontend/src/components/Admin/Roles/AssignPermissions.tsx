import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Shield } from "lucide-react"
import { useState } from "react"

import {
  type PermissionGroupedResponse,
  Rbac权限模块Service,
  type RoleResponse,
} from "@/client"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"
import { LoadingButton } from "@/components/ui/loading-button"
import { ScrollArea } from "@/components/ui/scroll-area"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

interface AssignPermissionsProps {
  role: RoleResponse
  onSuccess: () => void
}

const AssignPermissions = ({ role, onSuccess }: AssignPermissionsProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set())
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const { data: groupedPermissions, isLoading: loadingGrouped } = useQuery({
    queryFn: () => Rbac权限模块Service.getPermissionsGrouped(),
    queryKey: ["permissions-grouped"],
  })

  const { data: rolePermissions, isLoading: loadingRolePerms } = useQuery({
    queryFn: () => Rbac权限模块Service.getRolePermissions({ roleId: role.id! }),
    queryKey: ["role-permissions", role.id],
  })

  const isLoading = loadingGrouped || loadingRolePerms

  const mutation = useMutation({
    mutationFn: (permissionIds: number[]) =>
      Rbac权限模块Service.assignPermissions({
        roleId: role.id!,
        requestBody: { permission_ids: permissionIds },
      }),
    onSuccess: () => {
      showSuccessToast("权限分配成功")
      setIsOpen(false)
      onSuccess()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["roles"] })
    },
  })

  const handleOpenChange = (open: boolean) => {
    setIsOpen(open)
    if (open && rolePermissions?.permissions) {
      setSelectedIds(new Set(rolePermissions.permissions.map((p) => p.id!)))
    }
  }

  const togglePermission = (id: number) => {
    const newSet = new Set(selectedIds)
    if (newSet.has(id)) {
      newSet.delete(id)
    } else {
      newSet.add(id)
    }
    setSelectedIds(newSet)
  }

  const toggleGroup = (group: PermissionGroupedResponse) => {
    const groupIds = group.permissions.map((p) => p.id!)
    const allSelected = groupIds.every((id) => selectedIds.has(id))
    const newSet = new Set(selectedIds)

    if (allSelected) {
      groupIds.forEach((id) => newSet.delete(id))
    } else {
      groupIds.forEach((id) => newSet.add(id))
    }
    setSelectedIds(newSet)
  }

  const handleSubmit = () => {
    mutation.mutate(Array.from(selectedIds))
  }

  return (
    <Dialog open={isOpen} onOpenChange={handleOpenChange}>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => handleOpenChange(true)}
      >
        <Shield />
        分配权限
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>分配权限</DialogTitle>
          <DialogDescription>
            为角色「{role.role_name}」分配权限
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div className="flex items-center justify-center py-8">
            <span className="text-muted-foreground">加载中...</span>
          </div>
        ) : (
          <ScrollArea className="h-[400px] pr-4">
            <div className="space-y-6">
              {groupedPermissions?.map((group) => {
                const groupIds = group.permissions.map((p) => p.id!)
                const allSelected = groupIds.every((id) => selectedIds.has(id))
                const _someSelected = groupIds.some((id) => selectedIds.has(id))

                return (
                  <div key={group.resource_type} className="space-y-3">
                    <div className="flex items-center gap-3">
                      <Checkbox
                        id={`group-${group.resource_type}`}
                        checked={allSelected}
                        onCheckedChange={() => toggleGroup(group)}
                      />
                      <label
                        htmlFor={`group-${group.resource_type}`}
                        className="text-sm font-medium cursor-pointer"
                      >
                        {group.resource_type}
                      </label>
                    </div>
                    <div className="ml-7 space-y-2">
                      {group.permissions.map((perm) => (
                        <div key={perm.id} className="flex items-center gap-3">
                          <Checkbox
                            id={`perm-${perm.id}`}
                            checked={selectedIds.has(perm.id!)}
                            onCheckedChange={() => togglePermission(perm.id!)}
                          />
                          <label
                            htmlFor={`perm-${perm.id}`}
                            className="text-sm cursor-pointer flex-1"
                          >
                            <span className="font-mono text-xs text-muted-foreground mr-2">
                              {perm.perm_code}
                            </span>
                            <span>{perm.perm_name}</span>
                          </label>
                        </div>
                      ))}
                    </div>
                  </div>
                )
              })}
            </div>
          </ScrollArea>
        )}

        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline" disabled={mutation.isPending}>
              取消
            </Button>
          </DialogClose>
          <LoadingButton
            type="submit"
            loading={mutation.isPending}
            onClick={handleSubmit}
          >
            保存
          </LoadingButton>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

export default AssignPermissions
