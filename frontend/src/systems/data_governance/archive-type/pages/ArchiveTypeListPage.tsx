/**
 * 档案类型管理页面
 *
 * @module systems/data_governance/archive-type/pages/ArchiveTypeListPage
 */

import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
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
import { Textarea } from "@/components/ui/textarea"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { systemApi } from "../../template/api/system-client"
import { ArrowDown, ArrowUp, Pencil, Plus, Search, Trash2 } from "lucide-react"

/** 匹配逻辑选项 */
const MATCH_LOGIC_OPTIONS = [
  { value: "any", label: "匹配任意关键字" },
  { value: "all", label: "匹配所有关键字" },
]

interface ArchiveTypeItem {
  id: number
  type_code: string
  type_name: string
  category: string | null
  parent_code: string | null
  match_keywords: Record<string, unknown> | null
  match_logic: string
  priority: number
  is_public: boolean
  division_id: number | null
  sort_order: number
}

interface ArchiveTypeFormData {
  type_code: string
  type_name: string
  category: string
  parent_code: string
  match_keywords: string
  match_logic: string
  priority: number
  is_public: boolean
  sort_order: number
}

const initialFormData: ArchiveTypeFormData = {
  type_code: "",
  type_name: "",
  category: "",
  parent_code: "",
  match_keywords: "",
  match_logic: "any",
  priority: 0,
  is_public: true,
  sort_order: 0,
}

/**
 * 档案类型管理页面
 */
export function ArchiveTypeListPage() {
  const [types, setTypes] = useState<ArchiveTypeItem[]>([])
  const [loading, setLoading] = useState(true)

  // 筛选条件
  const [keyword, setKeyword] = useState("")
  const [categoryFilter, setCategoryFilter] = useState<string>("all")

  // 新建/编辑对话框
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingType, setEditingType] = useState<ArchiveTypeItem | null>(null)
  const [formData, setFormData] = useState<ArchiveTypeFormData>(initialFormData)
  const [saving, setSaving] = useState(false)

  // 删除确认对话框
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingType, setDeletingType] = useState<ArchiveTypeItem | null>(null)
  const [deleting, setDeleting] = useState(false)

  // 加载档案类型列表
  const loadTypes = useCallback(async () => {
    setLoading(true)
    try {
      const data = await systemApi.listArchiveTypes({ is_active: true })
      setTypes(data)
    } catch (error) {
      console.error("加载档案类型失败:", error)
      toast.error("加载失败，请重试")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadTypes()
  }, [loadTypes])

  // 过滤后的列表
  const filteredTypes = types.filter((type) => {
    const matchKeyword =
      !keyword.trim() ||
      type.type_name.toLowerCase().includes(keyword.toLowerCase()) ||
      type.type_code.toLowerCase().includes(keyword.toLowerCase())
    const matchCategory = categoryFilter === "all" || type.category === categoryFilter
    return matchKeyword && matchCategory
  })

  // 获取所有分类
  const categories = [...new Set(types.map((t) => t.category).filter(Boolean))]

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingType(null)
    setFormData(initialFormData)
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (archiveType: ArchiveTypeItem) => {
    setEditingType(archiveType)
    setFormData({
      type_code: archiveType.type_code,
      type_name: archiveType.type_name,
      category: archiveType.category || "",
      parent_code: archiveType.parent_code || "",
      match_keywords: archiveType.match_keywords
        ? JSON.stringify(archiveType.match_keywords, null, 2)
        : "",
      match_logic: archiveType.match_logic,
      priority: archiveType.priority,
      is_public: archiveType.is_public,
      sort_order: archiveType.sort_order,
    })
    setDialogOpen(true)
  }

  // 关闭对话框
  const closeDialog = () => {
    setDialogOpen(false)
    setEditingType(null)
    setFormData(initialFormData)
  }

  // 保存档案类型
  const handleSave = async () => {
    // 表单验证
    if (!formData.type_code.trim()) {
      toast.error("请输入类型编码")
      return
    }
    if (!formData.type_name.trim()) {
      toast.error("请输入类型名称")
      return
    }

    setSaving(true)
    try {
      let keywords: Record<string, unknown> | null = null
      if (formData.match_keywords.trim()) {
        try {
          keywords = JSON.parse(formData.match_keywords)
        } catch {
          toast.error("匹配关键字格式错误，请输入有效的 JSON")
          setSaving(false)
          return
        }
      }

      const payload = {
        type_code: formData.type_code.trim(),
        type_name: formData.type_name.trim(),
        category: formData.category || null,
        parent_code: formData.parent_code || null,
        match_keywords: keywords,
        match_logic: formData.match_logic,
        priority: formData.priority,
        is_public: formData.is_public,
        sort_order: formData.sort_order,
      }

      if (editingType) {
        await systemApi.updateArchiveType(editingType.id, payload)
        toast.success("档案类型更新成功")
      } else {
        await systemApi.createArchiveType(payload)
        toast.success("档案类型创建成功")
      }

      closeDialog()
      loadTypes()
    } catch (error) {
      console.error("保存失败:", error)
      toast.error("保存失败，请重试")
    } finally {
      setSaving(false)
    }
  }

  // 打开删除确认
  const openDeleteDialog = (archiveType: ArchiveTypeItem) => {
    setDeletingType(archiveType)
    setDeleteDialogOpen(true)
  }

  // 确认删除
  const handleDelete = async () => {
    if (!deletingType) return

    setDeleting(true)
    try {
      await systemApi.deleteArchiveType(deletingType.id)
      toast.success("档案类型删除成功")
      setDeleteDialogOpen(false)
      setDeletingType(null)
      loadTypes()
    } catch (error) {
      console.error("删除失败:", error)
      toast.error("删除失败，请重试")
    } finally {
      setDeleting(false)
    }
  }

  // 调整优先级
  const adjustPriority = async (type: ArchiveTypeItem, direction: "up" | "down") => {
    const newPriority = direction === "up" ? type.priority + 1 : type.priority - 1
    try {
      await systemApi.updateArchiveType(type.id, { priority: newPriority })
      loadTypes()
    } catch (error) {
      console.error("调整优先级失败:", error)
      toast.error("调整失败，请重试")
    }
  }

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
            档案类型管理
          </span>
        </div>
        <Button onClick={openCreateDialog} size="sm" variant="default">
          <Plus className="h-4 w-4 mr-1" />
          新建类型
        </Button>
      </header>

      {/* 筛选区域 */}
      <div className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 px-4 py-[15px]">
        <div className="flex items-center gap-2">
          {/* 分类筛选 */}
          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger className="w-[160px] text-xs h-7">
              <SelectValue placeholder="分类" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">全部分类</SelectItem>
              {categories.map((cat) => (
                <SelectItem key={cat} value={cat!}>
                  {cat}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {/* 关键词搜索 */}
          <div className="relative flex-1 max-w-[240px]">
            <Search className="absolute left-2 top-1.5 h-3 w-3 text-slate-400" />
            <Input
              placeholder="搜索类型名称/编码..."
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              className="pl-7 text-xs h-7"
            />
          </div>

          {/* 重置按钮 */}
          {(categoryFilter !== "all" || keyword) && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                setCategoryFilter("all")
                setKeyword("")
              }}
              className="text-xs h-7 px-2"
            >
              重置
            </Button>
          )}
        </div>
      </div>

      {/* 主内容区 */}
      <div className="flex-1 p-[15px] overflow-auto">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50 dark:bg-slate-700/50">
                <TableHead className="w-[120px] p-3 text-xs font-bold">
                  类型编码
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  类型名称
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">分类</TableHead>
                <TableHead className="p-3 text-xs font-bold">匹配逻辑</TableHead>
                <TableHead className="p-3 text-xs font-bold">关键字</TableHead>
                <TableHead className="p-3 text-xs font-bold w-[100px]">
                  优先级
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">公开</TableHead>
                <TableHead className="p-3 text-xs font-bold text-right">
                  操作
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={8} className="text-center p-8 text-slate-500">
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredTypes.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="text-center p-8 text-slate-500">
                    {keyword || categoryFilter !== "all"
                      ? "没有找到匹配的类型"
                      : "暂无档案类型，点击\"新建类型\"创建第一个档案类型"}
                  </TableCell>
                </TableRow>
              ) : (
                filteredTypes.map((archiveType) => (
                  <TableRow
                    key={archiveType.id}
                    className="hover:bg-slate-50 dark:hover:bg-slate-700/50"
                  >
                    <TableCell className="p-3">
                      <span className="text-sm font-mono text-slate-700 dark:text-slate-200">
                        {archiveType.type_code}
                      </span>
                    </TableCell>
                    <TableCell className="p-3">
                      <span className="text-sm font-medium text-slate-800 dark:text-slate-100">
                        {archiveType.type_name}
                      </span>
                    </TableCell>
                    <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                      {archiveType.category || "-"}
                    </TableCell>
                    <TableCell className="p-3">
                      <Badge
                        variant="outline"
                        className={
                          archiveType.match_logic === "all"
                            ? "bg-green-50 text-green-700 border-green-200"
                            : "bg-blue-50 text-blue-700 border-blue-200"
                        }
                      >
                        {archiveType.match_logic === "all" ? "全部匹配" : "任意匹配"}
                      </Badge>
                    </TableCell>
                    <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                      {archiveType.match_keywords ? (
                        <span className="text-green-600">
                          {Object.keys(archiveType.match_keywords).length} 个
                        </span>
                      ) : (
                        "-"
                      )}
                    </TableCell>
                    <TableCell className="p-3">
                      <div className="flex items-center gap-1">
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-5 w-5"
                          onClick={() => adjustPriority(archiveType, "up")}
                        >
                          <ArrowUp className="h-2.5 w-2.5" />
                        </Button>
                        <span className="text-xs font-mono w-6 text-center">
                          {archiveType.priority}
                        </span>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-5 w-5"
                          onClick={() => adjustPriority(archiveType, "down")}
                        >
                          <ArrowDown className="h-2.5 w-2.5" />
                        </Button>
                      </div>
                    </TableCell>
                    <TableCell className="p-3 text-xs text-slate-600 dark:text-slate-300">
                      {archiveType.is_public ? "是" : "否"}
                    </TableCell>
                    <TableCell className="p-3 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-7 w-7"
                          onClick={() => openEditDialog(archiveType)}
                        >
                          <Pencil className="h-3.5 w-3.5" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-7 w-7 text-red-500 hover:text-red-600"
                          onClick={() => openDeleteDialog(archiveType)}
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </Card>
      </div>

      {/* 新建/编辑对话框 */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-[550px]">
          <DialogHeader>
            <DialogTitle>
              {editingType ? "编辑档案类型" : "新建档案类型"}
            </DialogTitle>
          </DialogHeader>

          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            {/* 类型编码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="type_code" className="text-right text-xs">
                类型编码 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="type_code"
                value={formData.type_code}
                onChange={(e) =>
                  setFormData({ ...formData, type_code: e.target.value })
                }
                placeholder="如: MAINTENANCE_CONTRACT"
                className="col-span-3 text-xs h-8"
                disabled={!!editingType}
              />
            </div>

            {/* 类型名称 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="type_name" className="text-right text-xs">
                类型名称 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="type_name"
                value={formData.type_name}
                onChange={(e) =>
                  setFormData({ ...formData, type_name: e.target.value })
                }
                placeholder="如: 买卖合同"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 分类 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="category" className="text-right text-xs">
                分类
              </Label>
              <Input
                id="category"
                value={formData.category}
                onChange={(e) =>
                  setFormData({ ...formData, category: e.target.value })
                }
                placeholder="如: 合同类"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 父级编码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="parent_code" className="text-right text-xs">
                父级编码
              </Label>
              <Input
                id="parent_code"
                value={formData.parent_code}
                onChange={(e) =>
                  setFormData({ ...formData, parent_code: e.target.value })
                }
                placeholder="父级类型编码（可选）"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 匹配逻辑 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="match_logic" className="text-right text-xs">
                匹配逻辑
              </Label>
              <Select
                value={formData.match_logic}
                onValueChange={(v) =>
                  setFormData({ ...formData, match_logic: v })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {MATCH_LOGIC_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 匹配关键字 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="match_keywords" className="text-right text-xs">
                匹配关键字
              </Label>
              <Textarea
                id="match_keywords"
                value={formData.match_keywords}
                onChange={(e) =>
                  setFormData({ ...formData, match_keywords: e.target.value })
                }
                placeholder={'["合同", "买卖", "契约"]'}
                className="col-span-3 text-xs h-20"
              />
            </div>

            {/* 优先级 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="priority" className="text-right text-xs">
                优先级
              </Label>
              <Input
                id="priority"
                type="number"
                value={formData.priority}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    priority: parseInt(e.target.value) || 0,
                  })
                }
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 排序号 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="sort_order" className="text-right text-xs">
                排序号
              </Label>
              <Input
                id="sort_order"
                type="number"
                value={formData.sort_order}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    sort_order: parseInt(e.target.value) || 0,
                  })
                }
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 是否公开 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="is_public" className="text-right text-xs">
                公开类型
              </Label>
              <div className="col-span-3 flex items-center">
                <Checkbox
                  id="is_public"
                  checked={formData.is_public}
                  onCheckedChange={(v) =>
                    setFormData({ ...formData, is_public: v === true })
                  }
                />
              </div>
            </div>
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={closeDialog} className="text-xs h-8">
              取消
            </Button>
            <Button onClick={handleSave} disabled={saving} className="text-xs h-8">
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
            <p className="text-sm text-slate-600 dark:text-slate-300">
              确定要删除档案类型 "
              <span className="font-medium text-slate-900 dark:text-slate-100">
                {deletingType?.type_name}
              </span>
              " 吗？
            </p>
            <p className="text-xs text-slate-400 mt-2">
              删除后该类型将无法使用，但不会影响已使用该类型的档案数据。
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
    </div>
  )
}