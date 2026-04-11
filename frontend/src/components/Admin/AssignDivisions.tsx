import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { MapPin } from "lucide-react"
import { useState } from "react"

import {
  type DivisionAssignItem,
  type DivisionTreeResponse,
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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

interface AssignDivisionsProps {
  userId: number
  userName: string
  onSuccess: () => void
}

interface DivisionSelection {
  division: DivisionTreeResponse
  selected: boolean
  roleId?: number
}

const AssignDivisions = ({
  userId,
  userName,
  onSuccess,
}: AssignDivisionsProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [selections, setSelections] = useState<DivisionSelection[]>([])
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const { data: divisionTree, isLoading: loadingDivisions } = useQuery({
    queryFn: () => Rbac权限模块Service.getDivisionTree(),
    queryKey: ["divisions-tree"],
  })

  const { data: roles, isLoading: loadingRoles } = useQuery({
    queryFn: () => Rbac权限模块Service.getRoles({ skip: 0, limit: 100 }),
    queryKey: ["roles"],
  })

  const { data: userDivisions, isLoading: loadingUserDivisions } = useQuery({
    queryFn: () => Rbac权限模块Service.getUserDivisions({ userId }),
    queryKey: ["user-divisions", userId],
    enabled: isOpen,
  })

  const isLoading = loadingDivisions || loadingRoles || loadingUserDivisions

  const mutation = useMutation({
    mutationFn: (divisions: DivisionAssignItem[]) =>
      Rbac权限模块Service.assignUserDivisions({
        userId,
        requestBody: divisions,
      }),
    onSuccess: () => {
      showSuccessToast("区县分配成功")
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
    if (open && divisionTree) {
      // Initialize selections from division tree with current user divisions pre-selected
      const currentDivisions = userDivisions || []
      const initialSelections = flattenDivisions(divisionTree).map(
        (division) => {
          const existing = currentDivisions.find(
            (ud) => ud.division_id === division.id,
          )
          return {
            division,
            selected: !!existing,
            roleId: existing?.role_id ?? undefined,
          }
        },
      )
      setSelections(initialSelections)
    }
  }

  const flattenDivisions = (
    divisions: DivisionTreeResponse[],
    result: DivisionTreeResponse[] = [],
  ): DivisionTreeResponse[] => {
    for (const div of divisions) {
      result.push(div)
      if (div.children && div.children.length > 0) {
        flattenDivisions(div.children, result)
      }
    }
    return result
  }

  const toggleDivision = (divisionId: number) => {
    setSelections((prev) =>
      prev.map((s) =>
        s.division.id === divisionId ? { ...s, selected: !s.selected } : s,
      ),
    )
  }

  const setDivisionRole = (divisionId: number, roleId: number | undefined) => {
    setSelections((prev) =>
      prev.map((s) => (s.division.id === divisionId ? { ...s, roleId } : s)),
    )
  }

  const toggleAll = (selected: boolean) => {
    setSelections((prev) => prev.map((s) => ({ ...s, selected })))
  }

  const handleSubmit = () => {
    const selectedDivisions = selections
      .filter((s) => s.selected)
      .map((s) => ({
        division_id: s.division.id,
        role_id: s.roleId,
        is_primary: s.division.level === 2, // 区的level为2，默认为主区县
      }))
    mutation.mutate(selectedDivisions)
  }

  const selectedCount = selections.filter((s) => s.selected).length

  return (
    <Dialog open={isOpen} onOpenChange={handleOpenChange}>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => handleOpenChange(true)}
      >
        <MapPin />
        分配区县
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-2xl max-h-[80vh] flex flex-col">
        <DialogHeader>
          <DialogTitle>分配区县</DialogTitle>
          <DialogDescription>
            为用户「{userName}」分配区县和角色
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div className="flex items-center justify-center py-8">
            <span className="text-muted-foreground">加载中...</span>
          </div>
        ) : (
          <>
            <div className="flex items-center gap-2 py-2 border-b">
              <Checkbox
                id="select-all"
                checked={
                  selections.length > 0 && selectedCount === selections.length
                }
                onCheckedChange={(checked) => toggleAll(!!checked)}
              />
              <label
                htmlFor="select-all"
                className="text-sm font-medium cursor-pointer"
              >
                全选
              </label>
              <span className="text-sm text-muted-foreground">
                (已选 {selectedCount}/{selections.length})
              </span>
            </div>

            <ScrollArea className="flex-1 min-h-[300px] max-h-[400px] pr-4">
              <div className="space-y-4">
                {divisionTree?.map((division) => (
                  <DivisionItem
                    key={division.id}
                    division={division}
                    selections={selections}
                    roles={roles || []}
                    onToggle={toggleDivision}
                    onRoleChange={setDivisionRole}
                    level={0}
                  />
                ))}
              </div>
            </ScrollArea>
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

interface DivisionItemProps {
  division: DivisionTreeResponse
  selections: DivisionSelection[]
  roles: RoleResponse[]
  onToggle: (id: number) => void
  onRoleChange: (id: number, roleId: number | undefined) => void
  level: number
}

const DivisionItem = ({
  division,
  selections,
  roles,
  onToggle,
  onRoleChange,
  level,
}: DivisionItemProps) => {
  const selection = selections.find((s) => s.division.id === division.id)
  const hasChildren = division.children && division.children.length > 0

  const levelLabels: Record<number, string> = {
    1: "市",
    2: "区",
    3: "街道",
  }

  return (
    <div className="space-y-2">
      <div
        className="flex items-center gap-3 p-2 rounded-lg hover:bg-muted/50"
        style={{ paddingLeft: `${level * 16 + 8}px` }}
      >
        <Checkbox
          id={`division-${division.id}`}
          checked={selection?.selected || false}
          onCheckedChange={() => onToggle(division.id)}
        />
        <label
          htmlFor={`division-${division.id}`}
          className="flex-1 flex items-center gap-2 cursor-pointer"
        >
          <span className="font-medium">{division.division_name}</span>
          <span className="text-xs text-muted-foreground font-mono">
            {division.division_code}
          </span>
          <span className="text-xs px-1.5 py-0.5 bg-muted rounded">
            {levelLabels[division.level] || `level${division.level}`}
          </span>
        </label>

        {selection?.selected && (
          <Select
            value={selection.roleId?.toString() || ""}
            onValueChange={(val) =>
              onRoleChange(division.id, val ? parseInt(val, 10) : undefined)
            }
          >
            <SelectTrigger className="w-32">
              <SelectValue placeholder="选择角色" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">无角色</SelectItem>
              {roles.map((role) => (
                <SelectItem key={role.id} value={role.id!.toString()}>
                  {role.role_name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}
      </div>

      {hasChildren && (
        <div>
          {division.children?.map((child) => (
            <DivisionItem
              key={child.id}
              division={child}
              selections={selections}
              roles={roles}
              onToggle={onToggle}
              onRoleChange={onRoleChange}
              level={level + 1}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default AssignDivisions
