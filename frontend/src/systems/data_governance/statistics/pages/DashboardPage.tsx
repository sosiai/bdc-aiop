/**
 * 统计分析页 - 批次进度看板为主体
 */
import { useNavigate } from "@tanstack/react-router"
import {
  Activity,
  BarChart3,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  ExternalLink,
  Layers,
  RefreshCw,
} from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import {
  Bar,
  BarChart,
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
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { getBatchStatusConfig } from "@/lib/status-config"
import { usePageTitle } from "@/routes/_layout"
import { archiveApi } from "@/systems/data_governance/template/api"
import type { ArchiveBatchResponse } from "@/systems/data_governance/template/api/types"
import type { BatchOcrStatsItem, TaskTrendItem, ArchiveTypeStatsItem } from "../api/client"
import { statisticsApi } from "../api/client"

interface MergedBatchData extends ArchiveBatchResponse {
  ocrStats?: BatchOcrStatsItem
}

function BatchProgressBar({
  label,
  value,
  total,
  color,
}: {
  label: string
  value: number
  total: number
  color: string
}) {
  const pct = total > 0 ? Math.round((value / total) * 100) : 0
  return (
    <div className="flex items-center gap-3">
      <span className="w-16 shrink-0 text-xs text-muted-foreground">{label}</span>
      <div className="flex-1">
        <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
          <div
            className={`h-2 rounded-full transition-all duration-500 ${color}`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>
      <span className="w-10 text-right text-xs font-medium tabular-nums">{pct}%</span>
      <span className="w-32 text-right text-xs text-muted-foreground tabular-nums">
        {value.toLocaleString()} / {total.toLocaleString()}
      </span>
    </div>
  )
}

function BatchCard({ batch, onNavigate }: { batch: MergedBatchData; onNavigate: (path: string) => void }) {
  const sc = getBatchStatusConfig(batch.status)
  const totalCount = batch.total_count || 0
  const processedCount = batch.processed_count || 0
  const ocrResultCount = batch.ocrStats?.ocr_result_count || 0
  const accuracyRate = batch.ocrStats?.accuracy_rate

  return (
    <Card className="border-border shadow-sm">
      <CardContent className="p-4">
        <div className="mb-3 flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="truncate text-sm font-semibold">{batch.batch_name}</span>
              <Badge className={`shrink-0 text-xs ${sc.className}`} variant="secondary">
                {sc.label}
              </Badge>
            </div>
            <div className="mt-0.5 flex items-center gap-3 text-xs text-muted-foreground">
              <span>{batch.batch_no}</span>
              <span>总量 {totalCount.toLocaleString()} 档案</span>
              {batch.created_at && (
                <span>{new Date(batch.created_at).toLocaleDateString("zh-CN")}</span>
              )}
              {accuracyRate != null && (
                <span className="text-green-600 font-medium">
                  准确率 {(accuracyRate * 100).toFixed(1)}%
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="space-y-2">
          <BatchProgressBar
            label="预处理"
            value={processedCount}
            total={totalCount}
            color="bg-blue-500"
          />
          <BatchProgressBar
            label="OCR识别"
            value={ocrResultCount}
            total={totalCount}
            color="bg-teal-500"
          />
          <BatchProgressBar
            label="审阅完成"
            value={0}
            total={totalCount}
            color="bg-green-500"
          />
        </div>

        <div className="mt-3 flex items-center gap-2 border-t border-border pt-3">
          <Button
            variant="ghost"
            size="sm"
            className="h-7 px-2 text-xs"
            onClick={() => onNavigate(`/data-governance/archive-batch`)}
          >
            预处理管理
            <ExternalLink className="ml-1 h-3 w-3" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            className="h-7 px-2 text-xs"
            onClick={() => onNavigate(`/data-governance/ocr/tasks`)}
          >
            OCR任务
            <ExternalLink className="ml-1 h-3 w-3" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            className="h-7 px-2 text-xs"
            onClick={() => onNavigate(`/data-governance/ocr/review-workbench`)}
          >
            审阅工作台
            <ExternalLink className="ml-1 h-3 w-3" />
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

export function StatisticsDashboardPage() {
  const { setTitle } = usePageTitle()
  const navigate = useNavigate()

  const [overview, setOverview] = useState<{
    today_processed: number
    today_success_rate: number
    pending_tasks: number
    processing_tasks: number
    completed_tasks: number
    failed_tasks: number
    queue_backlog: { high: number; normal: number; low: number }
  } | null>(null)

  const [batches, setBatches] = useState<MergedBatchData[]>([])
  const [trend, setTrend] = useState<TaskTrendItem[]>([])
  const [archiveTypeStats, setArchiveTypeStats] = useState<ArchiveTypeStatsItem[]>([])
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [chartsOpen, setChartsOpen] = useState(false)
  const [batchFilter, setBatchFilter] = useState<"active" | "all">("active")

  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const [overviewRes, batchRes, ocrStatsRes, trendRes, archiveTypeRes] = await Promise.all([
        statisticsApi.getOverview(),
        archiveApi.listBatches({ page_size: 50 }),
        statisticsApi.getBatchOcrStats(),
        statisticsApi.getTrend(),
        statisticsApi.getArchiveTypeStats(),
      ])

      if (overviewRes.data) setOverview(overviewRes.data)
      if (trendRes.data) setTrend(trendRes.data)
      if (archiveTypeRes.data) setArchiveTypeStats(archiveTypeRes.data)

      const ocrMap = new Map<number, BatchOcrStatsItem>()
      if (ocrStatsRes.data) {
        for (const item of ocrStatsRes.data) ocrMap.set(item.batch_id, item)
      }

      const batchList = (batchRes.items || []).map((b: ArchiveBatchResponse) => ({
        ...b,
        ocrStats: ocrMap.get(b.id),
      }))
      setBatches(batchList)
      setLastUpdated(new Date())
    } catch (err) {
      console.error("加载统计数据失败:", err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    setTitle("统计分析")
    loadData()
    const timer = setInterval(loadData, 60_000)
    return () => {
      clearInterval(timer)
      setTitle("")
    }
  }, [setTitle, loadData])

  const totalQueueBacklog =
    (overview?.queue_backlog?.high ?? 0) +
    (overview?.queue_backlog?.normal ?? 0) +
    (overview?.queue_backlog?.low ?? 0)

  const activeBatches = batches.filter(
    (b) => b.status === "processing" || b.status === "PROCESSING",
  )
  const displayBatches = batchFilter === "active" && activeBatches.length > 0
    ? activeBatches
    : batches

  const kpiCards = [
    {
      label: "今日处理量",
      value: overview?.today_processed ?? 0,
      sub: `成功率 ${overview?.today_success_rate ?? 0}%`,
      icon: <Activity className="h-4 w-4 text-blue-500" />,
    },
    {
      label: "活跃批次",
      value: activeBatches.length,
      sub: `共 ${batches.length} 个批次`,
      icon: <Layers className="h-4 w-4 text-teal-500" />,
    },
    {
      label: "队列积压",
      value: totalQueueBacklog,
      sub: `高 ${overview?.queue_backlog?.high ?? 0} / 普 ${overview?.queue_backlog?.normal ?? 0} / 低 ${overview?.queue_backlog?.low ?? 0}`,
      icon: <BarChart3 className="h-4 w-4 text-amber-500" />,
    },
    {
      label: "任务完成",
      value: overview?.completed_tasks ?? 0,
      sub: `失败 ${overview?.failed_tasks ?? 0} / 处理中 ${overview?.processing_tasks ?? 0}`,
      icon: <CheckCircle2 className="h-4 w-4 text-green-500" />,
    },
  ]

  return (
    <div className="flex flex-col gap-4 bg-muted/30 p-4">
      {/* 顶栏 */}
      <div className="flex items-center justify-between">
        <h1 className="text-base font-semibold">统计分析</h1>
        <div className="flex items-center gap-2">
          {lastUpdated && (
            <span className="text-xs text-muted-foreground">
              {lastUpdated.toLocaleTimeString("zh-CN")} 更新
            </span>
          )}
          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            disabled={loading}
            className="h-7 px-2.5 text-xs"
          >
            <RefreshCw className={`mr-1 h-3 w-3 ${loading ? "animate-spin" : ""}`} />
            刷新
          </Button>
        </div>
      </div>

      {/* KPI 行 */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {kpiCards.map((card) => (
          <Card key={card.label} className="border-border shadow-sm">
            <CardContent className="flex items-start gap-3 p-3">
              <div className="mt-0.5">{card.icon}</div>
              <div className="min-w-0">
                <div className="text-xs text-muted-foreground">{card.label}</div>
                <div className="text-xl font-bold tabular-nums">{card.value.toLocaleString()}</div>
                <div className="text-xs text-muted-foreground">{card.sub}</div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* 批次进度看板 */}
      <Card className="border-border shadow-sm">
        <CardHeader className="flex flex-row items-center justify-between px-4 py-3">
          <CardTitle className="text-sm font-semibold">批次进度看板</CardTitle>
          <div className="flex items-center gap-2">
            <Button
              variant={batchFilter === "active" ? "default" : "outline"}
              size="sm"
              className="h-7 px-2.5 text-xs"
              onClick={() => setBatchFilter("active")}
            >
              活跃批次 {activeBatches.length > 0 && `(${activeBatches.length})`}
            </Button>
            <Button
              variant={batchFilter === "all" ? "default" : "outline"}
              size="sm"
              className="h-7 px-2.5 text-xs"
              onClick={() => setBatchFilter("all")}
            >
              全部 ({batches.length})
            </Button>
          </div>
        </CardHeader>
        <CardContent className="px-4 pb-4 pt-0">
          {loading ? (
            <div className="flex h-32 items-center justify-center text-sm text-muted-foreground">
              加载中...
            </div>
          ) : displayBatches.length === 0 ? (
            <div className="flex h-32 flex-col items-center justify-center gap-2 text-muted-foreground">
              <Layers className="h-8 w-8 opacity-30" />
              <span className="text-sm">
                {batchFilter === "active" ? "暂无活跃批次" : "暂无批次数据"}
              </span>
              {batchFilter === "active" && batches.length > 0 && (
                <Button
                  variant="link"
                  size="sm"
                  className="h-auto text-xs p-0"
                  onClick={() => setBatchFilter("all")}
                >
                  查看全部批次
                </Button>
              )}
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-3 lg:grid-cols-2 xl:grid-cols-3">
              {displayBatches.map((batch) => (
                <BatchCard
                  key={batch.id}
                  batch={batch}
                  onNavigate={(path) => navigate({ to: path as Parameters<typeof navigate>[0]["to"] })}
                />
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* 趋势图（折叠） */}
      <Card className="border-border shadow-sm">
        <button
          type="button"
          className="flex w-full items-center justify-between px-4 py-3 text-left"
          onClick={() => setChartsOpen((p) => !p)}
        >
          <CardTitle className="text-sm font-semibold">趋势与分布图表</CardTitle>
          {chartsOpen ? (
            <ChevronDown className="h-4 w-4 text-muted-foreground" />
          ) : (
            <ChevronRight className="h-4 w-4 text-muted-foreground" />
          )}
        </button>
        {chartsOpen && (
          <CardContent className="px-4 pb-4 pt-0">
            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              {/* 7天趋势 */}
              <div>
                <div className="mb-2 text-xs font-medium text-muted-foreground">近 7 天任务趋势</div>
                {trend.length === 0 ? (
                  <div className="flex h-40 items-center justify-center text-xs text-muted-foreground">
                    暂无数据
                  </div>
                ) : (
                  <div className="h-40">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={trend} margin={{ top: 4, right: 8, bottom: 4, left: 0 }}>
                        <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Line type="monotone" dataKey="completed_count" stroke="#10B981" strokeWidth={2} dot={false} name="完成" />
                        <Line type="monotone" dataKey="failed_count" stroke="#ef4444" strokeWidth={2} dot={false} name="失败" />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
              {/* 档案类型分布 */}
              <div>
                <div className="mb-2 text-xs font-medium text-muted-foreground">档案类型处理量</div>
                {archiveTypeStats.length === 0 ? (
                  <div className="flex h-40 items-center justify-center text-xs text-muted-foreground">
                    暂无数据
                  </div>
                ) : (
                  <div className="h-40">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={archiveTypeStats} margin={{ top: 4, right: 8, bottom: 4, left: 0 }}>
                        <XAxis dataKey="archive_type" tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Bar dataKey="success_count" fill="#22c55e" name="成功" />
                        <Bar dataKey="failed_count" fill="#ef4444" name="失败" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
            </div>
          </CardContent>
        )}
      </Card>
    </div>
  )
}
