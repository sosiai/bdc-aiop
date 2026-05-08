/**
 * 实时监控页面
 *
 * 展示队列积压、活跃任务、任务状态分布、最近告警记录，每 10 秒自动轮询
 */
import { AlertTriangle, Clock, Layers, RefreshCw, Server } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts"

import { Badge } from "@/components/ui/badge"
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
import { usePageTitle } from "@/routes/_layout"
import type { AlertRecord } from "@/systems/data_governance/alert/api/client"
import { alertApi } from "@/systems/data_governance/alert/api/client"
import type { StatisticsOverviewResponse } from "@/systems/data_governance/statistics/api/client"
import { statisticsApi } from "@/systems/data_governance/statistics/api/client"
import { ocrApi } from "@/systems/data_governance/template/api"
import type { OcrTaskResponse } from "@/systems/data_governance/template/api/ocr-types"

const POLL_INTERVAL = 10_000 // 10 秒

const STATUS_COLORS: Record<string, string> = {
  pending: "#94a3b8",
  processing: "#3b82f6",
  completed: "#22c55e",
  failed: "#ef4444",
  paused: "#eab308",
  cancelled: "#6b7280",
}

const ALERT_TYPE_LABELS: Record<string, string> = {
  SUCCESS_RATE: "识别成功率",
  QUEUE_BACKLOG: "队列积压",
  PROCESSING_TIME: "处理超时",
}

/**
 * 实时监控页面
 */
export function MonitoringPage() {
  const { setTitle } = usePageTitle()

  // 统计数据（队列积压）
  const [overview, setOverview] = useState<
    StatisticsOverviewResponse["data"] | null
  >(null)
  const [overviewLoading, setOverviewLoading] = useState(true)

  // 处理中任务
  const [processingTasks, setProcessingTasks] = useState<OcrTaskResponse[]>([])
  const [tasksLoading, setTasksLoading] = useState(true)

  // 最近告警记录（未解决的）
  const [alertRecords, setAlertRecords] = useState<AlertRecord[]>([])
  const [alertsLoading, setAlertsLoading] = useState(true)

  // 手动刷新状态
  const [refreshing, setRefreshing] = useState(false)

  // 加载统计数据
  const loadOverview = useCallback(async () => {
    try {
      const res = await statisticsApi.getOverview()
      if (res.data) {
        setOverview(res.data)
      }
    } catch (e) {
      console.error("加载统计概览失败:", e)
    } finally {
      setOverviewLoading(false)
    }
  }, [])

  // 加载处理中任务
  const loadProcessingTasks = useCallback(async () => {
    try {
      const res = await ocrApi.listTasks({
        status: "PROCESSING",
        page: 1,
        page_size: 50,
      })
      if (res.success && res.data) {
        setProcessingTasks(res.data)
      }
    } catch (e) {
      console.error("加载处理中任务失败:", e)
    } finally {
      setTasksLoading(false)
    }
  }, [])

  // 加载告警记录
  const loadAlertRecords = useCallback(async () => {
    try {
      const res = await alertApi.listRecords({
        is_resolved: false,
        page_size: 10,
      })
      setAlertRecords(res.data)
    } catch (e) {
      console.error("加载告警记录失败:", e)
    } finally {
      setAlertsLoading(false)
    }
  }, [])

  // 全量刷新
  const loadAll = useCallback(async () => {
    setRefreshing(true)
    await Promise.all([
      loadOverview(),
      loadProcessingTasks(),
      loadAlertRecords(),
    ])
    setRefreshing(false)
  }, [loadOverview, loadProcessingTasks, loadAlertRecords])

  // 初始加载 + 定时轮询
  useEffect(() => {
    setTitle("实时监控")
    loadAll()

    const interval = setInterval(() => {
      loadOverview()
      loadProcessingTasks()
    }, POLL_INTERVAL)

    return () => {
      clearInterval(interval)
      setTitle("")
    }
  }, [loadAll, loadOverview, loadProcessingTasks, setTitle])

  // 任务状态分布
  const taskStatusData = overview
    ? [
        {
          name: "待处理",
          value: overview.pending_tasks,
          color: STATUS_COLORS.pending,
        },
        {
          name: "处理中",
          value: overview.processing_tasks,
          color: STATUS_COLORS.processing,
        },
        {
          name: "已完成",
          value: overview.completed_tasks,
          color: STATUS_COLORS.completed,
        },
        {
          name: "失败",
          value: overview.failed_tasks,
          color: STATUS_COLORS.failed,
        },
      ].filter((d) => d.value > 0)
    : []

  const queueItems = [
    {
      label: "高优先级",
      value: overview?.queue_backlog?.high ?? 0,
      color: "text-red-600",
      bg: "bg-red-50 dark:bg-red-900/20",
    },
    {
      label: "普通优先级",
      value: overview?.queue_backlog?.normal ?? 0,
      color: "text-amber-600",
      bg: "bg-amber-50 dark:bg-amber-900/20",
    },
    {
      label: "低优先级",
      value: overview?.queue_backlog?.low ?? 0,
      color: "text-emerald-600",
      bg: "bg-emerald-50 dark:bg-emerald-900/20",
    },
  ]

  return (
    <div className="flex flex-col gap-6 bg-slate-50 p-6 dark:bg-slate-950">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold">实时监控</h1>
          <p className="text-xs text-muted-foreground mt-0.5">
            每 {POLL_INTERVAL / 1000} 秒自动刷新
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={loadAll}
          disabled={refreshing}
        >
          <RefreshCw
            className={`h-4 w-4 mr-1 ${refreshing ? "animate-spin" : ""}`}
          />
          刷新
        </Button>
      </div>

      {/* 队列积压 + 任务状态分布 */}
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        {/* 队列积压 */}
        <Card className="border-slate-200 dark:border-slate-800">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Layers className="h-4 w-4 text-muted-foreground" />
              <CardTitle className="text-base">队列积压</CardTitle>
            </div>
            <CardDescription>各优先级队列当前待处理消息数</CardDescription>
          </CardHeader>
          <CardContent>
            {overviewLoading ? (
              <div className="flex h-24 items-center justify-center text-muted-foreground text-sm">
                加载中...
              </div>
            ) : (
              <div className="grid grid-cols-3 gap-3">
                {queueItems.map((item) => (
                  <div key={item.label} className={`rounded-xl p-4 ${item.bg}`}>
                    <div className={`text-3xl font-bold ${item.color}`}>
                      {item.value}
                    </div>
                    <div className="mt-1 text-sm text-muted-foreground">
                      {item.label}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* 任务状态分布 */}
        <Card className="border-slate-200 dark:border-slate-800">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Server className="h-4 w-4 text-muted-foreground" />
              <CardTitle className="text-base">任务状态分布</CardTitle>
            </div>
            <CardDescription>各状态任务数量分布</CardDescription>
          </CardHeader>
          <CardContent>
            {overviewLoading || taskStatusData.length === 0 ? (
              <div className="flex h-24 items-center justify-center text-muted-foreground text-sm">
                {overviewLoading ? "加载中..." : "暂无数据"}
              </div>
            ) : (
              <div className="flex items-center gap-4">
                <div className="h-[120px] w-[120px] flex-shrink-0">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={taskStatusData}
                        cx="50%"
                        cy="50%"
                        innerRadius={35}
                        outerRadius={55}
                        paddingAngle={2}
                        dataKey="value"
                      >
                        {taskStatusData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Pie>
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="flex flex-col gap-1.5">
                  {taskStatusData.map((item) => (
                    <div key={item.name} className="flex items-center gap-2">
                      <div
                        className="h-2.5 w-2.5 rounded-full flex-shrink-0"
                        style={{ backgroundColor: item.color }}
                      />
                      <span className="text-sm text-muted-foreground">
                        {item.name}
                      </span>
                      <Badge variant="secondary" className="text-xs ml-auto">
                        {item.value}
                      </Badge>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 处理中任务列表 */}
      <Card className="border-slate-200 dark:border-slate-800">
        <CardHeader>
          <div className="flex items-center gap-2">
            <Clock className="h-4 w-4 text-muted-foreground" />
            <CardTitle className="text-base">处理中任务</CardTitle>
          </div>
          <CardDescription>当前正在处理的 OCR 任务</CardDescription>
        </CardHeader>
        <CardContent>
          {tasksLoading ? (
            <div className="flex h-32 items-center justify-center text-muted-foreground text-sm">
              加载中...
            </div>
          ) : processingTasks.length === 0 ? (
            <div className="flex h-32 items-center justify-center text-muted-foreground text-sm">
              暂无处理中任务
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow className="bg-muted/50">
                  <TableHead className="text-xs">任务ID</TableHead>
                  <TableHead className="text-xs">类型</TableHead>
                  <TableHead className="text-xs">优先级</TableHead>
                  <TableHead className="text-xs">进度</TableHead>
                  <TableHead className="text-xs">总数</TableHead>
                  <TableHead className="text-xs">成功</TableHead>
                  <TableHead className="text-xs">失败</TableHead>
                  <TableHead className="text-xs">创建时间</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {processingTasks.map((task) => (
                  <TableRow key={task.id}>
                    <TableCell className="font-mono text-xs">
                      {task.id}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {task.task_type === "batch" ? "批量" : "验证"}
                    </TableCell>
                    <TableCell className="text-xs">
                      <Badge
                        variant="outline"
                        className={
                          task.priority === "HIGH"
                            ? "text-red-600 border-red-200"
                            : task.priority === "LOW"
                              ? "text-emerald-600 border-emerald-200"
                              : ""
                        }
                      >
                        {task.priority === "HIGH"
                          ? "高"
                          : task.priority === "LOW"
                            ? "低"
                            : "普通"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs">
                      <div className="w-24 bg-muted rounded-full h-1.5 overflow-hidden">
                        <div
                          className="bg-blue-500 h-1.5 transition-all"
                          style={{ width: `${task.progress}%` }}
                        />
                      </div>
                      <span className="text-xs text-muted-foreground mt-0.5 block">
                        {Math.round(task.progress)}%
                      </span>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {task.total_count}
                    </TableCell>
                    <TableCell className="text-xs text-emerald-600">
                      {task.completed_count}
                    </TableCell>
                    <TableCell className="text-xs text-red-500">
                      {task.failed_count}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {task.created_at
                        ? new Date(task.created_at).toLocaleString()
                        : "-"}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* 最近告警记录 */}
      <Card className="border-slate-200 dark:border-slate-800">
        <CardHeader>
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
            <CardTitle className="text-base">未解决告警</CardTitle>
          </div>
          <CardDescription>最近的未处理告警记录</CardDescription>
        </CardHeader>
        <CardContent>
          {alertsLoading ? (
            <div className="flex h-32 items-center justify-center text-muted-foreground text-sm">
              加载中...
            </div>
          ) : alertRecords.length === 0 ? (
            <div className="flex h-32 items-center justify-center text-muted-foreground text-sm">
              暂无未解决告警
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow className="bg-muted/50">
                  <TableHead className="text-xs">告警类型</TableHead>
                  <TableHead className="text-xs">触发值</TableHead>
                  <TableHead className="text-xs">阈值</TableHead>
                  <TableHead className="text-xs">消息</TableHead>
                  <TableHead className="text-xs">触发时间</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {alertRecords.map((record) => (
                  <TableRow key={record.id}>
                    <TableCell className="text-xs">
                      <Badge
                        variant="outline"
                        className="text-amber-600 border-amber-200"
                      >
                        {ALERT_TYPE_LABELS[record.alert_type] ??
                          record.alert_type}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs font-mono text-red-500">
                      {record.alert_type === "SUCCESS_RATE"
                        ? `${record.trigger_value}%`
                        : record.alert_type === "QUEUE_BACKLOG"
                          ? record.trigger_value
                          : `${record.trigger_value}ms`}
                    </TableCell>
                    <TableCell className="text-xs font-mono text-muted-foreground">
                      {record.alert_type === "SUCCESS_RATE"
                        ? `${record.threshold_value}%`
                        : record.alert_type === "QUEUE_BACKLOG"
                          ? record.threshold_value
                          : `${record.threshold_value}ms`}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground max-w-[300px] truncate">
                      {record.message}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {new Date(record.created_at).toLocaleString()}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
