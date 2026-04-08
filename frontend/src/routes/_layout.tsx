import { createFileRoute, Outlet, redirect } from "@tanstack/react-router"
import { ChevronRight } from "lucide-react"
// Context to pass page title to layout
import { createContext, useContext, useEffect, useState } from "react"
import { useRouterState } from "@tanstack/react-router"
import { Footer } from "@/components/Common/Footer"
import AppSidebar from "@/components/Sidebar/AppSidebar"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  SidebarInset,
  SidebarProvider,
  SidebarTrigger,
} from "@/components/ui/sidebar"
import useAuth, { isLoggedIn } from "@/hooks/useAuth"
import { useDistrictStore } from "@/hooks/useDistrictStore"

interface PageTitleContextType {
  title: string
  setTitle: (title: string) => void
}

export const PageTitleContext = createContext<PageTitleContextType>({
  title: "",
  setTitle: () => {},
})

export const usePageTitle = () => useContext(PageTitleContext)

export const Route = createFileRoute("/_layout")({
  component: Layout,
  beforeLoad: async () => {
    if (!isLoggedIn()) {
      throw redirect({
        to: "/login",
      })
    }
  },
})

function Layout() {
  const { user } = useAuth()
  const divisions = useDistrictStore((s) => s.divisions)
  const selectedDivisionId = useDistrictStore((s) => s.selectedDivisionId)
  const loading = useDistrictStore((s) => s.loading)
  const loadDivisions = useDistrictStore((s) => s.loadDivisions)
  const setSelectedDivisionId = useDistrictStore((s) => s.setSelectedDivisionId)

  // Page title from child pages
  const [pageTitle, setPageTitle] = useState("")

  // Get current route to determine section
  const routerState = useRouterState()
  const currentPath = routerState.location.pathname

  // Determine section based on current path
  const sectionName = currentPath.startsWith("/data-governance")
    ? "业务治理"
    : currentPath.startsWith("/admin")
      ? "系统管理"
      : "业务治理"

  // 区县切换确认对话框状态
  const [pendingDivision, setPendingDivision] = useState<{
    id: number | null
    name: string
  } | null>(null)

  useEffect(() => {
    loadDivisions(user?.id)
  }, [loadDivisions, user?.id])

  // 处理区县切换
  const handleDivisionChange = (value: string) => {
    const newDivisionId = value === "all" ? null : Number(value)
    const divisionName =
      value === "all"
        ? "全部区县"
        : divisions.find((d) => d.id === newDivisionId)?.name || "未知区县"

    // 如果切换到当前选中的区县，不需要确认
    if (newDivisionId === selectedDivisionId) {
      return
    }

    // 显示确认对话框
    setPendingDivision({ id: newDivisionId, name: divisionName })
  }

  // 确认切换区县
  const confirmDivisionChange = () => {
    if (pendingDivision) {
      setSelectedDivisionId(pendingDivision.id)
      // 清除可能存在的缓存
      localStorage.removeItem("template_cache")
      localStorage.removeItem("task_cache")
      // 刷新页面
      window.location.reload()
    }
  }

  return (
    <PageTitleContext.Provider
      value={{ title: pageTitle, setTitle: setPageTitle }}
    >
      <SidebarProvider>
        <AppSidebar />
        <SidebarInset>
          {/* 合并的头部 - 菜单折叠 + 面包屑 + 区县选择 */}
          <header className="flex h-10 shrink-0 items-center gap-3 border-b bg-background px-4">
            <SidebarTrigger className="text-muted-foreground" />

            <span className="text-sm text-muted-foreground font-bold">
              {sectionName}
            </span>
            {pageTitle && (
              <>
                <ChevronRight className="h-3 w-3 text-muted-foreground/50" />
                <span className="text-sm text-foreground font-black">
                  {pageTitle}
                </span>
              </>
            )}

            {/* 右侧区县下拉 */}
            <div className="ml-auto flex items-center gap-3">
              {loading ? (
                <span className="text-xs text-muted-foreground">
                  加载区县...
                </span>
              ) : (
                <Select
                  value={
                    selectedDivisionId != null
                      ? String(selectedDivisionId)
                      : "all"
                  }
                  onValueChange={handleDivisionChange}
                >
                  <SelectTrigger className="w-40 text-xs h-8">
                    <SelectValue placeholder="选择区县" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">全部区县</SelectItem>
                    {divisions.map((d) => (
                      <SelectItem key={d.id} value={String(d.id)}>
                        {d.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </div>
          </header>

          {/* 主内容区 */}
          <main className="flex flex-col flex-1 overflow-hidden">
            <Outlet />
          </main>
          <Footer />
        </SidebarInset>
      </SidebarProvider>

      {/* 区县切换确认对话框 */}
      <AlertDialog
        open={pendingDivision !== null}
        onOpenChange={() => setPendingDivision(null)}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>确认切换区县</AlertDialogTitle>
            <AlertDialogDescription>
              确定要切换到「{pendingDivision?.name}
              」吗？切换后页面将刷新，数据将按新区县过滤。
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setPendingDivision(null)}>
              取消
            </AlertDialogCancel>
            <AlertDialogAction onClick={confirmDivisionChange}>
              确认切换
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </PageTitleContext.Provider>
  )
}

export default Layout
