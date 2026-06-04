/**
 * 接口配置管理页面
 */

import { Loader2, Pencil, Plug, Plus, Search, Trash2 } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { DataListPage } from "@/components/DataListPage/DataListPage"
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
import {
  type InterfaceConfigResponse,
  systemApi,
} from "../../template/api/system-client"

/** 接口类型选项 */
const INTERFACE_TYPE_OPTIONS = [
  { value: "ocr", label: "OCR识别" },
  { value: "archive", label: "档案获取" },
  { value: "storage", label: "对象存储" },
]

/** 接口类型徽章映射 */
const INTERFACE_TYPE_CONFIG: Record<
  string,
  { label: string; className: string }
> = {
  ocr: {
    label: "OCR识别",
    className:
      "bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400",
  },
  archive: {
    label: "档案获取",
    className:
      "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
  },
  storage: {
    label: "对象存储",
    className:
      "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
  },
}

interface InterfaceConfigFormData {
  interface_code: string
  interface_name: string
  interface_type: string
  endpoint_url: string
  request_method: string
  auth_type: string
  timeout_seconds: string
  retry_count: string
}

const initialFormData: InterfaceConfigFormData = {
  interface_code: "",
  interface_name: "",
  interface_type: "ocr",
  endpoint_url: "",
  request_method: "POST",
  auth_type: "",
  timeout_seconds: "30",
  retry_count: "3",
}

/** 接口配置管理页面 */
export function InterfaceConfigListPage() {
  const [configs, setConfigs] = useState<InterfaceConfigResponse[]>([])
  const [loading, setLoading] = useState(true)

  // 筛选条件
  const [keyword, setKeyword] = useState("")
  const [typeFilter, setTypeFilter] = useState<string>("all")

  // 新建/编辑对话框
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingConfig, setEditingConfig] =
    useState<InterfaceConfigResponse | null>(null)
  const [formData, setFormData] =
    useState<InterfaceConfigFormData>(initialFormData)
  const [saving, setSaving] = useState(false)

  // 删除确认对话框
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingConfig, setDeletingConfig] =
    useState<InterfaceConfigResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  // 测试连接对话框
  const [testDialogOpen, setTestDialogOpen] = useState(false)
  const [testingConfig, setTestingConfig] =
    useState<InterfaceConfigResponse | null>(null)
  const [testResult, setTestResult] = useState<{
    success: boolean
    message: string
  } | null>(null)
  const [testing, setTesting] = useState(false)

  // 加载接口配置列表
  const loadConfigs = useCallback(async () => {
    setLoading(true)
    try {
      const data = await systemApi.listInterfaceConfigs({ is_active: true })
      setConfigs(data)
    } catch (error) {
      console.error("加载接口配置失败:", error)
      toast.error("加载失败，请重试")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadConfigs()
  }, [loadConfigs])

  // 过滤后的配置列表
  const filteredConfigs = configs.filter((config) => {
    const matchKeyword =
      !keyword.trim() ||
      config.interface_name.toLowerCase().includes(keyword.toLowerCase()) ||
      config.interface_code.toLowerCase().includes(keyword.toLowerCase()) ||
      config.endpoint_url.toLowerCase().includes(keyword.toLowerCase())
    const matchType =
      typeFilter === "all" || config.interface_type === typeFilter
    return matchKeyword && matchType
  })

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingConfig(null)
    setFormData(initialFormData)
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (config: InterfaceConfigResponse) => {
    setEditingConfig(config)
    setFormData({
      interface_code: config.interface_code,
      interface_name: config.interface_name,
      interface_type: config.interface_type,
      endpoint_url: config.endpoint_url,
      request_method: config.request_method,
      auth_type: config.auth_type || "",
      timeout_seconds: String(config.timeout_seconds),
      retry_count: String(config.retry_count),
    })
    setDialogOpen(true)
  }

  // 关闭对话框
  const closeDialog = () => {
    setDialogOpen(false)
    setEditingConfig(null)
    setFormData(initialFormData)
  }

  // 保存接口配置
  const handleSave = async () => {
    if (!formData.interface_code.trim()) {
      toast.error("请输入接口编码")
      return
    }
    if (!formData.interface_code.match(/^[a-z_]+$/)) {
      toast.error("接口编码只能包含小写字母和下划线")
      return
    }
    if (!formData.interface_name.trim()) {
      toast.error("请输入接口名称")
      return
    }
    if (!formData.endpoint_url.trim()) {
      toast.error("请输入接口地址")
      return
    }
    if (!formData.endpoint_url.startsWith("http")) {
      toast.error("接口地址必须以 http 或 https 开头")
      return
    }

    setSaving(true)
    try {
      const payload = {
        interface_code: formData.interface_code.trim(),
        interface_name: formData.interface_name.trim(),
        interface_type: formData.interface_type,
        endpoint_url: formData.endpoint_url.trim(),
        request_method: formData.request_method,
        auth_type: formData.auth_type.trim() || null,
        timeout_seconds: parseInt(formData.timeout_seconds, 10) || 30,
        retry_count: parseInt(formData.retry_count, 10) || 3,
      }

      if (editingConfig) {
        const updatePayload: Record<string, unknown> = {}
        if (payload.interface_name !== editingConfig.interface_name)
          updatePayload.interface_name = payload.interface_name
        if (payload.interface_type !== editingConfig.interface_type)
          updatePayload.interface_type = payload.interface_type
        if (payload.endpoint_url !== editingConfig.endpoint_url)
          updatePayload.endpoint_url = payload.endpoint_url
        if (payload.request_method !== editingConfig.request_method)
          updatePayload.request_method = payload.request_method
        if (payload.auth_type !== editingConfig.auth_type)
          updatePayload.auth_type = payload.auth_type
        if (payload.timeout_seconds !== editingConfig.timeout_seconds)
          updatePayload.timeout_seconds = payload.timeout_seconds
        if (payload.retry_count !== editingConfig.retry_count)
          updatePayload.retry_count = payload.retry_count

        await systemApi.updateInterfaceConfig(editingConfig.id, updatePayload)
        toast.success("接口配置更新成功")
      } else {
        await systemApi.createInterfaceConfig(payload)
        toast.success("接口配置创建成功")
      }

      closeDialog()
      loadConfigs()
    } catch (error: unknown) {
      console.error("保存失败:", error)
      const errorMessage = error instanceof Error ? error.message : "请重试"
      if (errorMessage.includes("400")) {
        toast.error("接口编码已存在")
      } else {
        toast.error("保存失败，请重试")
      }
    } finally {
      setSaving(false)
    }
  }

  // 打开删除确认
  const openDeleteDialog = (config: InterfaceConfigResponse) => {
    setDeletingConfig(config)
    setDeleteDialogOpen(true)
  }

  // 确认删除
  const handleDelete = async () => {
    if (!deletingConfig) return

    setDeleting(true)
    try {
      await systemApi.deleteInterfaceConfig(deletingConfig.id)
      toast.success("接口配置删除成功")
      setDeleteDialogOpen(false)
      setDeletingConfig(null)
      loadConfigs()
    } catch (error) {
      console.error("删除失败:", error)
      toast.error("删除失败，请重试")
    } finally {
      setDeleting(false)
    }
  }

  // 打开测试连接对话框
  const openTestDialog = (config: InterfaceConfigResponse) => {
    setTestingConfig(config)
    setTestResult(null)
    setTestDialogOpen(true)
  }

  // 执行测试连接
  const handleTestConnection = async () => {
    if (!testingConfig) return

    setTesting(true)
    try {
      const result = await systemApi.testInterfaceConfig(testingConfig.id)
      setTestResult(result)
    } catch (error) {
      console.error("测试连接失败:", error)
      setTestResult({ success: false, message: "测试连接失败" })
    } finally {
      setTesting(false)
    }
  }

  // 操作按钮
  const actions = (
    <Button onClick={openCreateDialog} size="sm" variant="default">
      <Plus className="h-4 w-4 mr-1" />
      新建接口
    </Button>
  )

  // 筛选区
  const filters = (
    <div className="flex items-center gap-2">
      {/* 接口类型筛选 */}
      <Select value={typeFilter} onValueChange={setTypeFilter}>
        <SelectTrigger className="w-[140px] text-xs h-7">
          <SelectValue placeholder="接口类型" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部类型</SelectItem>
          {INTERFACE_TYPE_OPTIONS.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* 关键词搜索 */}
      <div className="relative flex-1 max-w-[240px]">
        <Search className="absolute left-2 top-1.5 h-3 w-3 text-muted-foreground" />
        <Input
          placeholder="搜索名称/编码/地址..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="pl-7 text-xs h-7"
        />
      </div>

      {/* 重置按钮 */}
      {(typeFilter !== "all" || keyword) && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            setTypeFilter("all")
            setKeyword("")
          }}
          className="text-xs h-7 px-2"
        >
          重置
        </Button>
      )}
    </div>
  )

  return (
    <DataListPage title="接口配置" actions={actions} filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="p-3 text-xs font-bold">编码</TableHead>
                <TableHead className="p-3 text-xs font-bold">名称</TableHead>
                <TableHead className="p-3 text-xs font-bold">类型</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  请求方式
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  接口地址
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  超时/重试
                </TableHead>
                <TableHead className="p-3 text-xs font-bold text-right">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell
                    colSpan={7}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredConfigs.length === 0 ? (
                <TableRow>
                  <TableCell
                    colSpan={7}
                    className="text-center p-8 text-muted-foreground"
                  >
                    {keyword || typeFilter !== "all"
                      ? "没有找到匹配的接口配置"
                      : '暂无接口配置，点击"新建接口"创建第一个接口配置'}
                  </TableCell>
                </TableRow>
              ) : (
                filteredConfigs.map((config) => {
                  const typeConfig =
                    INTERFACE_TYPE_CONFIG[config.interface_type] ||
                    INTERFACE_TYPE_CONFIG.ocr
                  return (
                    <TableRow
                      key={config.id}
                      className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                      onClick={() => openEditDialog(config)}
                    >
                      <TableCell className="p-3">
                        <span className="text-sm font-mono">
                          {config.interface_code}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {config.interface_name}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <Badge
                          className={typeConfig.className}
                          variant="secondary"
                        >
                          {typeConfig.label}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-3">
                        <Badge variant="outline">{config.request_method}</Badge>
                      </TableCell>
                      <TableCell className="p-3">
                        <span
                          className="text-xs font-mono truncate max-w-[200px] block"
                          title={config.endpoint_url}
                        >
                          {config.endpoint_url}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-xs text-muted-foreground">
                          {config.timeout_seconds}s / {config.retry_count}次
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-right" onClick={(e) => e.stopPropagation()}>
                        <div className="flex items-center justify-end gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => openTestDialog(config)}
                            title="测试连接"
                          >
                            <Plug className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => openEditDialog(config)}
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 text-red-500 hover:text-red-600"
                            onClick={() => openDeleteDialog(config)}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  )
                })
              )}
            </TableBody>
          </Table>
        </Card>
      </div>

      {/* 新建/编辑对话框 */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>
              {editingConfig ? "编辑接口配置" : "新建接口配置"}
            </DialogTitle>
          </DialogHeader>

          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            {/* 接口编码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="interface_code" className="text-right text-xs">
                接口编码 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="interface_code"
                value={formData.interface_code}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    interface_code: e.target.value.toLowerCase(),
                  })
                }
                placeholder="如: ocr_ollama_v1"
                className="col-span-3 text-xs h-8"
                disabled={!!editingConfig}
              />
            </div>

            {/* 接口名称 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="interface_name" className="text-right text-xs">
                接口名称 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="interface_name"
                value={formData.interface_name}
                onChange={(e) =>
                  setFormData({ ...formData, interface_name: e.target.value })
                }
                placeholder="如: Ollama OCR 接口"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 接口类型 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="interface_type" className="text-right text-xs">
                接口类型
              </Label>
              <Select
                value={formData.interface_type}
                onValueChange={(v) =>
                  setFormData({ ...formData, interface_type: v })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {INTERFACE_TYPE_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 接口地址 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="endpoint_url" className="text-right text-xs">
                接口地址 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="endpoint_url"
                value={formData.endpoint_url}
                onChange={(e) =>
                  setFormData({ ...formData, endpoint_url: e.target.value })
                }
                placeholder="如: http://localhost:11434/api/generate"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 请求方式 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="request_method" className="text-right text-xs">
                请求方式
              </Label>
              <Select
                value={formData.request_method}
                onValueChange={(v) =>
                  setFormData({ ...formData, request_method: v })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="GET">GET</SelectItem>
                  <SelectItem value="POST">POST</SelectItem>
                  <SelectItem value="PUT">PUT</SelectItem>
                  <SelectItem value="DELETE">DELETE</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* 认证类型 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="auth_type" className="text-right text-xs">
                认证方式
              </Label>
              <Select
                value={formData.auth_type || "none"}
                onValueChange={(v) =>
                  setFormData({ ...formData, auth_type: v === "none" ? "" : v })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">无</SelectItem>
                  <SelectItem value="bearer">Bearer Token</SelectItem>
                  <SelectItem value="api_key">API Key</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* 超时时间 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="timeout_seconds" className="text-right text-xs">
                超时时间
              </Label>
              <Input
                id="timeout_seconds"
                type="number"
                value={formData.timeout_seconds}
                onChange={(e) =>
                  setFormData({ ...formData, timeout_seconds: e.target.value })
                }
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 重试次数 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="retry_count" className="text-right text-xs">
                重试次数
              </Label>
              <Input
                id="retry_count"
                type="number"
                value={formData.retry_count}
                onChange={(e) =>
                  setFormData({ ...formData, retry_count: e.target.value })
                }
                className="col-span-3 text-xs h-8"
              />
            </div>
          </div>

          <DialogFooter>
            <Button
              variant="outline"
              onClick={closeDialog}
              className="text-xs h-8"
            >
              取消
            </Button>
            <Button
              onClick={handleSave}
              disabled={saving}
              className="text-xs h-8"
            >
              {saving ? "保存中..." : "保存"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* 删除确认对话框 */}
      <Dialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
        <DialogContent className="sm:max-w-[400px]">
          <DialogHeader>
            <DialogTitle>确认删除</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <p className="text-sm">
              确定要删除接口 "
              <span className="font-medium">
                {deletingConfig?.interface_name}
              </span>
              " 吗？
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              删除后该接口配置将无法使用。
            </p>
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setDeleteDialogOpen(false)}
              className="text-xs h-8"
            >
              取消
            </Button>
            <Button
              variant="destructive"
              onClick={handleDelete}
              disabled={deleting}
              className="text-xs h-8"
            >
              {deleting ? "删除中..." : "删除"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* 测试连接对话框 */}
      <Dialog open={testDialogOpen} onOpenChange={setTestDialogOpen}>
        <DialogContent className="sm:max-w-[400px]">
          <DialogHeader>
            <DialogTitle>测试接口连接</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <p className="text-sm">
              测试接口 "
              <span className="font-medium">
                {testingConfig?.interface_name}
              </span>
              " 的连接...
            </p>
            <p className="text-xs text-muted-foreground mt-1">
              {testingConfig?.endpoint_url}
            </p>
            {testResult && (
              <div
                className={`mt-4 p-3 rounded-md ${
                  testResult.success
                    ? "bg-green-50 text-green-700 border border-green-200"
                    : "bg-red-50 text-red-700 border border-red-200"
                }`}
              >
                <p className="text-sm font-medium">
                  {testResult.success ? "连接成功" : "连接失败"}
                </p>
                <p className="text-xs mt-1">{testResult.message}</p>
              </div>
            )}
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setTestDialogOpen(false)}
              className="text-xs h-8"
            >
              关闭
            </Button>
            <Button
              onClick={handleTestConnection}
              disabled={testing}
              className="text-xs h-8"
            >
              {testing && <Loader2 className="h-3 w-3 mr-1 animate-spin" />}
              {testing ? "测试中..." : "测试连接"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </DataListPage>
  )
}
