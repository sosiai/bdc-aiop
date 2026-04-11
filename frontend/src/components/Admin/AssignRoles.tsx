import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import axios from "axios"
import { ShieldCheck } from "lucide-react"
import { useState } from "react"

import { Rbac权限模块Service, type RoleResponse } from "@/client"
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
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

interface AssignRolesProps {
  userId: number
  userName: string
  onSuccess: () => void
}

interface UserRolesResponse {
  user_id: number
  roles: RoleResponse[]
}

const AssignRoles = ({ userId, userName, onSuccess }: AssignRolesProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set())
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const { data: allRoles, isLoading: loadingRoles } = useQuery({
    queryFn: () => Rbac权限模块Service.getRoles({ skip: 0, limit: 100 }),
    queryKey: ["roles"],
  })

  const { data: userRoles, isLoading: loadingUserRoles } = useQuery({
    queryFn: async () => {
      const response = await axios.get<UserRolesResponse>(
        `/api/v1/rbac/users/${userId}/roles`,
      )
      return response.data
    },
    queryKey: ["user-roles", userId],
    enabled: isOpen,
  })

  const isLoading = loadingRoles || loadingUserRoles

  const mutation = useMutation({
    mutationFn: async (roleIds: number[]) => {
      await axios.post(`/api/v1/rbac/users/${userId}/roles`, {
        role_ids: roleIds,
      })
    },
    onSuccess: () => {
      showSuccessToast("角色分配成功")
      setIsOpen(false)
      onSuccess()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] })
    },
  })

  const handleOpenChange = (open: boolean) => {
    setIsOpen(open)
    if (open && userRoles?.roles) {
      setSelectedIds(new Set(userRoles.roles.map((r: RoleResponse) => r.id!)))
    }
  }

  const toggleRole = (id: number) => {
    const newSet = new Set(selectedIds)
    if (newSet.has(id)) {
      newSet.delete(id)
    } else {
      newSet.add(id)
    }
    setSelectedIds(newSet)
  }

  const toggleAll = (selected: boolean) => {
    if (selected) {
      setSelectedIds(new Set(allRoles?.map((r: RoleResponse) => r.id!) || []))
    } else {
      setSelectedIds(new Set())
    }
  }

  const handleSubmit = () => {
    mutation.mutate(Array.from(selectedIds))
  }

  const selectedCount = selectedIds.size
  const totalCount = allRoles?.length || 0

  return (
    <Dialog open={isOpen} onOpenChange={handleOpenChange}>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => handleOpenChange(true)}
      >
        <ShieldCheck />
        分配角色
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>分配角色</DialogTitle>
          <DialogDescription>为用户「{userName}」分配角色</DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div className="flex items-center justify-center py-8">
            <span className="text-muted-foreground">加载中...</span>
          </div>
        ) : (
          <>
            <div className="flex items-center gap-2 py-2 border-b">
              <Checkbox
                id="select-all-roles"
                checked={selectedCount > 0 && selectedCount === totalCount}
                onCheckedChange={(checked) => toggleAll(!!checked)}
              />
              <label
                htmlFor="select-all-roles"
                className="text-sm font-medium cursor-pointer"
              >
                全选
              </label>
              <span className="text-sm text-muted-foreground">
                (已选 {selectedCount}/{totalCount})
              </span>
            </div>

            <div className="space-y-2 max-h-[400px] overflow-y-auto pr-4">
              {allRoles?.map((role: RoleResponse) => (
                <div
                  key={role.id}
                  className="flex items-center gap-3 p-2 rounded-lg hover:bg-muted/50"
                >
                  <Checkbox
                    id={`role-${role.id}`}
                    checked={selectedIds.has(role.id!)}
                    onCheckedChange={() => toggleRole(role.id!)}
                  />
                  <label
                    htmlFor={`role-${role.id}`}
                    className="flex-1 flex items-center gap-2 cursor-pointer"
                  >
                    <span className="font-medium">{role.role_name}</span>
                    <span className="text-xs text-muted-foreground font-mono">
                      {role.role_code}
                    </span>
                  </label>
                  {role.is_system && (
                    <span className="text-xs px-1.5 py-0.5 bg-muted rounded text-muted-foreground">
                      系统内置
                    </span>
                  )}
                </div>
              ))}
            </div>
          </>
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

export default AssignRoles
