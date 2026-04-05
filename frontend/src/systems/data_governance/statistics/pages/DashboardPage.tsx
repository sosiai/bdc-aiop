/**
 * 统计看板页面
 *
 * @module systems/data_governance/statistics/pages/DashboardPage
 */
import { RefreshCw } from "lucide-react"
import { useCallback, useEffect, useState } from "react"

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
import { statisticsApi } from "../api/client"
import type {
  ArchiveTypeStatsItem,
  QueueBacklogItem,
  TaskTrendItem,
} from "../api/client"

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
  const [overview, setOverview] = useState<StatisticsOverview | null>(null)
  const [trend, setTrend] = useState<TaskTrendItem[]>([])
  const [archiveTypeStats, setArchiveTypeStats] = useState<ArchiveTypeStatsItem[]>([])
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  // 加载统计数据
  const loadStatistics = useCallback(async () => {
    setLoading(true)
    try {
      const [overviewRes, trendRes, archiveTypeRes] = await Promise.all([
        statisticsApi.getOverview(),
        statisticsApi.getTrend(7),
        statisticsApi.getArchiveTypeStats(),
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
    loadStatistics()
  }, [loadStatistics])

  // 格式化处理时间
  const formatProcessingTime = (ms: number) => {
    if (ms < 1000) return `${ms}ms`
    return `${(ms / 1000).toFixed(1)}s`
  }

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">数据统计</h1>
          <p className="text-muted-foreground">OCR 处理数据统计与分析</p>
        </div>
        <Button variant="outline" size="sm" onClick={loadStatistics} disabled={loading}>
          <RefreshCw className={`h-4 w-4 mr-2 ${loading ? "animate-spin" : ""}`} />
          刷新
        </Button>
      </div>

      {/* 核心指标卡片 */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {/* 今日处理量 */}
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>今日处理量</CardDescription>
            <CardTitle className="text-3xl">
              {overview?.today_processed ?? 0}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-xs text-muted-foreground">
              总任务: {overview?.today_total ?? 0}
            </div>
          </CardContent>
        </Card>

        {/* 识别成功率 */}
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>识别成功率</CardDescription>
            <CardTitle className="text-3xl">
              {overview?.today_success_rate ?? 0}%
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-muted rounded-full h-2 overflow-hidden">
                <div
                  className="bg-green-500 h-2 transition-all"
                  style={{ width: `${overview?.today_success_rate ?? 0}%` }}
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* 平均处理时间 */}
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>平均处理时间</CardDescription>
            <CardTitle className="text-3xl">
              {formatProcessingTime(overview?.avg_processing_time_ms ?? 0)}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-xs text-muted-foreground">每任务耗时</div>
          </CardContent>
        </Card>

        {/* 任务状态 */}
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>任务状态</CardDescription>
            <CardTitle className="text-2xl flex gap-2">
              <span className="text-blue-500">{overview?.processing_tasks ?? 0}</span>
              <span className="text-muted-foreground">/</span>
              <span className="text-yellow-500">{overview?.pending_tasks ?? 0}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex gap-2">
            <Badge variant="secondary">处理中 {overview?.processing_tasks ?? 0}</Badge>
            <Badge variant="outline">待处理 {overview?.pending_tasks ?? 0}</Badge>
          </CardContent>
        </Card>
      </div>

      {/* 队列积压 */}
      <Card>
        <CardHeader>
          <CardTitle>队列积压</CardTitle>
          <CardDescription>各优先级队列的待处理任务数量</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-4">
            <div className="flex flex-col items-center p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
              <span className="text-2xl font-bold text-red-600">
                {overview?.queue_backlog?.high ?? 0}
              </span>
              <span className="text-sm text-muted-foreground">高优先级</span>
            </div>
            <div className="flex flex-col items-center p-4 bg-yellow-50 dark:bg-yellow-900/20 rounded-lg">
              <span className="text-2xl font-bold text-yellow-600">
                {overview?.queue_backlog?.normal ?? 0}
              </span>
              <span className="text-sm text-muted-foreground">普通优先级</span>
            </div>
            <div className="flex flex-col items-center p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
              <span className="text-2xl font-bold text-green-600">
                {overview?.queue_backlog?.low ?? 0}
              </span>
              <span className="text-sm text-muted-foreground">低优先级</span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* 任务趋势和档案类型统计 */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {/* 任务趋势 */}
        <Card>
          <CardHeader>
            <CardTitle>近7天任务趋势</CardTitle>
            <CardDescription>每日任务创建和完成情况</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="flex items-center justify-center h-40 text-muted-foreground">
                加载中...
              </div>
            ) : trend.length === 0 ? (
              <div className="flex items-center justify-center h-40 text-muted-foreground">
                暂无数据
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>日期</TableHead>
                    <TableHead className="text-right">新建</TableHead>
                    <TableHead className="text-right">完成</TableHead>
                    <TableHead className="text-right">成功</TableHead>
                    <TableHead className="text-right">成功率</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {trend.map((item) => (
                    <TableRow key={item.date}>
                      <TableCell className="font-medium">{item.date}</TableCell>
                      <TableCell className="text-right">{item.created_count}</TableCell>
                      <TableCell className="text-right">{item.completed_count}</TableCell>
                      <TableCell className="text-right">{item.success_count}</TableCell>
                      <TableCell className="text-right">
                        <Badge
                          variant={
                            item.success_rate >= 90
                              ? "default"
                              : item.success_rate >= 70
                                ? "secondary"
                                : "destructive"
                          }
                        >
                          {item.success_rate}%
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        {/* 档案类型统计 */}
        <Card>
          <CardHeader>
            <CardTitle>档案类型统计</CardTitle>
            <CardDescription>各类型档案的处理量和成功率</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="flex items-center justify-center h-40 text-muted-foreground">
                加载中...
              </div>
            ) : archiveTypeStats.length === 0 ? (
              <div className="flex items-center justify-center h-40 text-muted-foreground">
                暂无数据
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>档案类型</TableHead>
                    <TableHead className="text-right">总数</TableHead>
                    <TableHead className="text-right">成功</TableHead>
                    <TableHead className="text-right">失败</TableHead>
                    <TableHead className="text-right">成功率</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {archiveTypeStats.map((item) => (
                    <TableRow key={item.archive_type}>
                      <TableCell className="font-medium">{item.archive_type}</TableCell>
                      <TableCell className="text-right">{item.total_count}</TableCell>
                      <TableCell className="text-right text-green-600">
                        {item.success_count}
                      </TableCell>
                      <TableCell className="text-right text-red-600">
                        {item.failed_count}
                      </TableCell>
                      <TableCell className="text-right">
                        <Badge
                          variant={
                            item.success_rate >= 90
                              ? "default"
                              : item.success_rate >= 70
                                ? "secondary"
                                : "destructive"
                          }
                        >
                          {item.success_rate}%
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 最后更新时间 */}
      {lastUpdated && (
        <div className="text-xs text-muted-foreground text-center">
          最后更新: {lastUpdated.toLocaleTimeString()}
        </div>
      )}
    </div>
  )
}
