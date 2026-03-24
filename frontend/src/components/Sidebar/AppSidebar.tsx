import { Link as RouterLink, useRouterState } from "@tanstack/react-router"
import {
  Briefcase,
  ChevronDown,
  ChevronRight,
  FileText,
  Home,
  Layers,
  Users,
} from "lucide-react"
import { useState } from "react"

import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar"
import useAuth from "@/hooks/useAuth"
import { type Item, Main } from "./Main"
import { User } from "./User"

const baseItems: Item[] = [
  { icon: Home, title: "首页", path: "/" },
  { icon: Briefcase, title: "项目管理", path: "/items" },
]

const dataGovernanceItems: Item[] = [
  { icon: Layers, title: "OCR模板验证", path: "/data-governance/template-validation" },
  { icon: FileText, title: "档案管理", path: "/data-governance/archive" },
]

export function AppSidebar() {
  const { user: currentUser } = useAuth()
  const { isMobile, setOpenMobile } = useSidebar()
  const router = useRouterState()
  const currentPath = router.location.pathname
  const [isDataGovOpen, setIsDataGovOpen] = useState(true)

  const items = currentUser?.is_superuser
    ? [...baseItems, { icon: Users, title: "系统管理", path: "/admin" }]
    : baseItems

  const handleMenuClick = () => {
    if (isMobile) {
      setOpenMobile(false)
    }
  }

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center group-data-[collapsible=icon]:justify-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Main items={items} />

        {/* 业务治理菜单组 */}
        <SidebarGroup>
          <SidebarGroupLabel
            className="flex items-center gap-1 text-sm cursor-pointer"
            onClick={() => setIsDataGovOpen(!isDataGovOpen)}
          >
            <Layers className="h-4 w-4" />
            <span>业务治理</span>
            {isDataGovOpen ? (
              <ChevronDown className="h-3 w-3 ml-auto group-data-[collapsible=icon]:hidden" />
            ) : (
              <ChevronRight className="h-3 w-3 ml-auto group-data-[collapsible=icon]:hidden" />
            )}
          </SidebarGroupLabel>
          <SidebarGroupContent className={isDataGovOpen ? "" : "hidden"}>
            <SidebarMenu>
              {dataGovernanceItems.map((item) => {
                const isActive = currentPath === item.path
                return (
                  <SidebarMenuItem key={item.title}>
                    <SidebarMenuButton
                      tooltip={item.title}
                      isActive={isActive}
                      asChild
                    >
                      <RouterLink to={item.path} onClick={handleMenuClick}>
                        <item.icon />
                        <span>{item.title}</span>
                      </RouterLink>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                )
              })}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
