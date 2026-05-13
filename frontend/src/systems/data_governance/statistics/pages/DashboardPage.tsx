/**
 * 统计看板页面
 *
 * @module systems/data_governance/statistics/pages/DashboardPage
 */
import { BarChart3, RefreshCw } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { DateRangePicker } from "@/components/ui/date-range-picker"
import { useStatsEvents, type StatsUpdateEvent } from "@/hooks/useStatsEvents"
import {
  Bar,
  BarChart,
  Cell,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"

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
import type {
  ArchiveTypeStatsItem,
  QueueBacklogItem,
  TaskTrendItem,
} from "../api/client"
import { statisticsApi } from "../api/client"

interface StatisticsOverview {
  today_processed: number
  today_total: number
  today_success_rate: number
  avg_processing_time_ms: number
  pending_tasks: number
  processing_tasks: number
  completed_tasks: number
  failed_tasks: number
  queue_backlog: QueueBacklogItem
}

/**
 * 统计看板页面
 */
export function StatisticsDashboardPage() {
  const { setTitle } = usePageTitle()
  const [overview, setOverview] = useState<StatisticsOverview | null>(null)
  const [trend, setTrend] = useState<TaskTrendItem[]>([])
  const [archiveTypeStats, setArchiveTypeStats] = useState<
    ArchiveTypeStatsItem[]
  >([])
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [dateRange, setDateRange] = useState<{ start: string; end: string }>({
    start: "",
    end: "",
  })

  // 加载统计数据
  const loadStatistics = useCallback(async () => {
    setLoading(true)
    try {
      const [overviewRes, trendRes, archiveTypeRes] = await Promise.all([
        statisticsApi.getOverview(),
        statisticsApi.getTrend({ start_date: dateRange.start || undefined, end_date: dateRange.end || undefined }),
        statisticsApi.getArchiveTypeStats({ start_date: dateRange.start || undefined, end_date: dateRange.end || undefined }),
      ])

      if (overviewRes.data) {
        setOverview(overviewRes.data)
      }
      if (trendRes.data) {
        setTrend(trendRes.data)
      }
      if (archiveTypeRes.data) {
        setArchiveTypeStats(archiveTypeRes.data)
      }
      setLastUpdated(new Date())
    } catch (error) {
      console.error("加载统计数据失败:", error)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    setTitle("数据统计")
    return () => setTitle("")
  }, [setTitle])

  useEffect(() => {
    loadStatistics()
  }, [loadStatistics, dateRange])

  // 自动轮询，每 30 秒刷新一次
  useEffect(() => {
    const interval = setInterval(() => {
      loadStatistics()
    }, 30_000)
    return () => clearInterval(interval)
  }, [loadStatistics])

  // SSE 实时统计更新
  useStatsEvents({
    onMessage: useCallback((event: StatsUpdateEvent) => {
      setOverview((prev) => prev ? {
        ...prev,
        queue_backlog: event.queue_backlog,
        today_processed: event.today_processed,
        today_total: event.today_total,
        today_success_rate: event.today_success_rate,
      } : prev)
      setLastUpdated(new Date())
    }, []),
    onError: useCallback((error: Event) => {
      console.error("SSE 连接错误:", error)
    }, []),
  })

  // 格式化处理时间
  const formatProcessingTime = (ms: number) => {
    if (ms < 1000) return `${ms}ms`
    return `${(ms / 1000).toFixed(1)}s`
  }

  const priorityQueueItems = [
    {
      label: "高优先级",
      value: overview?.queue_backlog?.high ?? 0,
      tone: "text-red-600",
      surface: "bg-red-50 dark:bg-red-900/20",
    },
    {
      label: "普通优先级",
      value: overview?.queue_backlog?.normal ?? 0,
      tone: "text-amber-600",
      surface: "bg-amber-50 dark:bg-amber-900/20",
    },
    {
      label: "低优先级",
      value: overview?.queue_backlog?.low ?? 0,
      tone: "text-emerald-600",
      surface: "bg-emerald-50 dark:bg-emerald-900/20",
    },
  ]

  const actionItems = [
    {
      label: "待处理任务",
      value: overview?.pending_tasks ?? 0,
      description: "建议优先检查积压是否集中在某个优先级队列。",
    },
    {
      label: "失败任务",
      value: overview?.failed_tasks ?? 0,
      description: "失败量偏高时应回看模板质量和 OCR 模型配置。",
    },
    {
      label: "处理中任务",
      value: overview?.processing_tasks ?? 0,
      description: "持续处理中不下降时，优先排查工作线程和外部 OCR 接口。",
    },
  ]

  return (
    <div className="flex flex-col gap-4 bg-slate-50 p-4 dark:bg-slate-950">
      <div className="rounded-lg border bg-white px-3 py-2 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="space-y-0.5">
            <div className="flex items-center gap-2">
              {lastUpdated ? (
                <span className="text-xs text-muted-foreground">
                  最近更新 {lastUpdated.toLocaleTimeString()}
                </span>
              ) : null}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <DateRangePicker
              startDate={dateRange.start}
              endDate={dateRange.end}
              onStartDateChange={(date) => setDateRange((prev) => ({ ...prev, start: date }))}
              onEndDateChange={(date) => setDateRange((prev) => ({ ...prev, end: date }))}
            />
            <Button
              variant="outline"
              size="sm"
              onClick={loadStatistics}
              disabled={loading}
              className="h-8 px-2.5 text-xs"
            >
              <RefreshCw
                className={`mr-1.5 h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`}
              />
              {loading ? "刷新中..." : "刷新"}
            </Button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="space-y-1 px-4 py-3 pb-1">
            <CardDescription className="text-xs">今日处理量</CardDescription>
            <CardTitle className="text-2xl">
              {overview?.today_processed ?? 0}
            </CardTitle>
          </CardHeader>
          <CardContent className="px-4 pb-3 pt-1">
            <div className="text-xs text-muted-foreground">
              总任务: {overview?.today_total ?? 0}
            </div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="space-y-1 px-4 py-3 pb-1">
            <CardDescription className="text-xs">识别成功率</CardDescription>
            <CardTitle className="text-2xl">
              {overview?.today_success_rate ?? 0}%
            </CardTitle>
          </CardHeader>
          <CardContent className="px-4 pb-3 pt-1">
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-muted rounded-full h-2 overflow-hidden">
                {(() => {
                  const rate = overview?.today_success_rate ?? 0
                  const color = rate < 60
                    ? "bg-red-500"
                    : rate < 80
                      ? "bg-amber-500"
                      : "bg-green-500"
                  return (
                    <div
                      className={`${color} h-2 transition-all duration-500`}
                      style={{ width: `${rate}%` }}
                    />
                  )
                })()}
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="space-y-1 px-4 py-3 pb-1">
            <CardDescription className="text-xs">平均处理时间</CardDescription>
            <CardTitle className="text-2xl">
              {formatProcessingTime(overview?.avg_processing_time_ms ?? 0)}
            </CardTitle>
          </CardHeader>
          <CardContent className="px-4 pb-3 pt-1">
            <div className="text-xs text-muted-foreground">每任务耗时</div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="space-y-1 px-4 py-3 pb-1">
            <CardDescription className="text-xs">任务状态</CardDescription>
            <CardTitle className="text-xl flex gap-2">
              <span className="text-blue-500">
                {overview?.processing_tasks ?? 0}
              </span>
              <span className="text-muted-foreground">/</span>
              <span className="text-yellow-500">
                {overview?.pending_tasks ?? 0}
              </span>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex gap-2 px-4 pb-3 pt-1">
            <Badge variant="secondary">
              处理中 {overview?.processing_tasks ?? 0}
            </Badge>
            <Badge variant="outline">
              待处理 {overview?.pending_tasks ?? 0}
            </Badge>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-3 xl:grid-cols-[1.2fr_0.8fr]">
        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="px-4 py-3">
            <CardTitle>队列积压</CardTitle>
            <CardDescription className="text-xs">
              按优先级查看当前待处理任务，帮助识别队列堵点。
            </CardDescription>
          </CardHeader>
          <CardContent className="px-4 pb-4 pt-0">
            <div className="grid grid-cols-1 gap-2 md:grid-cols-3">
              {priorityQueueItems.map((item) => (
                <div
                  key={item.label}
                  className={`rounded-lg px-3 py-3 ${item.surface}`}
                >
                  <div className={`text-2xl font-bold ${item.tone}`}>
                    {item.value}
                  </div>
                  <div className="mt-0.5 text-xs text-muted-foreground">
                    {item.label}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="px-4 py-3">
            <CardTitle>待处理事项</CardTitle>
            <CardDescription className="text-xs">
              把统计信号翻译成可执行的排查动作。
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 px-4 pb-4 pt-0">
            {actionItems.map((item) => (
              <div
                key={item.label}
                className="rounded-lg border bg-slate-50 p-2.5 dark:border-slate-800 dark:bg-slate-950"
              >
                <div className="flex items-center justify-between gap-3">
                  <span className="text-sm font-medium">{item.label}</span>
                  <Badge variant={item.value > 0 ? "secondary" : "outline"}>
                    {item.value}
                  </Badge>
                </div>
                <p className="mt-2 text-xs text-muted-foreground">
                  {item.description}
                </p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      <Card className="border-slate-200 shadow-sm dark:border-slate-800">
        <CardHeader className="px-4 py-3">
          <CardTitle>近 7 天任务趋势</CardTitle>
          <CardDescription className="text-xs">
            每日任务创建、完成和成功率，帮助判断趋势是否异常。
          </CardDescription>
        </CardHeader>
        <CardContent className="px-4 pb-4 pt-0">
          {loading ? (
            <div className="flex h-32 items-center justify-center text-muted-foreground">
              加载中...
            </div>
          ) : trend.length === 0 ? (
            <div className="flex flex-col h-32 items-center justify-center gap-2 text-muted-foreground">
              <BarChart3 className="h-8 w-8 opacity-40" />
              <div className="space-y-1 text-center">
                <p className="text-sm font-medium">暂无趋势数据</p>
                <p className="text-xs">选择日期范围后数据将自动展示</p>
              </div>
            </div>
          ) : (
            <div className="h-[240px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trend} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis yAxisId="left" tick={{ fontSize: 12 }} />
                  <YAxis
                    yAxisId="right"
                    orientation="right"
                    tick={{ fontSize: 12 }}
                    domain={[0, 100]}
                    tickFormatter={(v) => `${v}%`}
                  />
                  <Tooltip
                    formatter={(value: number, name: string) => {
                      if (name === "success_rate") return [`${value}%`, "成功率"]
                      return [value, name === "created_count" ? "新建" : name === "completed_count" ? "完成" : "成功"]
                    }}
                  />
                  <Legend />
                  <Line
                    yAxisId="left"
                    type="monotone"
                    dataKey="created_count"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    dot={{ fill: "#3B82F6" }}
                    name="新建"
                  />
                  <Line
                    yAxisId="left"
                    type="monotone"
                    dataKey="completed_count"
                    stroke="#10B981"
                    strokeWidth={2}
                    dot={{ fill: "#10B981" }}
                    name="完成"
                  />
                  <Line
                    yAxisId="left"
                    type="monotone"
                    dataKey="success_count"
                    stroke="#F59E0B"
                    strokeWidth={2}
                    dot={{ fill: "#F59E0B" }}
                    name="成功"
                  />
                  <Line
                    yAxisId="right"
                    type="monotone"
                    dataKey="success_rate"
                    stroke="#EF4444"
                    strokeWidth={2}
                    dot={{ fill: "#EF4444" }}
                    name="成功率"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-3 lg:grid-cols-2">
        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="px-4 py-3">
            <CardTitle>档案类型统计</CardTitle>
            <CardDescription className="text-xs">各类型档案的处理量和成功率</CardDescription>
          </CardHeader>
          <CardContent className="px-4 pb-4 pt-0">
            {loading ? (
              <div className="flex items-center justify-center h-32 text-muted-foreground">
                加载中...
              </div>
            ) : archiveTypeStats.length === 0 ? (
              <div className="flex items-center justify-center h-32 text-muted-foreground">
                暂无数据
              </div>
            ) : (
              <div className="h-[240px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={archiveTypeStats} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
                    <XAxis dataKey="archive_type" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip
                      formatter={(value: number, name: string) => {
                        if (name === "success_rate") return [`${value}%`, "成功率"]
                        return [value, name === "total_count" ? "总数" : name === "success_count" ? "成功" : "失败"]
                      }}
                    />
                    <Legend />
                    <Bar dataKey="success_count" fill="#22c55e" name="成功" />
                    <Bar dataKey="failed_count" fill="#ef4444" name="失败" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="border-slate-200 shadow-sm dark:border-slate-800">
          <CardHeader className="px-4 py-3">
            <CardTitle>运行概览</CardTitle>
            <CardDescription className="text-xs">
              从完成量、失败量和平均耗时观察当前系统负载。
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2.5 px-4 pb-4 pt-0">
            <div className="rounded-lg bg-slate-50 px-3 py-3 dark:bg-slate-950">
              <div className="text-xs text-muted-foreground">已完成任务</div>
              <div className="mt-1 text-2xl font-bold">
                {overview?.completed_tasks ?? 0}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <div className="rounded-lg bg-red-50 px-3 py-3 dark:bg-red-950/20">
                <div className="text-xs text-muted-foreground">失败任务</div>
                <div className="mt-1 text-xl font-semibold text-red-600">
                  {overview?.failed_tasks ?? 0}
                </div>
              </div>
              <div className="rounded-lg bg-sky-50 px-3 py-3 dark:bg-sky-950/20">
                <div className="text-xs text-muted-foreground">平均耗时</div>
                <div className="mt-1 text-xl font-semibold text-sky-600">
                  {formatProcessingTime(overview?.avg_processing_time_ms ?? 0)}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {lastUpdated && (
        <div className="text-xs text-muted-foreground text-center">
          最后更新: {lastUpdated.toLocaleTimeString()}
        </div>
      )}
    </div>
  )
}
