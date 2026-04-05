import { createFileRoute, Outlet, redirect } from "@tanstack/react-router"
import { useEffect, useState } from "react"

import { ChevronRight } from "lucide-react"
import { Footer } from "@/components/Common/Footer"
import AppSidebar from "@/components/Sidebar/AppSidebar"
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

// Context to pass page title to layout
import { createContext, useContext } from "react"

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

  useEffect(() => {
    loadDivisions(user?.id)
  }, [loadDivisions, user?.id])

  return (
    <PageTitleContext.Provider value={{ title: pageTitle, setTitle: setPageTitle }}>
      <SidebarProvider>
        <AppSidebar />
        <SidebarInset>
          {/* 业务治理面包屑 - 固定在顶部 */}
          <div className="sticky top-0 z-20 flex h-10 items-center gap-2 border-b bg-background px-4">
            <span className="text-sm text-muted-foreground font-bold">业务治理</span>
            {pageTitle && (
              <>
                <ChevronRight className="h-3 w-3 text-muted-foreground/50" />
                <span className="text-sm text-foreground font-black">{pageTitle}</span>
              </>
            )}
          </div>

          {/* 全局头部 - 包含侧边栏触发器和区县选择 */}
          <header className="flex h-14 shrink-0 items-center gap-2 border-b bg-background px-4">
            <SidebarTrigger className="-ml-1 text-muted-foreground" />

            {/* 右侧区县下拉 */}
            <div className="ml-auto flex items-center gap-3">
              {loading ? (
                <span className="text-xs text-muted-foreground">加载区县...</span>
              ) : (
                <Select
                  value={
                    selectedDivisionId != null
                      ? String(selectedDivisionId)
                      : "all"
                  }
                  onValueChange={(v) =>
                    setSelectedDivisionId(v === "all" ? null : Number(v))
                  }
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
    </PageTitleContext.Provider>
  )
}

export default Layout
