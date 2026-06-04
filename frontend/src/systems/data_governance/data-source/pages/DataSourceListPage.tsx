/**
 * 数据源配置管理页面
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
  type DataSourceResponse,
  systemApi,
} from "../../template/api/system-client"

/** 数据库类型选项 */
const DB_TYPE_OPTIONS = [
  { value: "oracle", label: "Oracle" },
  { value: "sqlserver", label: "SQL Server" },
  { value: "postgresql", label: "PostgreSQL" },
  { value: "mysql", label: "MySQL" },
]

/** 数据库类型徽章映射 */
const DB_TYPE_CONFIG: Record<string, { label: string; className: string }> = {
  oracle: {
    label: "Oracle",
    className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
  },
  sqlserver: {
    label: "SQL Server",
    className:
      "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
  },
  postgresql: {
    label: "PostgreSQL",
    className:
      "bg-indigo-100 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-400",
  },
  mysql: {
    label: "MySQL",
    className:
      "bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400",
  },
}

interface DataSourceFormData {
  name: string
  db_type: string
  host: string
  port: string
  database_name: string
  username: string
  password_enc: string
  schema_name: string
  connection_url: string
  is_public: boolean
}

const initialFormData: DataSourceFormData = {
  name: "",
  db_type: "postgresql",
  host: "localhost",
  port: "",
  database_name: "",
  username: "",
  password_enc: "",
  schema_name: "",
  connection_url: "",
  is_public: true,
}

/** 数据源管理页面 */
export function DataSourceListPage() {
  const [dataSources, setDataSources] = useState<DataSourceResponse[]>([])
  const [loading, setLoading] = useState(true)

  // 筛选条件
  const [keyword, setKeyword] = useState("")
  const [dbTypeFilter, setDbTypeFilter] = useState<string>("all")

  // 新建/编辑对话框
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingSource, setEditingSource] = useState<DataSourceResponse | null>(
    null,
  )
  const [formData, setFormData] = useState<DataSourceFormData>(initialFormData)
  const [saving, setSaving] = useState(false)

  // 删除确认对话框
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingSource, setDeletingSource] =
    useState<DataSourceResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  // 测试连接对话框
  const [testDialogOpen, setTestDialogOpen] = useState(false)
  const [testingSource, setTestingSource] = useState<DataSourceResponse | null>(
    null,
  )
  const [testResult, setTestResult] = useState<{
    success: boolean
    message: string
  } | null>(null)
  const [testing, setTesting] = useState(false)

  // 获取默认端口
  const getDefaultPort = (dbType: string): string => {
    switch (dbType) {
      case "oracle":
        return "1521"
      case "sqlserver":
        return "1433"
      case "postgresql":
        return "5432"
      case "mysql":
        return "3306"
      default:
        return ""
    }
  }

  // 加载数据源列表
  const loadDataSources = useCallback(async () => {
    setLoading(true)
    try {
      const data = await systemApi.listDataSources({ is_active: true })
      setDataSources(data)
    } catch (error) {
      console.error("加载数据源失败:", error)
      toast.error("加载失败，请重试")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadDataSources()
  }, [loadDataSources])

  // 过滤后的数据源列表
  const filteredSources = dataSources.filter((source) => {
    const matchKeyword =
      !keyword.trim() ||
      source.name.toLowerCase().includes(keyword.toLowerCase()) ||
      source.host.toLowerCase().includes(keyword.toLowerCase())
    const matchDbType =
      dbTypeFilter === "all" || source.db_type === dbTypeFilter
    return matchKeyword && matchDbType
  })

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingSource(null)
    setFormData({
      ...initialFormData,
      port: getDefaultPort(initialFormData.db_type),
    })
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (source: DataSourceResponse) => {
    setEditingSource(source)
    setFormData({
      name: source.name,
      db_type: source.db_type,
      host: source.host,
      port: String(source.port),
      database_name: source.database_name,
      username: source.username,
      password_enc: "",
      schema_name: source.schema_name || "",
      connection_url: "",
      is_public: source.is_public,
    })
    setDialogOpen(true)
  }

  // 关闭对话框
  const closeDialog = () => {
    setDialogOpen(false)
    setEditingSource(null)
    setFormData(initialFormData)
  }

  // 保存数据源
  const handleSave = async () => {
    if (!formData.name.trim()) {
      toast.error("请输入数据源名称")
      return
    }
    if (!formData.host.trim()) {
      toast.error("请输入主机地址")
      return
    }
    if (!formData.port.trim()) {
      toast.error("请输入端口")
      return
    }
    if (!formData.database_name.trim()) {
      toast.error("请输入数据库名")
      return
    }

    setSaving(true)
    try {
      const payload = {
        name: formData.name.trim(),
        db_type: formData.db_type,
        host: formData.host.trim(),
        port: parseInt(formData.port, 10),
        database_name: formData.database_name.trim(),
        username: formData.username.trim(),
        password_enc: formData.password_enc || undefined,
        schema_name: formData.schema_name.trim() || null,
        connection_url: formData.connection_url.trim() || null,
        is_public: formData.is_public,
      }

      if (editingSource) {
        // 只传递需要更新的字段
        const updatePayload: Record<string, unknown> = {}
        if (formData.name.trim() !== editingSource.name)
          updatePayload.name = formData.name.trim()
        if (formData.db_type !== editingSource.db_type)
          updatePayload.db_type = formData.db_type
        if (formData.host.trim() !== editingSource.host)
          updatePayload.host = formData.host.trim()
        if (parseInt(formData.port, 10) !== editingSource.port)
          updatePayload.port = parseInt(formData.port, 10)
        if (formData.database_name.trim() !== editingSource.database_name)
          updatePayload.database_name = formData.database_name.trim()
        if (formData.username.trim() !== editingSource.username)
          updatePayload.username = formData.username.trim()
        if (formData.password_enc)
          updatePayload.password_enc = formData.password_enc
        if (formData.schema_name.trim() !== (editingSource.schema_name || ""))
          updatePayload.schema_name = formData.schema_name.trim() || null
        if (formData.connection_url.trim())
          updatePayload.connection_url = formData.connection_url.trim()
        if (formData.is_public !== editingSource.is_public)
          updatePayload.is_public = formData.is_public

        await systemApi.updateDataSource(editingSource.id, updatePayload)
        toast.success("数据源更新成功")
      } else {
        await systemApi.createDataSource(payload)
        toast.success("数据源创建成功")
      }

      closeDialog()
      loadDataSources()
    } catch (error) {
      console.error("保存失败:", error)
      toast.error("保存失败，请重试")
    } finally {
      setSaving(false)
    }
  }

  // 打开删除确认
  const openDeleteDialog = (source: DataSourceResponse) => {
    setDeletingSource(source)
    setDeleteDialogOpen(true)
  }

  // 确认删除
  const handleDelete = async () => {
    if (!deletingSource) return

    setDeleting(true)
    try {
      await systemApi.deleteDataSource(deletingSource.id)
      toast.success("数据源删除成功")
      setDeleteDialogOpen(false)
      setDeletingSource(null)
      loadDataSources()
    } catch (error) {
      console.error("删除失败:", error)
      toast.error("删除失败，请重试")
    } finally {
      setDeleting(false)
    }
  }

  // 打开测试连接对话框
  const openTestDialog = (source: DataSourceResponse) => {
    setTestingSource(source)
    setTestResult(null)
    setTestDialogOpen(true)
  }

  // 执行测试连接
  const handleTestConnection = async () => {
    if (!testingSource) return

    setTesting(true)
    try {
      const result = await systemApi.testDataSource(testingSource.id)
      setTestResult(result)
      loadDataSources() // 刷新状态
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
      新建数据源
    </Button>
  )

  // 筛选区
  const filters = (
    <div className="flex items-center gap-2">
      {/* 数据库类型筛选 */}
      <Select value={dbTypeFilter} onValueChange={setDbTypeFilter}>
        <SelectTrigger className="w-[140px] text-xs h-7">
          <SelectValue placeholder="数据库类型" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部类型</SelectItem>
          {DB_TYPE_OPTIONS.map((opt) => (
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
          placeholder="搜索名称/主机..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="pl-7 text-xs h-7"
        />
      </div>

      {/* 重置按钮 */}
      {(dbTypeFilter !== "all" || keyword) && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            setDbTypeFilter("all")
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
    <DataListPage title="数据源配置" actions={actions} filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="p-3 text-xs font-bold">名称</TableHead>
                <TableHead className="p-3 text-xs font-bold">类型</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  主机:端口
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">数据库</TableHead>
                <TableHead className="p-3 text-xs font-bold">Schema</TableHead>
                <TableHead className="p-3 text-xs font-bold">公开</TableHead>
                <TableHead className="p-3 text-xs font-bold">状态</TableHead>
                <TableHead className="p-3 text-xs font-bold text-right">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell
                    colSpan={8}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredSources.length === 0 ? (
                <TableRow>
                  <TableCell
                    colSpan={8}
                    className="text-center p-8 text-muted-foreground"
                  >
                    {keyword || dbTypeFilter !== "all"
                      ? "没有找到匹配的数据源"
                      : '暂无数据源，点击"新建数据源"创建第一个数据源'}
                  </TableCell>
                </TableRow>
              ) : (
                filteredSources.map((source) => {
                  const dbConfig =
                    DB_TYPE_CONFIG[source.db_type] || DB_TYPE_CONFIG.postgresql
                  return (
                    <TableRow
                      key={source.id}
                      className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                      onClick={() => openEditDialog(source)}
                    >
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {source.name}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <Badge
                          className={dbConfig.className}
                          variant="secondary"
                        >
                          {dbConfig.label}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm font-mono">
                          {source.host}:{source.port}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm">{source.database_name}</span>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-xs text-muted-foreground">
                          {source.schema_name || "-"}
                        </span>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {source.is_public ? "是" : "否"}
                      </TableCell>
                      <TableCell className="p-3">
                        {source.last_test_status ? (
                          <Badge
                            variant="outline"
                            className={
                              source.last_test_status === "SUCCESS"
                                ? "border-green-500 text-green-600"
                                : "border-red-500 text-red-600"
                            }
                          >
                            {source.last_test_status === "SUCCESS"
                              ? "已连接"
                              : "失败"}
                          </Badge>
                        ) : (
                          <span className="text-xs text-muted-foreground">
                            未测试
                          </span>
                        )}
                      </TableCell>
                      <TableCell className="p-3 text-right" onClick={(e) => e.stopPropagation()}>
                        <div className="flex items-center justify-end gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => openTestDialog(source)}
                            title="测试连接"
                          >
                            <Plug className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => openEditDialog(source)}
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 text-red-500 hover:text-red-600"
                            onClick={() => openDeleteDialog(source)}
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
              {editingSource ? "编辑数据源" : "新建数据源"}
            </DialogTitle>
          </DialogHeader>

          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            {/* 数据源名称 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="name" className="text-right text-xs">
                名称 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) =>
                  setFormData({ ...formData, name: e.target.value })
                }
                placeholder="如: 海淀区Oracle数据源"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 数据库类型 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="db_type" className="text-right text-xs">
                数据库类型
              </Label>
              <Select
                value={formData.db_type}
                onValueChange={(v) => {
                  setFormData({
                    ...formData,
                    db_type: v,
                    port: getDefaultPort(v),
                  })
                }}
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {DB_TYPE_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 主机地址 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="host" className="text-right text-xs">
                主机地址 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="host"
                value={formData.host}
                onChange={(e) =>
                  setFormData({ ...formData, host: e.target.value })
                }
                placeholder="如: 192.168.1.100"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 端口 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="port" className="text-right text-xs">
                端口 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="port"
                value={formData.port}
                onChange={(e) =>
                  setFormData({ ...formData, port: e.target.value })
                }
                placeholder="如: 5432"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 数据库名 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="database_name" className="text-right text-xs">
                数据库名 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="database_name"
                value={formData.database_name}
                onChange={(e) =>
                  setFormData({ ...formData, database_name: e.target.value })
                }
                placeholder="如: bdc_archive"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* Schema */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="schema_name" className="text-right text-xs">
                Schema
              </Label>
              <Input
                id="schema_name"
                value={formData.schema_name}
                onChange={(e) =>
                  setFormData({ ...formData, schema_name: e.target.value })
                }
                placeholder="如: public"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 用户名 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="username" className="text-right text-xs">
                用户名
              </Label>
              <Input
                id="username"
                value={formData.username}
                onChange={(e) =>
                  setFormData({ ...formData, username: e.target.value })
                }
                placeholder="数据库用户名"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 密码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="password_enc" className="text-right text-xs">
                密码
              </Label>
              <Input
                id="password_enc"
                type="password"
                value={formData.password_enc}
                onChange={(e) =>
                  setFormData({ ...formData, password_enc: e.target.value })
                }
                placeholder={editingSource ? "输入新密码以更新" : "数据库密码"}
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 完整连接URL */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="connection_url" className="text-right text-xs">
                连接URL
              </Label>
              <Input
                id="connection_url"
                value={formData.connection_url}
                onChange={(e) =>
                  setFormData({ ...formData, connection_url: e.target.value })
                }
                placeholder="完整连接URL（可选）"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 是否公开 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label className="text-right text-xs">公开</Label>
              <div className="col-span-3 flex items-center gap-2">
                <Select
                  value={formData.is_public ? "true" : "false"}
                  onValueChange={(v) =>
                    setFormData({ ...formData, is_public: v === "true" })
                  }
                >
                  <SelectTrigger className="text-xs h-8 w-[120px]">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="true">是（全局共享）</SelectItem>
                    <SelectItem value="false">否（私有）</SelectItem>
                  </SelectContent>
                </Select>
                <span className="text-xs text-muted-foreground">
                  公开后所有区县可用
                </span>
              </div>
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
              确定要删除数据源 "
              <span className="font-medium">{deletingSource?.name}</span>" 吗？
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              删除后该数据源将无法使用。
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
            <DialogTitle>测试连接</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <p className="text-sm">
              测试数据源 "
              <span className="font-medium">{testingSource?.name}</span>"
              的连接...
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
