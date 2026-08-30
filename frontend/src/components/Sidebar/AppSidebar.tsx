import { useSuspenseQuery } from "@tanstack/react-query"
import { Link as RouterLink, useRouterState } from "@tanstack/react-router"
// Lucide icon components
import {
  Activity,
  Archive,
  BarChart3,
  Bell,
  ChevronDown,
  ClipboardCheck,
  Database,
  FileSearch,
  FileText,
  FolderOpen,
  Home,
  Layers,
  type LucideIcon,
  Menu,
  ScanLine,
  Server,
  Settings,
  Settings2,
  Shield,
  Users,
  Users2,
} from "lucide-react"
import { Suspense, useState } from "react"
import { type MenuTreeResponse, 菜单管理模块Service } from "@/client"
import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar"
import { Skeleton } from "@/components/ui/skeleton"
import useAuth from "@/hooks/useAuth"
import { cn } from "@/lib/utils"
import { User } from "./User"

// Icon name to LucideIcon mapping (from API)
const iconMap: Record<string, LucideIcon> = {
  Home,
  Users,
  Users2,
  Shield,
  Menu,
  Layers,
  FileText,
  Settings,
  Settings2,
  Database,
  FolderOpen,
  Archive,
  BarChart3,
  Activity,
  Bell,
  ClipboardCheck,
  FileSearch,
  ScanLine,
  Server,
  // 数据库中使用 'Scanner'，lucide 对应 ScanLine
  Scanner: ScanLine,
}

const DefaultIcon: LucideIcon = Menu

function getIcon(iconName?: string | null): LucideIcon {
  if (!iconName) return DefaultIcon
  return iconMap[iconName] || DefaultIcon
}

function normalizeMenuTitle(title?: string | null): string {
  const value = (title || "").trim()
  if (
    value === "模板工作台" ||
    value === "模版工作台" ||
    value === "模板验证"
  ) {
    return "OCR工作台"
  }
  return value
}

function normalizeMenuPath(path: string): string {
  const normalized = path.replace(/\/+$/, "")
  if (
    normalized === "/data-governance/template/new" ||
    /^\/data-governance\/template\/[^/]+\/edit$/.test(normalized)
  ) {
    return "/data-governance/template-validation"
  }
  return normalized
}

// Query options for fetching menu tree
function getMenuTreeQueryOptions() {
  return {
    queryFn: () => 菜单管理模块Service.getMenuTree(),
    queryKey: ["menu-tree"],
  }
}

// Menu item type for sidebar
interface SidebarItem {
  id: number
  icon: LucideIcon
  title: string
  path: string
  children?: SidebarItem[]
}

// Convert API menu tree to sidebar items
// API already returns nested tree structure with children populated
// Recursively sort both top-level and children by order_num
function convertMenuToItems(menus: MenuTreeResponse[]): SidebarItem[] {
  return menus
    .filter((menu) => menu.is_visible && menu.menu_type !== "button")
    .sort((a, b) => a.order_num - b.order_num) // Sort by order_num ascending
    .map((menu) => ({
      id: menu.id,
      icon: getIcon(menu.icon),
      title: normalizeMenuTitle(menu.name),
      path: menu.path || "#",
      children:
        menu.children && menu.children.length > 0
          ? convertMenuToItems(menu.children) // Recursively sort children
          : undefined,
    }))
}

// Check if path matches current route - uses exact match for menu items
function isPathActive(currentPath: string, targetPath: string): boolean {
  if (!targetPath || targetPath === "#") return false
  return normalizeMenuPath(currentPath) === normalizeMenuPath(targetPath)
}

// Check if a group's child is active (for group highlighting)
function isGroupActive(currentPath: string, groupPath: string): boolean {
  if (!groupPath || groupPath === "#" || groupPath === "/") return false
  const normalizedCurrentPath = normalizeMenuPath(currentPath)
  const normalizedGroupPath = normalizeMenuPath(groupPath)
  return (
    normalizedCurrentPath === normalizedGroupPath ||
    normalizedCurrentPath.startsWith(`${normalizedGroupPath}/`)
  )
}

// Single menu item button
function MenuItemButton({
  item,
  isActive,
  onClick,
}: {
  item: SidebarItem
  isActive: boolean
  onClick?: () => void
}) {
  const { isMobile, setOpenMobile } = useSidebar()

  const handleClick = () => {
    if (isMobile) {
      setOpenMobile(false)
    }
    onClick?.()
  }

  return (
    <SidebarMenuItem>
      <SidebarMenuButton
        isActive={isActive}
        tooltip={item.title}
        onClick={handleClick}
        className={cn(
          isActive
            ? "!bg-primary !text-primary-foreground !font-semibold"
            : "hover:!bg-muted/50",
        )}
        asChild
      >
        <RouterLink to={item.path}>
          <item.icon />
          <span>{item.title}</span>
        </RouterLink>
      </SidebarMenuButton>
    </SidebarMenuItem>
  )
}

// Collapsible menu group
function MenuGroup({
  group,
  isOpen,
  onToggle,
  currentPath,
}: {
  group: SidebarItem
  isOpen: boolean
  onToggle: () => void
  currentPath: string
}) {
  const { isMobile, setOpenMobile } = useSidebar()

  // Check if any child is active - use exact match only for menu items
  const hasActiveChild =
    group.children?.some((child) => isPathActive(currentPath, child.path)) ??
    false

  // Group label highlights if any child is active (using group path for prefix match)
  const isGroupLabelActive =
    hasActiveChild || isGroupActive(currentPath, group.path)

  const GroupIcon = group.icon || group.children?.[0]?.icon || DefaultIcon

  const handleGroupClick = () => {
    onToggle()
    if (isMobile) {
      setOpenMobile(false)
    }
  }

  return (
    <SidebarGroup>
      {/* Group label - clickable to toggle */}
      <SidebarGroupLabel
        className={cn(
          "flex items-center gap-2 text-sm cursor-pointer rounded-md transition-colors",
          "hover:bg-muted/50",
          isGroupLabelActive && "bg-primary/20 text-primary font-semibold",
        )}
        onClick={handleGroupClick}
      >
        <GroupIcon className="h-4 w-4 shrink-0" />
        <span className="flex-1 truncate">{group.title}</span>
        <ChevronDown
          className={cn(
            "h-3 w-3 shrink-0 transition-transform duration-200",
            !isOpen && "rotate-[-90deg]",
          )}
        />
      </SidebarGroupLabel>

      {/* Group content - collapsible */}
      <SidebarGroupContent className={cn(!isOpen && "hidden")}>
        <SidebarMenu>
          {group.children?.map((child) => {
            const childActive = isPathActive(currentPath, child.path)

            if (child.children && child.children.length > 0) {
              // Nested group
              return (
                <MenuGroup
                  key={child.id}
                  group={child}
                  isOpen={isOpen}
                  onToggle={onToggle}
                  currentPath={currentPath}
                />
              )
            }

            return (
              <MenuItemButton
                key={child.id}
                item={child}
                isActive={childActive}
              />
            )
          })}
        </SidebarMenu>
      </SidebarGroupContent>
    </SidebarGroup>
  )
}

// Standalone menu item (no children)
function StandaloneMenuItem({
  item,
  currentPath,
}: {
  item: SidebarItem
  currentPath: string
}) {
  const isActive = isPathActive(currentPath, item.path)

  return (
    <SidebarGroup>
      <SidebarMenu>
        <MenuItemButton item={item} isActive={isActive} />
      </SidebarMenu>
    </SidebarGroup>
  )
}

// All menu groups and standalone items rendered in correct order
function MenuGroups({
  items,
  currentPath,
}: {
  items: SidebarItem[]
  currentPath: string
}) {
  // Track which groups are expanded
  const [openGroups, setOpenGroups] = useState<Set<number>>(() => {
    // Initially open groups that contain active items
    const initial = new Set<number>()
    items.forEach((item) => {
      if (
        item.children?.some((child) => isPathActive(currentPath, child.path))
      ) {
        initial.add(item.id)
      }
    })
    // If no active items, open first group
    if (initial.size === 0 && items.length > 0) {
      initial.add(items[0].id)
    }
    return initial
  })

  const toggleGroup = (groupId: number) => {
    setOpenGroups((prev) => {
      const next = new Set(prev)
      if (next.has(groupId)) {
        next.delete(groupId)
      } else {
        next.add(groupId)
      }
      return next
    })
  }

  // Render items in order (both groups with children and standalone items)
  return (
    <>
      {items.map((item) => {
        if (item.children && item.children.length > 0) {
          // Render as collapsible group
          return (
            <MenuGroup
              key={item.id}
              group={item}
              isOpen={openGroups.has(item.id)}
              onToggle={() => toggleGroup(item.id)}
              currentPath={currentPath}
            />
          )
        }
        // Render as standalone item
        return (
          <StandaloneMenuItem
            key={item.id}
            item={item}
            currentPath={currentPath}
          />
        )
      })}
    </>
  )
}

function AppSidebarContent() {
  const { data: menuTree } = useSuspenseQuery(getMenuTreeQueryOptions())
  const menus = menuTree || []
  const router = useRouterState()
  const currentPath = router.location.pathname

  // Convert API response to sidebar items (flatten the tree structure)
  const sidebarItems = convertMenuToItems(menus)

  return <MenuGroups items={sidebarItems} currentPath={currentPath} />
}

// Loading skeleton for menu items
function MenuSkeleton() {
  return (
    <SidebarGroup>
      <SidebarGroupContent>
        <SidebarMenu>
          {[1, 2, 3, 4, 5].map((i) => (
            <SidebarMenuItem key={i}>
              <SidebarMenuButton disabled>
                <Skeleton className="h-4 w-4 mr-2" />
                <Skeleton className="h-4 w-20" />
              </SidebarMenuButton>
            </SidebarMenuItem>
          ))}
        </SidebarMenu>
      </SidebarGroupContent>
    </SidebarGroup>
  )
}

export function AppSidebar() {
  const { user: currentUser } = useAuth()

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center group-data-[collapsible=icon]:justify-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Suspense fallback={<MenuSkeleton />}>
          <AppSidebarContent />
        </Suspense>
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
