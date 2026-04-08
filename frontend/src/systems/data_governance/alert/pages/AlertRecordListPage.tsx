/**
 * 预警记录页面
 */

import { CheckCircle2, RefreshCw } from "lucide-react"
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
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

import { ALERT_TYPES, type AlertRecord, alertApi } from "../api/client"

export function AlertRecordListPage() {
  const [records, setRecords] = useState<AlertRecord[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<{
    is_resolved?: boolean
    alert_type?: string
  }>({})

  // 加载预警记录
  const loadRecords = useCallback(async () => {
    setLoading(true)
    try {
      const response = await alertApi.listRecords({
        ...filter,
        page,
        page_size: pageSize,
      })
      setRecords(response.data)
      setTotal(response.total)
    } catch (error) {
      console.error("加载预警记录失败:", error)
    } finally {
      setLoading(false)
    }
  }, [filter, page, pageSize])

  useEffect(() => {
    loadRecords()
  }, [loadRecords])

  // 解决预警
  const handleResolve = async (id: number) => {
    try {
      await alertApi.resolveRecord(id)
      loadRecords()
    } catch (error) {
      console.error("解决预警失败:", error)
    }
  }

  // 获取预警类型标签
  const getAlertTypeLabel = (type: string) => {
    return ALERT_TYPES.find((t) => t.value === type)?.label || type
  }

  // 格式化日期
  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "-"
    return new Date(dateStr).toLocaleString("zh-CN")
  }

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">预警记录</h1>
          <p className="text-muted-foreground">查看和处理系统预警信息</p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={loadRecords}
          disabled={loading}
        >
          <RefreshCw
            className={`h-4 w-4 mr-1 ${loading ? "animate-spin" : ""}`}
          />
          刷新
        </Button>
      </div>

      {/* 筛选器 */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <div className="w-[200px]">
              <Select
                value={
                  filter.is_resolved === undefined
                    ? "all"
                    : filter.is_resolved
                      ? "resolved"
                      : "pending"
                }
                onValueChange={(value) => {
                  if (value === "all") {
                    setFilter({})
                  } else if (value === "resolved") {
                    setFilter({ ...filter, is_resolved: true })
                  } else {
                    setFilter({ ...filter, is_resolved: false })
                  }
                  setPage(1)
                }}
              >
                <SelectTrigger>
                  <SelectValue placeholder="筛选状态" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">全部</SelectItem>
                  <SelectItem value="pending">待处理</SelectItem>
                  <SelectItem value="resolved">已解决</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="w-[200px]">
              <Select
                value={filter.alert_type || "all"}
                onValueChange={(value) => {
                  if (value === "all") {
                    const { alert_type, ...rest } = filter
                    setFilter(rest)
                  } else {
                    setFilter({ ...filter, alert_type: value })
                  }
                  setPage(1)
                }}
              >
                <SelectTrigger>
                  <SelectValue placeholder="筛选类型" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">全部类型</SelectItem>
                  {ALERT_TYPES.map((type) => (
                    <SelectItem key={type.value} value={type.value}>
                      {type.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* 记录列表 */}
      <Card>
        <CardHeader>
          <CardTitle>预警列表</CardTitle>
          <CardDescription>共 {total} 条预警记录</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="text-muted-foreground">加载中...</div>
            </div>
          ) : records.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-8 text-muted-foreground">
              <CheckCircle2 className="h-8 w-8 mb-2 text-green-500" />
              <p>暂无预警记录</p>
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>预警类型</TableHead>
                    <TableHead>触发值</TableHead>
                    <TableHead>阈值</TableHead>
                    <TableHead>预警消息</TableHead>
                    <TableHead>状态</TableHead>
                    <TableHead>触发时间</TableHead>
                    <TableHead>操作</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {records.map((record) => (
                    <TableRow key={record.id}>
                      <TableCell>
                        <Badge variant="outline">
                          {getAlertTypeLabel(record.alert_type)}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        {record.alert_type === "SUCCESS_RATE"
                          ? `${(record.trigger_value * 100).toFixed(1)}%`
                          : record.trigger_value}
                      </TableCell>
                      <TableCell>
                        {record.alert_type === "SUCCESS_RATE"
                          ? `${(record.threshold_value * 100).toFixed(1)}%`
                          : record.threshold_value}
                      </TableCell>
                      <TableCell className="max-w-[300px] truncate">
                        {record.message}
                      </TableCell>
                      <TableCell>
                        <span
                          className={`px-2 py-1 rounded text-xs ${
                            record.is_resolved
                              ? "bg-green-100 text-green-800"
                              : "bg-red-100 text-red-800"
                          }`}
                        >
                          {record.is_resolved ? "已解决" : "待处理"}
                        </span>
                      </TableCell>
                      <TableCell className="text-sm text-muted-foreground">
                        {formatDate(record.created_at)}
                      </TableCell>
                      <TableCell>
                        {!record.is_resolved && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleResolve(record.id)}
                          >
                            标记已解决
                          </Button>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {/* 分页 */}
              {totalPages > 1 && (
                <div className="flex items-center justify-between mt-4">
                  <div className="text-sm text-muted-foreground">
                    第 {page} 页，共 {totalPages} 页
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setPage((p) => Math.max(1, p - 1))}
                      disabled={page <= 1}
                    >
                      上一页
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() =>
                        setPage((p) => Math.min(totalPages, p + 1))
                      }
                      disabled={page >= totalPages}
                    >
                      下一页
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
