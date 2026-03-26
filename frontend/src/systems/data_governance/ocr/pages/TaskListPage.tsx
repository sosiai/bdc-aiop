/**
 * OCR 任务列表页面
 */
import { Link } from "@tanstack/react-router"
import { useSuspenseQuery } from "@tanstack/react-query"
import { useState } from "react"

import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { ocrApi } from "@/systems/data_governance/template/api"
import type { OcrTaskResponse } from "@/systems/data_governance/template/api/ocr-types"

const statusMap: Record<string, { label: string; variant: "default" | "secondary" | "outline" | "destructive" }> = {
  PENDING: { label: "待处理", variant: "secondary" },
  PROCESSING: { label: "处理中", variant: "default" },
  COMPLETED: { label: "已完成", variant: "default" },
  FAILED: { label: "失败", variant: "destructive" },
  PAUSED: { label: "已暂停", variant: "secondary" },
  CANCELLED: { label: "已取消", variant: "destructive" },
}

const priorityMap: Record<string, { label: string; color: string }> = {
  HIGH: { label: "高", color: "text-red-500" },
  NORMAL: { label: "普通", color: "text-yellow-500" },
  LOW: { label: "低", color: "text-green-500" },
}

function TaskList({ tasks }: { tasks: OcrTaskResponse[] }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>任务ID</TableHead>
          <TableHead>任务类型</TableHead>
          <TableHead>优先级</TableHead>
          <TableHead>状态</TableHead>
          <TableHead>进度</TableHead>
          <TableHead>总数</TableHead>
          <TableHead>已完成</TableHead>
          <TableHead>失败</TableHead>
          <TableHead>创建时间</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {tasks.map((task) => {
          const status = statusMap[task.status] || { label: task.status, variant: "secondary" as const }
          const priority = priorityMap[task.priority] || { label: task.priority, color: "text-gray-500" }
          return (
            <TableRow key={task.id}>
              <TableCell className="font-mono text-sm">{task.id}</TableCell>
              <TableCell>{task.task_type === "BATCH" ? "批量任务" : "单档案任务"}</TableCell>
              <TableCell className={priority.color}>{priority.label}</TableCell>
              <TableCell>
                <Badge variant={status.variant}>{status.label}</Badge>
              </TableCell>
              <TableCell className="w-[120px]">
                <div className="flex items-center gap-2">
                  <Progress value={task.progress} className="h-2" />
                  <span className="text-xs text-muted-foreground">{Math.round(task.progress)}%</span>
                </div>
              </TableCell>
              <TableCell>{task.total_count}</TableCell>
              <TableCell>{task.completed_count}</TableCell>
              <TableCell>{task.failed_count}</TableCell>
              <TableCell className="text-muted-foreground text-sm">
                {task.created_at ? new Date(task.created_at).toLocaleString("zh-CN") : "-"}
              </TableCell>
            </TableRow>
          )
        })}
        {tasks.length === 0 && (
          <TableRow>
            <TableCell colSpan={9} className="text-center text-muted-foreground py-8">
              暂无任务数据
            </TableCell>
          </TableRow>
        )}
      </TableBody>
    </Table>
  )
}

export function TaskListPage() {
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState<string | undefined>(undefined)

  const { data, isLoading } = useSuspenseQuery({
    queryKey: ["ocr-tasks", page, statusFilter],
    queryFn: () => ocrApi.listTasks({ page, page_size: 20, status: statusFilter }),
  })

  return (
    <div className="container mx-auto py-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">OCR 任务列表</h1>
          <p className="text-muted-foreground">管理 OCR 识别任务</p>
        </div>
        <Button asChild>
          <Link to="/data-governance/ocr/tasks/new">新建任务</Link>
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>任务管理</CardTitle>
          <CardDescription>查看和管理所有 OCR 识别任务</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="all" onValueChange={(v) => setStatusFilter(v === "all" ? undefined : v)}>
            <TabsList>
              <TabsTrigger value="all">全部</TabsTrigger>
              <TabsTrigger value="pending">待处理</TabsTrigger>
              <TabsTrigger value="processing">处理中</TabsTrigger>
              <TabsTrigger value="completed">已完成</TabsTrigger>
              <TabsTrigger value="failed">失败</TabsTrigger>
            </TabsList>
            <TabsContent value="all" className="mt-4">
              {isLoading ? (
                <div className="text-center py-8 text-muted-foreground">加载中...</div>
              ) : (
                <>
                  <TaskList tasks={data.data} />
                  {/* TODO: 分页 */}
                </>
              )}
            </TabsContent>
            <TabsContent value="pending" className="mt-4">
              <TaskList tasks={data.data.filter((t) => t.status === "PENDING")} />
            </TabsContent>
            <TabsContent value="processing" className="mt-4">
              <TaskList tasks={data.data.filter((t) => t.status === "PROCESSING")} />
            </TabsContent>
            <TabsContent value="completed" className="mt-4">
              <TaskList tasks={data.data.filter((t) => t.status === "COMPLETED")} />
            </TabsContent>
            <TabsContent value="failed" className="mt-4">
              <TaskList tasks={data.data.filter((t) => t.status === "FAILED")} />
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  )
}
