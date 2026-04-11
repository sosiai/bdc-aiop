/**
 * 审计日志页面
 */

import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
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

interface AuditLog {
  id: number
  user_id: number | null
  division_id: number | null
  operation: string
  resource_type: string
  resource_id: number | null
  request_url: string | null
  request_method: string | null
  response_status: number | null
  error_message: string | null
  ip_address: string | null
  duration_ms: number | null
  created_at: string | null
}

const OPERATION_COLORS: Record<string, string> = {
  CREATE: "bg-green-100 text-green-700",
  UPDATE: "bg-blue-100 text-blue-700",
  DELETE: "bg-red-100 text-red-700",
  QUERY: "bg-slate-100 text-slate-700",
  OTHER: "bg-slate-100 text-slate-700",
}

function getOperationColor(op: string): string {
  return OPERATION_COLORS[op.toUpperCase()] || OPERATION_COLORS.OTHER
}

const API_BASE = "/api/v1/dg"

async function fetchAuditLogs(params: {
  page?: number
  page_size?: number
  user_id?: number
  operation?: string
  resource_type?: string
  start_date?: string
  end_date?: string
}): Promise<{
  data: AuditLog[]
  total: number
  page: number
  page_size: number
  total_pages: number
}> {
  const searchParams = new URLSearchParams()
  if (params.page) searchParams.set("page", String(params.page))
  if (params.page_size) searchParams.set("page_size", String(params.page_size))
  if (params.user_id) searchParams.set("user_id", String(params.user_id))
  if (params.operation) searchParams.set("operation", params.operation)
  if (params.resource_type) searchParams.set("resource_type", params.resource_type)
  if (params.start_date) searchParams.set("start_date", params.start_date)
  if (params.end_date) searchParams.set("end_date", params.end_date)

  const response = await fetch(`${API_BASE}/audit-logs?${searchParams.toString()}`, {
    headers: {
      Authorization: `Bearer ${localStorage.getItem("access_token") || ""}`,
    },
  })
  if (!response.ok) throw new Error("获取审计日志失败")
  return response.json()
}

export function AuditLogListPage() {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)

  // 筛选条件
  const [operation, setOperation] = useState<string>("")
  const [resourceType, setResourceType] = useState<string>("")
  const [startDate, setStartDate] = useState<string>("")
  const [endDate, setEndDate] = useState<string>("")

  const loadLogs = useCallback(
    async (pageNum = 1) => {
      setLoading(true)
      try {
        const result = await fetchAuditLogs({
          page: pageNum,
          page_size: 20,
          operation: operation || undefined,
          resource_type: resourceType || undefined,
          start_date: startDate || undefined,
          end_date: endDate || undefined,
        })
        setLogs(result.data)
        setTotal(result.total)
        setPage(result.page)
        setTotalPages(result.total_pages)
      } catch (error) {
        console.error("加载审计日志失败:", error)
        toast.error("加载审计日志失败")
      } finally {
        setLoading(false)
      }
    },
    [operation, resourceType, startDate, endDate],
  )

  useEffect(() => {
    loadLogs(1)
  }, [loadLogs])

  const handleReset = () => {
    setOperation("")
    setResourceType("")
    setStartDate("")
    setEndDate("")
  }

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* 页面标题 */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight">操作审计日志</h1>
        <p className="text-muted-foreground">查看系统中所有操作记录，包括创建、更新、删除等操作</p>
      </div>

      {/* 筛选区 */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-wrap items-center gap-4">
            <Select
              value={operation || "all"}
              onValueChange={(v) => setOperation(v === "all" ? "" : v)}
            >
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="操作类型" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">全部操作</SelectItem>
                <SelectItem value="CREATE">创建</SelectItem>
                <SelectItem value="UPDATE">更新</SelectItem>
                <SelectItem value="DELETE">删除</SelectItem>
                <SelectItem value="QUERY">查询</SelectItem>
              </SelectContent>
            </Select>

            <Input
              type="date"
              placeholder="开始日期"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-[160px]"
            />

            <Input
              type="date"
              placeholder="结束日期"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-[160px]"
            />

            <Button variant="default" onClick={() => loadLogs(1)}>
              查询
            </Button>

            {(operation || startDate || endDate) && (
              <Button variant="ghost" onClick={handleReset}>
                重置
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* 日志列表 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">
            审计日志列表
            <Badge variant="secondary" className="ml-2">
              共 {total} 条
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[80px]">日志ID</TableHead>
                <TableHead>操作类型</TableHead>
                <TableHead>资源类型</TableHead>
                <TableHead>资源ID</TableHead>
                <TableHead>请求方法</TableHead>
                <TableHead>状态码</TableHead>
                <TableHead>耗时</TableHead>
                <TableHead>IP地址</TableHead>
                <TableHead>操作时间</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={9} className="text-center p-8">
                    加载中...
                  </TableCell>
                </TableRow>
              ) : logs.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={9} className="text-center p-8 text-muted-foreground">
                    暂无审计日志
                  </TableCell>
                </TableRow>
              ) : (
                logs.map((log) => (
                  <TableRow key={log.id}>
                    <TableCell className="font-mono text-xs">{log.id}</TableCell>
                    <TableCell>
                      <Badge className={getOperationColor(log.operation)}>
                        {log.operation}
                      </Badge>
                    </TableCell>
                    <TableCell>{log.resource_type}</TableCell>
                    <TableCell className="font-mono text-xs">
                      {log.resource_id ?? "-"}
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">{log.request_method ?? "-"}</Badge>
                    </TableCell>
                    <TableCell>
                      {log.response_status ? (
                        <Badge
                          variant={log.response_status >= 400 ? "destructive" : "outline"}
                        >
                          {log.response_status}
                        </Badge>
                      ) : (
                        "-"
                      )}
                    </TableCell>
                    <TableCell>
                      {log.duration_ms != null ? `${log.duration_ms}ms` : "-"}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {log.ip_address ?? "-"}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {log.created_at
                        ? new Date(log.created_at).toLocaleString()
                        : "-"}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>

          {/* 分页 */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-4">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => loadLogs(page - 1)}
              >
                上一页
              </Button>
              <span className="text-sm text-muted-foreground">
                第 {page} / {totalPages} 页，共 {total} 条
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => loadLogs(page + 1)}
              >
                下一页
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
