import { createFileRoute } from "@tanstack/react-router"

import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/")({
  component: Dashboard,
  head: () => ({
    meta: [
      {
        title: "首页 - 不动产AIOP平台",
      },
    ],
  }),
})

function Dashboard() {
  const { user: currentUser } = useAuth()

  return (
    <div>
      <div>
        <h1 className="text-2xl truncate max-w-sm">
          欢迎回来，{currentUser?.full_name || currentUser?.email}！
        </h1>
        <p className="text-muted-foreground">您好，欢迎使用不动产AIOP平台</p>
      </div>
    </div>
  )
}
