/**
 * 档案类型管理页面
 *
 * @module systems/data_governance/archive-type/pages/ArchiveTypeListPage
 */

import { ArrowDown, ArrowUp, Pencil, Plus, Search, Trash2 } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"
import { DataListPage } from "@/components/DataListPage/DataListPage"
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { systemApi } from "../../template/api/system-client"

/** 匹配逻辑选项 */
const MATCH_LOGIC_OPTIONS = [
  { value: "fuzzy", label: "模糊匹配（文件名包含任一关键字）" },
  { value: "exact", label: "精确匹配（文件名完全包含所有关键字）" },
]

interface ArchiveTypeItem {
  id: number
  type_code: string
  type_name: string
  category: string | null
  parent_code: string | null
  match_keywords: Record<string, unknown> | null
  exclude_keywords: Record<string, unknown> | null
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
  match_keywords: string[]
  exclude_keywords: string[]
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
  match_keywords: [],
  exclude_keywords: [],
  match_logic: "fuzzy",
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
    const matchCategory =
      categoryFilter === "all" || type.category === categoryFilter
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
    // 解析 match_keywords 为数组
    let keywordsArray: string[] = []
    if (archiveType.match_keywords) {
      if (Array.isArray(archiveType.match_keywords)) {
        keywordsArray = archiveType.match_keywords as unknown as string[]
      } else if (typeof archiveType.match_keywords === "object") {
        keywordsArray = Object.keys(archiveType.match_keywords)
      }
    }
    // 解析 exclude_keywords 为数组
    let excludeKeywordsArray: string[] = []
    if (archiveType.exclude_keywords) {
      if (Array.isArray(archiveType.exclude_keywords)) {
        excludeKeywordsArray = archiveType.exclude_keywords as unknown as string[]
      } else if (typeof archiveType.exclude_keywords === "object") {
        excludeKeywordsArray = Object.keys(archiveType.exclude_keywords)
      }
    }
    setFormData({
      type_code: archiveType.type_code,
      type_name: archiveType.type_name,
      category: archiveType.category || "",
      parent_code: archiveType.parent_code || "",
      match_keywords: keywordsArray,
      exclude_keywords: excludeKeywordsArray,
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
      // match_keywords 直接使用数组
      const keywords: Record<string, unknown> | null =
        formData.match_keywords.length > 0
          ? formData.match_keywords.reduce((acc, kw, idx) => {
              acc[kw] = idx
              return acc
            }, {} as Record<string, unknown>)
          : null

      // exclude_keywords 直接使用数组
      const excludeKw: Record<string, unknown> | null =
        formData.exclude_keywords.length > 0
          ? formData.exclude_keywords.reduce((acc, kw, idx) => {
              acc[kw] = idx
              return acc
            }, {} as Record<string, unknown>)
          : null

      const payload = {
        type_code: formData.type_code.trim(),
        type_name: formData.type_name.trim(),
        category: formData.category || null,
        parent_code: formData.parent_code || null,
        match_keywords: keywords,
        exclude_keywords: excludeKw,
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
  const adjustPriority = async (
    type: ArchiveTypeItem,
    direction: "up" | "down",
  ) => {
    const newPriority =
      direction === "up" ? type.priority + 1 : type.priority - 1
    try {
      await systemApi.updateArchiveType(type.id, { priority: newPriority })
      loadTypes()
    } catch (error) {
      console.error("调整优先级失败:", error)
      toast.error("调整失败，请重试")
    }
  }

  // 操作按钮
  const actions = (
    <Button onClick={openCreateDialog} size="sm" variant="default">
      <Plus className="h-4 w-4 mr-1" />
      新建类型
    </Button>
  )

  // 筛选区
  const filters = (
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
        <Search className="absolute left-2 top-1.5 h-3 w-3 text-muted-foreground" />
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
  )

  return (
    <DataListPage title="档案类型管理" actions={actions} filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[120px] p-3 text-xs font-bold">
                  类型编码
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  类型名称
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">分类</TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  匹配逻辑
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">关键字</TableHead>
                <TableHead className="p-3 text-xs font-bold">排除关键字</TableHead>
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
                  <TableCell
                    colSpan={9}
                    className="text-center p-8 text-muted-foreground"
                  >
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredTypes.length === 0 ? (
                <TableRow>
                  <TableCell
                    colSpan={9}
                    className="text-center p-8 text-muted-foreground"
                  >
                    {keyword || categoryFilter !== "all"
                      ? "没有找到匹配的类型"
                      : '暂无档案类型，点击"新建类型"创建第一个档案类型'}
                  </TableCell>
                </TableRow>
              ) : (
                filteredTypes.map((archiveType) => (
                  <TableRow key={archiveType.id} className="hover:bg-muted/50">
                    <TableCell className="p-3">
                      <span className="text-sm font-mono">
                        {archiveType.type_code}
                      </span>
                    </TableCell>
                    <TableCell className="p-3">
                      <span className="text-sm font-medium">
                        {archiveType.type_name}
                      </span>
                    </TableCell>
                    <TableCell className="p-3 text-xs text-muted-foreground">
                      {archiveType.category || "-"}
                    </TableCell>
                    <TableCell className="p-3">
                      <Badge
                        variant="outline"
                        className={
                          archiveType.match_logic === "exact"
                            ? "bg-green-50 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                            : "bg-blue-50 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400"
                        }
                      >
                        {archiveType.match_logic === "exact"
                          ? "精确匹配"
                          : "模糊匹配"}
                      </Badge>
                    </TableCell>
                    <TableCell className="p-3">
                      {archiveType.match_keywords ? (
                        <div className="flex flex-wrap gap-1">
                          {Object.keys(archiveType.match_keywords)
                            .slice(0, 3)
                            .map((kw) => (
                              <Badge
                                key={kw}
                                variant="outline"
                                className="text-xs"
                              >
                                {kw}
                              </Badge>
                            ))}
                          {Object.keys(archiveType.match_keywords).length > 3 && (
                            <Badge variant="outline" className="text-xs">
                              +{Object.keys(archiveType.match_keywords).length - 3}
                            </Badge>
                          )}
                        </div>
                      ) : (
                        <span className="text-xs text-muted-foreground">-</span>
                      )}
                    </TableCell>
                    <TableCell className="p-3">
                      {archiveType.exclude_keywords && Object.keys(archiveType.exclude_keywords).length > 0 ? (
                        <div className="flex flex-wrap gap-1">
                          {Object.keys(archiveType.exclude_keywords)
                            .slice(0, 2)
                            .map((kw) => (
                              <Badge
                                key={kw}
                                variant="destructive"
                                className="text-xs"
                              >
                                {kw}
                              </Badge>
                            ))}
                          {Object.keys(archiveType.exclude_keywords).length > 2 && (
                            <Badge variant="destructive" className="text-xs">
                              +{Object.keys(archiveType.exclude_keywords).length - 2}
                            </Badge>
                          )}
                        </div>
                      ) : (
                        <span className="text-xs text-muted-foreground">-</span>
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
                    <TableCell className="p-3 text-xs text-muted-foreground">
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

            {/* 匹配关键字 - 标签输入 */}
            <div className="grid grid-cols-4 items-start gap-2">
              <Label className="text-right text-xs pt-2">
                匹配关键字
              </Label>
              <div className="col-span-3 space-y-2">
                {/* 关键字标签显示 */}
                <div className="flex flex-wrap gap-1 min-h-[32px] p-2 border rounded-md bg-background">
                  {formData.match_keywords.length === 0 ? (
                    <span className="text-xs text-muted-foreground">暂无关键字</span>
                  ) : (
                    formData.match_keywords.map((kw, idx) => (
                      <Badge
                        key={idx}
                        variant="secondary"
                        className="cursor-pointer hover:bg-destructive hover:text-destructive-foreground"
                        onClick={() => {
                          setFormData({
                            ...formData,
                            match_keywords: formData.match_keywords.filter(
                              (_, i) => i !== idx,
                            ),
                          })
                        }}
                      >
                        {kw} ×
                      </Badge>
                    ))
                  )}
                </div>
                {/* 输入框 */}
                <Input
                  placeholder="输入关键字后按回车添加"
                  className="text-xs h-8"
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault()
                      const value = e.currentTarget.value.trim()
                      if (
                        value &&
                        !formData.match_keywords.includes(value)
                      ) {
                        setFormData({
                          ...formData,
                          match_keywords: [...formData.match_keywords, value],
                        })
                        e.currentTarget.value = ""
                      }
                    }
                  }}
                />
                <p className="text-xs text-muted-foreground">
                  点击关键字标签可删除
                </p>
              </div>
            </div>

            {/* 排除关键字 - 标签输入 */}
            <div className="grid grid-cols-4 items-start gap-2">
              <Label className="text-right text-xs pt-2">
                排除关键字
              </Label>
              <div className="col-span-3 space-y-2">
                {/* 排除关键字标签显示 */}
                <div className="flex flex-wrap gap-1 min-h-[32px] p-2 border rounded-md bg-background">
                  {formData.exclude_keywords.length === 0 ? (
                    <span className="text-xs text-muted-foreground">暂无排除关键字</span>
                  ) : (
                    formData.exclude_keywords.map((kw, idx) => (
                      <Badge
                        key={idx}
                        variant="secondary"
                        className="cursor-pointer hover:bg-destructive hover:text-destructive-foreground"
                        onClick={() => {
                          setFormData({
                            ...formData,
                            exclude_keywords: formData.exclude_keywords.filter(
                              (_, i) => i !== idx,
                            ),
                          })
                        }}
                      >
                        {kw} ×
                      </Badge>
                    ))
                  )}
                </div>
                {/* 输入框 */}
                <Input
                  placeholder="输入排除关键字后按回车添加"
                  className="text-xs h-8"
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault()
                      const value = e.currentTarget.value.trim()
                      if (
                        value &&
                        !formData.exclude_keywords.includes(value)
                      ) {
                        setFormData({
                          ...formData,
                          exclude_keywords: [...formData.exclude_keywords, value],
                        })
                        e.currentTarget.value = ""
                      }
                    }
                  }}
                />
                <p className="text-xs text-muted-foreground">
                  命中的文件将被排除，点击关键字标签可删除
                </p>
              </div>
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
                    priority: parseInt(e.target.value, 10) || 0,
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
                    sort_order: parseInt(e.target.value, 10) || 0,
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
              确定要删除档案类型 "
              <span className="font-medium">{deletingType?.type_name}</span>"
              吗？
            </p>
            <p className="text-xs text-muted-foreground mt-2">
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
    </DataListPage>
  )
}
