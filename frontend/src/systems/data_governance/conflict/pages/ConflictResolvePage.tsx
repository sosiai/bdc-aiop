/**
 * 冲突解决页面
 *
 * @module systems/data_governance/conflict/pages/ConflictResolvePage
 */

import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { ocrApi } from "../../template/api/ocr-client"
import { Check, Search } from "lucide-react"

interface ConflictItem {
  id: number
  subtask_id: number
  field_name: string
  conflict_values: Array<{
    value: string
    source: string
    confidence?: number
  }>
  resolved_value: string | null
  resolution: string | null
  created_at: string
  updated_at: string | null
}

interface ValidationInfo {
  id: number
  template_id: number
  status: string
  progress: number
}

/**
 * 冲突解决页面
 */
export function ConflictResolvePage() {
  const [conflicts, setConflicts] = useState<ConflictItem[]>([])
  const [loading, setLoading] = useState(true)
  const [validation, setValidation] = useState<ValidationInfo | null>(null)

  // 筛选
  const [keyword, setKeyword] = useState("")
  const [resolvedFilter, setResolvedFilter] = useState<"all" | "pending" | "resolved">("pending")

  // 解决对话框
  const [resolveDialogOpen, setResolveDialogOpen] = useState(false)
  const [selectedConflict, setSelectedConflict] = useState<ConflictItem | null>(null)
  const [selectedValue, setSelectedValue] = useState("")
  const [customValue, setCustomValue] = useState("")
  const [saving, setSaving] = useState(false)

  // 验证ID（从URL参数或props获取，这里用固定值或props）
  const validationId = "1" // TODO: 从路由参数获取

  // 加载冲突列表
  const loadConflicts = useCallback(async () => {
    setLoading(true)
    try {
      const response = await ocrApi.listValidationConflicts(validationId, {
        page: 1,
        page_size: 100,
      })
      if (response.success) {
        setConflicts(response.data as unknown as ConflictItem[])
      }
    } catch (error) {
      console.error("加载冲突列表失败:", error)
      toast.error("加载失败，请重试")
    } finally {
      setLoading(false)
    }
  }, [validationId])

  // 加载验证信息
  const loadValidation = useCallback(async () => {
    try {
      const response = await ocrApi.getValidation(validationId)
      setValidation(response as unknown as ValidationInfo)
    } catch (error) {
      console.error("加载验证信息失败:", error)
    }
  }, [validationId])

  useEffect(() => {
    loadConflicts()
    loadValidation()
  }, [loadConflicts, loadValidation])

  // 过滤后的冲突列表
  const filteredConflicts = conflicts.filter((conflict) => {
    const matchKeyword =
      !keyword.trim() ||
      conflict.field_name.toLowerCase().includes(keyword.toLowerCase())
    const matchResolved =
      resolvedFilter === "all" ||
      (resolvedFilter === "pending" && !conflict.resolved_value) ||
      (resolvedFilter === "resolved" && conflict.resolved_value)
    return matchKeyword && matchResolved
  })

  // 打开解决对话框
  const openResolveDialog = (conflict: ConflictItem) => {
    setSelectedConflict(conflict)
    setSelectedValue(conflict.conflict_values[0]?.value || "")
    setCustomValue("")
    setResolveDialogOpen(true)
  }

  // 解决冲突
  const handleResolve = async () => {
    if (!selectedConflict) return

    const resolvedValue = selectedValue === "__custom__" ? customValue : selectedValue
    if (!resolvedValue.trim()) {
      toast.error("请选择或输入解决值")
      return
    }

    setSaving(true)
    try {
      await ocrApi.resolveConflict(validationId, String(selectedConflict.id), {
        resolved_value: resolvedValue,
        resolution: "manual",
      })
      toast.success("冲突已解决")
      setResolveDialogOpen(false)
      loadConflicts()
    } catch (error) {
      console.error("解决冲突失败:", error)
      toast.error("解决失败，请重试")
    } finally {
      setSaving(false)
    }
  }

  // 批量解决所有冲突（自动选择第一个）
  const handleAutoResolveAll = async () => {
    const pendingConflicts = conflicts.filter((c) => !c.resolved_value)
    if (pendingConflicts.length === 0) {
      toast.error("没有待解决的冲突")
      return
    }

    setSaving(true)
    try {
      const updates = pendingConflicts.map((conflict) => ({
        conflict_id: conflict.id,
        resolved_value: conflict.conflict_values[0]?.value || "",
        resolution: "auto" as const,
      }))

      await ocrApi.batchResolveConflicts(validationId, { conflicts: updates })
      toast.success(`已自动解决 ${pendingConflicts.length} 个冲突`)
      loadConflicts()
    } catch (error) {
      console.error("批量解决冲突失败:", error)
      toast.error("批量解决失败，请重试")
    } finally {
      setSaving(false)
    }
  }

  const pendingCount = conflicts.filter((c) => !c.resolved_value).length
  const resolvedCount = conflicts.filter((c) => c.resolved_value).length

  return (
    <div className="flex flex-col h-full bg-slate-50 dark:bg-slate-900">
      {/* 页面标题 */}
      <header className="h-12 bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-400 dark:text-slate-500 font-bold">
            业务治理
          </span>
          <span className="text-slate-300 dark:text-slate-600">/</span>
          <span className="text-slate-900 dark:text-slate-100 font-black">
            冲突解决
          </span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500">
            待解决: <span className="font-bold text-orange-500">{pendingCount}</span> |
            已解决: <span className="font-bold text-green-500">{resolvedCount}</span>
          </span>
          {pendingCount > 0 && (
            <Button
              onClick={handleAutoResolveAll}
              disabled={saving}
              size="sm"
              variant="outline"
            >
              <Check className="h-4 w-4 mr-1" />
              自动解决全部
            </Button>
          )}
        </div>
      </header>

      {/* 筛选区域 */}
      <div className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 py-[15px]">
        <div className="flex items-center gap-2">
          {/* 解决状态筛选 */}
          <div className="flex items-center gap-1">
            <Button
              size="sm"
              variant={resolvedFilter === "all" ? "default" : "outline"}
              onClick={() => setResolvedFilter("all")}
              className="text-xs h-7"
            >
              全部 ({conflicts.length})
            </Button>
            <Button
              size="sm"
              variant={resolvedFilter === "pending" ? "default" : "outline"}
              onClick={() => setResolvedFilter("pending")}
              className="text-xs h-7"
            >
              待解决 ({pendingCount})
            </Button>
            <Button
              size="sm"
              variant={resolvedFilter === "resolved" ? "default" : "outline"}
              onClick={() => setResolvedFilter("resolved")}
              className="text-xs h-7"
            >
              已解决 ({resolvedCount})
            </Button>
          </div>

          {/* 关键词搜索 */}
          <div className="relative flex-1 max-w-[240px]">
            <Search className="absolute left-2 top-1.5 h-3 w-3 text-slate-400" />
            <Input
              placeholder="搜索字段名称..."
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              className="pl-7 text-xs h-7"
            />
          </div>
        </div>
      </div>

      {/* 主内容区 */}
      <div className="flex-1 p-[15px] overflow-auto">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                <TableHead className="w-[150px] p-3 text-xs font-bold">
                  字段名称
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  冲突值
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  来源
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  置信度
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">状态</TableHead>
                <TableHead className="p-3 text-xs font-bold text-right">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={6} className="text-center p-8 text-slate-500">
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredConflicts.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="text-center p-8 text-slate-500">
                    {keyword || resolvedFilter !== "all"
                      ? "没有找到匹配的冲突记录"
                      : "暂无冲突记录，所有识别结果一致"}
                  </TableCell>
                </TableRow>
              ) : (
                filteredConflicts.map((conflict) => (
                  <TableRow
                    key={conflict.id}
                    className="hover:bg-slate-50 dark:hover:bg-slate-700/50"
                  >
                    <TableCell className="p-3">
                      <span className="text-sm font-medium text-slate-800 dark:text-slate-100">
                        {conflict.field_name}
                      </span>
                    </TableCell>
                    <TableCell className="p-3">
                      <div className="flex flex-wrap gap-1">
                        {conflict.conflict_values.map((cv, idx) => (
                          <Badge
                            key={idx}
                            variant={conflict.resolved_value === cv.value ? "default" : "outline"}
                            className={
                              conflict.resolved_value === cv.value
                                ? "bg-green-500"
                                : "text-xs"
                            }
                          >
                            {cv.value}
                          </Badge>
                        ))}
                      </div>
                    </TableCell>
                    <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                      {conflict.conflict_values.map((cv) => cv.source).join(", ") || "-"}
                    </TableCell>
                    <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                      {conflict.conflict_values[0]?.confidence
                        ? `${(conflict.conflict_values[0].confidence * 100).toFixed(1)}%`
                        : "-"}
                    </TableCell>
                    <TableCell className="p-3">
                      {conflict.resolved_value ? (
                        <Badge className="bg-green-100 text-green-700 border-green-200">
                          已解决
                        </Badge>
                      ) : (
                        <Badge className="bg-orange-100 text-orange-700 border-orange-200">
                          待解决
                        </Badge>
                      )}
                    </TableCell>
                    <TableCell className="p-3 text-right">
                      {!conflict.resolved_value && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => openResolveDialog(conflict)}
                          className="text-xs h-7"
                        >
                          解决
                        </Button>
                      )}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </Card>
      </div>

      {/* 解决冲突对话框 */}
      <Dialog open={resolveDialogOpen} onOpenChange={setResolveDialogOpen}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>解决字段冲突 - {selectedConflict?.field_name}</DialogTitle>
          </DialogHeader>

          <div className="py-4 space-y-4">
            <div>
              <Label className="text-xs font-bold mb-2 block">选择最终值</Label>
              <div className="space-y-2">
                {selectedConflict?.conflict_values.map((cv, idx) => (
                  <div
                    key={idx}
                    className={`flex items-center gap-2 p-2 border rounded cursor-pointer ${
                      selectedValue === cv.value
                        ? "border-primary bg-primary/5"
                        : "border-slate-200 dark:border-slate-700"
                    }`}
                    onClick={() => setSelectedValue(cv.value)}
                  >
                    <input
                      type="radio"
                      checked={selectedValue === cv.value}
                      onChange={() => setSelectedValue(cv.value)}
                      className="accent-primary"
                    />
                    <div className="flex-1">
                      <div className="text-sm font-medium">{cv.value}</div>
                      <div className="text-xs text-slate-500">
                        来源: {cv.source}
                        {cv.confidence && ` | 置信度: ${(cv.confidence * 100).toFixed(1)}%`}
                      </div>
                    </div>
                  </div>
                ))}
                <div
                  className={`flex items-center gap-2 p-2 border rounded cursor-pointer ${
                    selectedValue === "__custom__"
                      ? "border-primary bg-primary/5"
                      : "border-slate-200 dark:border-slate-700"
                  }`}
                  onClick={() => setSelectedValue("__custom__")}
                >
                  <input
                    type="radio"
                    checked={selectedValue === "__custom__"}
                    onChange={() => setSelectedValue("__custom__")}
                    className="accent-primary"
                  />
                  <div className="flex-1">
                    <div className="text-sm">自定义值</div>
                  </div>
                </div>
              </div>
            </div>

            {selectedValue === "__custom__" && (
              <div>
                <Label htmlFor="custom_value" className="text-xs">
                  输入自定义值
                </Label>
                <Input
                  id="custom_value"
                  value={customValue}
                  onChange={(e) => setCustomValue(e.target.value)}
                  placeholder="输入解决值"
                  className="mt-1 text-xs h-8"
                />
              </div>
            )}
          </div>

          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setResolveDialogOpen(false)}
              className="text-xs h-8"
            >
              取消
            </Button>
            <Button
              onClick={handleResolve}
              disabled={saving || !selectedValue || (selectedValue === "__custom__" && !customValue.trim())}
              className="text-xs h-8"
            >
              {saving ? "保存中..." : "确认解决"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}