import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Menu } from "lucide-react"
import { useState } from "react"

import {
  type MenuTreeResponse,
  type RoleResponse,
  菜单管理模块Service,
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

interface AssignMenusProps {
  role: RoleResponse
  onSuccess: () => void
}

interface MenuSelection {
  menu: MenuTreeResponse
  selected: boolean
}

const AssignMenus = ({ role, onSuccess }: AssignMenusProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [selections, setSelections] = useState<MenuSelection[]>([])
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const { data: menuTree, isLoading: loadingMenus } = useQuery({
    queryFn: () => 菜单管理模块Service.getMenuTree(),
    queryKey: ["menus-tree"],
  })

  const { data: roleMenus, isLoading: loadingRoleMenus } = useQuery({
    queryFn: () => 菜单管理模块Service.getRoleMenus({ roleId: role.id! }),
    queryKey: ["role-menus", role.id],
    enabled: isOpen,
  })

  const isLoading = loadingMenus || loadingRoleMenus

  const mutation = useMutation({
    mutationFn: (menuIds: number[]) =>
      菜单管理模块Service.assignMenus({
        roleId: role.id!,
        requestBody: { menu_ids: menuIds },
      }),
    onSuccess: () => {
      showSuccessToast("菜单分配成功")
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
    if (open && menuTree) {
      // Initialize selections with current role menus pre-selected
      const currentMenuIds = new Set(roleMenus?.menus?.map((m) => m.id) || [])
      const initialSelections = flattenMenus(menuTree).map((menu) => ({
        menu,
        selected: currentMenuIds.has(menu.id!),
      }))
      setSelections(initialSelections)
    }
  }

  const flattenMenus = (
    menus: MenuTreeResponse[],
    result: MenuTreeResponse[] = [],
  ): MenuTreeResponse[] => {
    for (const m of menus) {
      result.push(m)
      if (m.children && m.children.length > 0) {
        flattenMenus(m.children, result)
      }
    }
    return result
  }

  const toggleMenu = (menuId: number) => {
    setSelections((prev) =>
      prev.map((s) =>
        s.menu.id === menuId ? { ...s, selected: !s.selected } : s,
      ),
    )
  }

  const toggleAll = (selected: boolean) => {
    setSelections((prev) => prev.map((s) => ({ ...s, selected })))
  }

  const handleSubmit = () => {
    const selectedMenuIds = selections
      .filter((s) => s.selected)
      .map((s) => s.menu.id!)
    mutation.mutate(selectedMenuIds)
  }

  const selectedCount = selections.filter((s) => s.selected).length

  const menuTypeLabels: Record<string, string> = {
    directory: "目录",
    menu: "菜单",
    button: "按钮",
  }

  return (
    <Dialog open={isOpen} onOpenChange={handleOpenChange}>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => handleOpenChange(true)}
      >
        <Menu />
        分配菜单
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-lg max-h-[80vh] flex flex-col">
        <DialogHeader>
          <DialogTitle>分配菜单</DialogTitle>
          <DialogDescription>
            为角色「{role.role_name}」分配菜单权限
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
                id="select-all-menus"
                checked={
                  selections.length > 0 && selectedCount === selections.length
                }
                onCheckedChange={(checked) => toggleAll(!!checked)}
              />
              <label
                htmlFor="select-all-menus"
                className="text-sm font-medium cursor-pointer"
              >
                全选
              </label>
              <span className="text-sm text-muted-foreground">
                (已选 {selectedCount}/{selections.length})
              </span>
            </div>

            <ScrollArea className="flex-1 min-h-[300px] max-h-[400px] pr-4">
              <div className="space-y-1">
                {menuTree?.map((menu) => (
                  <MenuItem
                    key={menu.id}
                    menu={menu}
                    selections={selections}
                    onToggle={toggleMenu}
                    level={0}
                    typeLabels={menuTypeLabels}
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

interface MenuItemProps {
  menu: MenuTreeResponse
  selections: MenuSelection[]
  onToggle: (id: number) => void
  level: number
  typeLabels: Record<string, string>
}

const MenuItem = ({
  menu,
  selections,
  onToggle,
  level,
  typeLabels,
}: MenuItemProps) => {
  const selection = selections.find((s) => s.menu.id === menu.id)
  const hasChildren = menu.children && menu.children.length > 0

  return (
    <div className="space-y-1">
      <div
        className="flex items-center gap-2 py-2 px-2 rounded-lg hover:bg-muted/50"
        style={{ paddingLeft: `${level * 16 + 8}px` }}
      >
        <Checkbox
          id={`menu-${menu.id}`}
          checked={selection?.selected || false}
          onCheckedChange={() => onToggle(menu.id!)}
        />
        <label
          htmlFor={`menu-${menu.id}`}
          className="flex-1 flex items-center gap-2 cursor-pointer min-w-0"
        >
          <span className="font-medium truncate">{menu.name}</span>
          <span className="text-xs text-muted-foreground font-mono shrink-0">
            {menu.code}
          </span>
          {menu.menu_type && (
            <span className="text-xs px-1.5 py-0.5 bg-muted rounded shrink-0">
              {typeLabels[menu.menu_type] || menu.menu_type}
            </span>
          )}
        </label>
      </div>

      {hasChildren && (
        <div>
          {menu.children?.map((child) => (
            <MenuItem
              key={child.id}
              menu={child}
              selections={selections}
              onToggle={onToggle}
              level={level + 1}
              typeLabels={typeLabels}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default AssignMenus
