import { ChevronRight, FileCode, Folder, MousePointerClick } from "lucide-react"
import { useState } from "react"

import type { MenuTreeResponse } from "@/client"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import AddMenu from "./AddMenu"
import DeleteMenu from "./DeleteMenu"
import EditMenu from "./EditMenu"

interface MenuTreeProps {
  menus: MenuTreeResponse[]
  onRefresh: () => void
}

const menuTypeIcons: Record<string, React.ElementType> = {
  directory: Folder,
  menu: FileCode,
  button: MousePointerClick,
}

const menuTypeLabels: Record<string, string> = {
  directory: "目录",
  menu: "菜单",
  button: "按钮",
}

export function MenuTree({ menus, onRefresh }: MenuTreeProps) {
  if (!menus || menus.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground">暂无菜单数据</div>
    )
  }

  return (
    <div className="space-y-1">
      {menus.map((menu) => (
        <MenuTreeItem key={menu.id} menu={menu} onRefresh={onRefresh} />
      ))}
    </div>
  )
}

interface MenuTreeItemProps {
  menu: MenuTreeResponse
  onRefresh: () => void
  level?: number
}

function MenuTreeItem({ menu, onRefresh, level = 0 }: MenuTreeItemProps) {
  const [isOpen, setIsOpen] = useState(false)
  const hasChildren = menu.children && menu.children.length > 0
  const Icon = menuTypeIcons[menu.menu_type ?? "menu"] || FileCode

  return (
    <div>
      <div
        className={cn(
          "flex items-center gap-2 py-2 px-3 rounded-lg hover:bg-muted/50 transition-colors group",
          level > 0 && "ml-6",
        )}
        style={{ paddingLeft: `${level * 24 + 12}px` }}
      >
        {hasChildren ? (
          <Button
            variant="ghost"
            size="icon"
            className="h-5 w-5 p-0"
            onClick={() => setIsOpen(!isOpen)}
          >
            <ChevronRight
              className={cn(
                "h-4 w-4 transition-transform",
                isOpen && "rotate-90",
              )}
            />
          </Button>
        ) : (
          <span className="w-5" />
        )}

        <Icon className="h-4 w-4 text-muted-foreground" />

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="font-medium truncate">{menu.name}</span>
            <span className="text-xs text-muted-foreground font-mono">
              {menu.code}
            </span>
            {menu.menu_type && (
              <span className="text-xs px-1.5 py-0.5 bg-muted rounded">
                {menuTypeLabels[menu.menu_type] || menu.menu_type}
              </span>
            )}
            {!menu.is_visible && (
              <span className="text-xs px-1.5 py-0.5 bg-muted rounded text-muted-foreground">
                隐藏
              </span>
            )}
          </div>
          {menu.path && (
            <div className="text-xs text-muted-foreground truncate mt-0.5">
              {menu.path}
            </div>
          )}
        </div>

        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
          <AddMenu
            parentId={menu.id}
            parentName={menu.name}
            onSuccess={onRefresh}
          />
          <EditMenu menu={menu} onSuccess={onRefresh} />
          <DeleteMenu id={menu.id!} onSuccess={onRefresh} />
        </div>
      </div>

      {hasChildren && isOpen && (
        <div>
          {menu.children?.map((child) => (
            <MenuTreeItem
              key={child.id}
              menu={child}
              onRefresh={onRefresh}
              level={level + 1}
            />
          ))}
        </div>
      )}
    </div>
  )
}
