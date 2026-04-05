/**
 * 数据治理列表页面统一布局组件
 *
 * 提供统一的页面结构：
 * - 页面标题区（使用 PageTitleContext 传递到全局布局）
 * - 筛选区
 * - 内容区（可滚动）
 *
 * @module components/DataListPage
 */

import { useEffect } from "react"
import type { ReactNode } from "react"
import { usePageTitle } from "@/routes/_layout"

interface DataListPageProps {
  /** 页面标题（不含"业务治理"前缀） */
  title: string
  /** 面包屑路径（可选） */
  breadcrumb?: string
  /** 右侧操作按钮区 */
  actions?: ReactNode
  /** 筛选区域 */
  filters?: ReactNode
  /** 主内容区 */
  children: ReactNode
}

/**
 * 数据治理列表页面统一布局组件
 */
export function DataListPage({
  title,
  actions,
  filters,
  children,
}: DataListPageProps) {
  const { setTitle } = usePageTitle()

  // Set page title when component mounts
  useEffect(() => {
    setTitle(title)
    return () => setTitle("")
  }, [title, setTitle])

  return (
    <div className="flex flex-col flex-1 overflow-hidden">
      {/* 页面操作区 - 与筛选区在一起 */}
      {actions && (
        <div className="border-b bg-background px-4 py-2 shrink-0 flex items-center justify-end">
          {actions}
        </div>
      )}

      {/* 筛选区 */}
      {filters && (
        <div className="border-b bg-muted/30 px-4 py-3 shrink-0">
          {filters}
        </div>
      )}

      {/* 主内容区 */}
      <div className="flex-1 overflow-auto">{children}</div>
    </div>
  )
}
