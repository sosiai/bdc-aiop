/**
 * 业务字段管理页面
 *
 * @module systems/data_governance/field/pages/BusinessFieldListPage
 */

import { Pencil, Plus, Search, Trash2 } from "lucide-react"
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
import { Textarea } from "@/components/ui/textarea"
import { systemApi } from "../../template/api/system-client"

/** 字段类型选项 */
const FIELD_TYPE_OPTIONS = [
  { value: "text", label: "文本" },
  { value: "number", label: "数字" },
  { value: "date", label: "日期" },
  { value: "enum", label: "枚举" },
  { value: "boolean", label: "布尔" },
]

/** 验证规则预设 */
const VALIDATION_PRESETS = [
  { value: "none", label: "不使用验证" },
  {
    value: "date",
    label: "日期格式",
    pattern: "^\\d{4}-\\d{2}-\\d{2}$",
    example: "2024-01-10",
  },
  {
    value: "datetime",
    label: "日期时间格式",
    pattern: "^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2}$",
    example: "2024-01-10 10:30:00",
  },
  {
    value: "phone",
    label: "手机号",
    pattern: "^1[3-9]\\d{9}$",
    example: "13812345678",
  },
  {
    value: "tel",
    label: "固定电话",
    pattern: "^\\d{3,4}-\\d{7,8}$",
    example: "010-12345678",
  },
  {
    value: "email",
    label: "邮箱",
    pattern: "^\\w+([.-]?\\w+)*@\\w+([.-]?\\w+)*(\\.\\w{2,})+$",
    example: "user@example.com",
  },
  {
    value: "id_card",
    label: "身份证",
    pattern: "^\\d{17}[\\dXx]$",
    example: "11010119900101123X",
  },
  {
    value: "bank_card",
    label: "银行卡号",
    pattern: "^\\d{16,19}$",
    example: "6222021234567890123",
  },
  {
    value: "price",
    label: "价格/金额",
    pattern: "^\\d+(\\.\\d{1,2})?$",
    example: "123.45",
  },
  {
    value: "area",
    label: "面积",
    pattern: "^\\d+(\\.\\d{1,2})?$",
    example: "89.5",
  },
  { value: "custom", label: "自定义正则" },
]

/** 字段类型徽章映射 */
const FIELD_TYPE_CONFIG: Record<string, { label: string; className: string }> =
  {
    text: {
      label: "文本",
      className:
        "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
    },
    number: {
      label: "数字",
      className:
        "bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400",
    },
    date: {
      label: "日期",
      className:
        "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400",
    },
    enum: {
      label: "枚举",
      className:
        "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
    },
    boolean: {
      label: "布尔",
      className: "bg-muted text-muted-foreground",
    },
  }

const FIELD_CATEGORY_OPTIONS = [
  { value: "房屋", label: "房屋" },
  { value: "土地", label: "土地" },
  { value: "权利人", label: "权利人" },
  { value: "权证及业务", label: "权证及业务" },
]

const FIELD_CATEGORY_CONFIG: Record<string, string> = {
  房屋: "bg-cyan-100 text-cyan-800 dark:bg-cyan-900/30 dark:text-cyan-300",
  土地: "bg-lime-100 text-lime-800 dark:bg-lime-900/30 dark:text-lime-300",
  权利人:
    "bg-violet-100 text-violet-800 dark:bg-violet-900/30 dark:text-violet-300",
  权证及业务:
    "bg-amber-100 text-amber-800 dark:bg-amber-900/30 dark:text-amber-300",
}

interface BusinessFieldItem {
  id: number
  field_code: string
  field_name: string
  field_type: string
  field_category: string | null
  description: string | null
  validation_rule: string | null
  example_value: string | null
  is_enum: boolean
  enum_values: Record<string, unknown> | null
  enum_description: string | null
  is_public: boolean
  division_id: number | null
  sort_order: number
}

interface FieldFormData {
  field_code: string
  field_name: string
  field_type: string
  field_category: string
  description: string
  validation_rule: string
  example_value: string
  is_enum: boolean
  enum_values: string
  enum_description: string
  is_public: boolean
  sort_order: number
}

const initialFormData: FieldFormData = {
  field_code: "",
  field_name: "",
  field_type: "text",
  field_category: "",
  description: "",
  validation_rule: "",
  example_value: "",
  is_enum: false,
  enum_values: "",
  enum_description: "",
  is_public: true,
  sort_order: 0,
}

/**
 * 业务字段管理页面
 */
export function BusinessFieldListPage() {
  const [fields, setFields] = useState<BusinessFieldItem[]>([])
  const [loading, setLoading] = useState(true)

  // 筛选条件
  const [keyword, setKeyword] = useState("")
  const [typeFilter, setTypeFilter] = useState<string>("all")
  const [categoryFilter, setCategoryFilter] = useState<string>("all")
  const [publicFilter, setPublicFilter] = useState<string>("all")
  const [classifying, setClassifying] = useState(false)

  // 新建/编辑对话框
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingField, setEditingField] = useState<BusinessFieldItem | null>(
    null,
  )
  const [formData, setFormData] = useState<FieldFormData>(initialFormData)
  const [saving, setSaving] = useState(false)

  // 删除确认对话框
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deletingField, setDeletingField] = useState<BusinessFieldItem | null>(
    null,
  )
  const [deleting, setDeleting] = useState(false)

  // 加载字段列表
  const loadFields = useCallback(async () => {
    setLoading(true)
    try {
      const data = await systemApi.listBusinessFields({ is_active: true })
      setFields(data)
    } catch (error) {
      console.error("加载业务字段失败:", error)
      toast.error("加载失败，请重试")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadFields()
  }, [loadFields])

  // 过滤后的字段列表
  const filteredFields = fields.filter((field) => {
    const matchKeyword =
      !keyword.trim() ||
      field.field_name.toLowerCase().includes(keyword.toLowerCase()) ||
      field.field_code.toLowerCase().includes(keyword.toLowerCase())
    const matchType = typeFilter === "all" || field.field_type === typeFilter
    const matchCategory =
      categoryFilter === "all" || field.field_category === categoryFilter
    const matchPublic =
      publicFilter === "all" ||
      (publicFilter === "public" && field.is_public) ||
      (publicFilter === "private" && !field.is_public)
    return matchKeyword && matchType && matchCategory && matchPublic
  })

  const inferFieldCategory = (field: BusinessFieldItem): string => {
    const text =
      `${field.field_name} ${field.field_code} ${field.description ?? ""}`.toLowerCase()

    const houseKeywords = [
      "房屋",
      "建筑",
      "楼栋",
      "坐落",
      "幢",
      "室",
      "建筑面积",
      "套内",
    ]
    const parcelKeywords = [
      "土地",
      "宗地",
      "地号",
      "地块",
      "使用权",
      "土地面积",
    ]
    const obligeeKeywords = [
      "权利人",
      "所有权人",
      "义务人",
      "姓名",
      "身份证",
      "证件",
      "电话",
      "联系",
    ]
    const certificateBizKeywords = [
      "权证",
      "证号",
      "不动产权证",
      "登记",
      "业务",
      "受理",
      "登簿",
      "领证",
      "日期",
      "时间",
    ]

    if (houseKeywords.some((keyword) => text.includes(keyword))) return "房屋"
    if (parcelKeywords.some((keyword) => text.includes(keyword))) return "土地"
    if (obligeeKeywords.some((keyword) => text.includes(keyword)))
      return "权利人"
    if (certificateBizKeywords.some((keyword) => text.includes(keyword)))
      return "权证及业务"
    return "权证及业务"
  }

  const handleAutoClassify = async () => {
    if (!fields.length) return
    setClassifying(true)
    try {
      const updates = fields
        .map((field) => ({
          field,
          category: inferFieldCategory(field),
        }))
        .filter(({ field, category }) => field.field_category !== category)

      if (!updates.length) {
        toast.success("业务字段分类已是最新")
        return
      }

      for (const { field, category } of updates) {
        await systemApi.updateBusinessField(field.id, {
          field_code: field.field_code,
          field_name: field.field_name,
          field_type: field.field_type,
          field_category: category,
          description: field.description,
          validation_rule: field.validation_rule,
          example_value: field.example_value,
          is_enum: field.is_enum,
          enum_values: field.enum_values,
          enum_description: field.enum_description,
          is_public: field.is_public,
          sort_order: field.sort_order,
        })
      }

      toast.success(`自动分类完成，更新 ${updates.length} 个字段`)
      await loadFields()
    } catch (error) {
      console.error("自动分类失败:", error)
      toast.error("自动分类失败，请重试")
    } finally {
      setClassifying(false)
    }
  }

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingField(null)
    setFormData(initialFormData)
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (field: BusinessFieldItem) => {
    setEditingField(field)
    setFormData({
      field_code: field.field_code,
      field_name: field.field_name,
      field_type: field.field_type,
      field_category: field.field_category || "",
      description: field.description || "",
      validation_rule: field.validation_rule || "",
      example_value: field.example_value || "",
      is_enum: field.is_enum,
      enum_values: Array.isArray(field.enum_values)
        ? field.enum_values.join("\n")
        : "",
      enum_description: field.enum_description || "",
      is_public: field.is_public,
      sort_order: field.sort_order,
    })
    setDialogOpen(true)
  }

  // 关闭对话框
  const closeDialog = () => {
    setDialogOpen(false)
    setEditingField(null)
    setFormData(initialFormData)
  }

  // 保存字段
  const handleSave = async () => {
    // 表单验证
    if (!formData.field_code.trim()) {
      toast.error("请输入字段编码")
      return
    }
    if (!formData.field_name.trim()) {
      toast.error("请输入字段名称")
      return
    }

    setSaving(true)
    try {
      const payload = {
        field_code: formData.field_code.trim(),
        field_name: formData.field_name.trim(),
        field_type: formData.field_type,
        field_category: formData.field_category || null,
        description: formData.description || null,
        validation_rule: formData.validation_rule || null,
        example_value: formData.example_value || null,
        is_enum: formData.is_enum,
        enum_values:
          formData.is_enum && formData.enum_values
            ? formData.enum_values
                .split("\n")
                .map((v) => v.trim())
                .filter(Boolean)
                .reduce<Record<string, unknown>>((acc, v, i) => {
                  acc[v] = i
                  return acc
                }, {})
            : null,
        enum_description: formData.is_enum ? formData.enum_description : null,
        is_public: formData.is_public,
        sort_order: formData.sort_order,
      }

      if (editingField) {
        await systemApi.updateBusinessField(editingField.id, payload)
        toast.success("字段更新成功")
      } else {
        await systemApi.createBusinessField(payload)
        toast.success("字段创建成功")
      }

      closeDialog()
      loadFields()
    } catch (error) {
      console.error("保存失败:", error)
      toast.error("保存失败，请重试")
    } finally {
      setSaving(false)
    }
  }

  // 打开删除确认
  const openDeleteDialog = (field: BusinessFieldItem) => {
    setDeletingField(field)
    setDeleteDialogOpen(true)
  }

  // 确认删除
  const handleDelete = async () => {
    if (!deletingField) return

    setDeleting(true)
    try {
      await systemApi.deleteBusinessField(deletingField.id)
      toast.success("字段删除成功")
      setDeleteDialogOpen(false)
      setDeletingField(null)
      loadFields()
    } catch (error) {
      console.error("删除失败:", error)
      toast.error("删除失败，请重试")
    } finally {
      setDeleting(false)
    }
  }

  // 筛选区
  const filters = (
    <div className="flex items-center gap-2">
      {/* 公开属性筛选 */}
      <Select value={publicFilter} onValueChange={setPublicFilter}>
        <SelectTrigger className="w-[120px] text-xs h-7">
          <SelectValue placeholder="公开属性" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部属性</SelectItem>
          <SelectItem value="public">公开</SelectItem>
          <SelectItem value="private">私有</SelectItem>
        </SelectContent>
      </Select>

      {/* 字段类型筛选 */}
      <Select value={typeFilter} onValueChange={setTypeFilter}>
        <SelectTrigger className="w-[140px] text-xs h-7">
          <SelectValue placeholder="字段类型" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部类型</SelectItem>
          {FIELD_TYPE_OPTIONS.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* 字段分类筛选 */}
      <Select value={categoryFilter} onValueChange={setCategoryFilter}>
        <SelectTrigger className="w-[140px] text-xs h-7">
          <SelectValue placeholder="字段分类" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">全部分类</SelectItem>
          {FIELD_CATEGORY_OPTIONS.map((opt) => (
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
          placeholder="搜索字段名称/编码..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="pl-7 text-xs h-7"
        />
      </div>

      {/* 重置按钮 */}
      {(publicFilter !== "all" ||
        typeFilter !== "all" ||
        categoryFilter !== "all" ||
        keyword) && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            setPublicFilter("all")
            setTypeFilter("all")
            setCategoryFilter("all")
            setKeyword("")
          }}
          className="text-xs h-7 px-2"
        >
          重置
        </Button>
      )}

      <Button
        onClick={handleAutoClassify}
        size="sm"
        variant="outline"
        disabled={classifying || loading || fields.length === 0}
        className="text-xs h-7 px-2"
      >
        {classifying ? "分类中..." : "自动分类"}
      </Button>

      {/* 新建字段按钮 */}
      <Button onClick={openCreateDialog} size="sm" variant="default">
        <Plus className="h-4 w-4 mr-1" />
        新建字段
      </Button>
    </div>
  )

  return (
    <DataListPage title="业务字段管理" filters={filters}>
      <div className="p-[15px]">
        <Card className="overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[150px] p-3 text-xs font-bold">
                  字段编码
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">
                  字段名称
                </TableHead>
                <TableHead className="p-3 text-xs font-bold">类型</TableHead>
                <TableHead className="p-3 text-xs font-bold">分类</TableHead>
                <TableHead className="p-3 text-xs font-bold">枚举值</TableHead>
                <TableHead className="p-3 text-xs font-bold">公开</TableHead>
                <TableHead className="p-3 text-xs font-bold">排序</TableHead>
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
              ) : filteredFields.length === 0 ? (
                <TableRow>
                  <TableCell
                    colSpan={8}
                    className="text-center p-8 text-muted-foreground"
                  >
                    {keyword || typeFilter !== "all"
                      ? "没有找到匹配的字段"
                      : '暂无字段，点击"新建字段"创建第一个业务字段'}
                  </TableCell>
                </TableRow>
              ) : (
                filteredFields.map((field) => {
                  const typeConfig =
                    FIELD_TYPE_CONFIG[field.field_type] ||
                    FIELD_TYPE_CONFIG.text
                  return (
                    <TableRow
                      key={field.id}
                      className="hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                    >
                      <TableCell className="p-3">
                        <span className="text-sm font-mono">
                          {field.field_code}
                        </span>
                      </TableCell>
                      <TableCell className="p-3">
                        <span className="text-sm font-medium">
                          {field.field_name}
                        </span>
                        {field.description && (
                          <p className="text-xs text-muted-foreground mt-0.5 truncate max-w-[200px]">
                            {field.description}
                          </p>
                        )}
                      </TableCell>
                      <TableCell className="p-3">
                        <Badge
                          className={typeConfig.className}
                          variant="secondary"
                        >
                          {typeConfig.label}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {field.field_category ? (
                          <Badge
                            variant="secondary"
                            className={
                              FIELD_CATEGORY_CONFIG[field.field_category] ||
                              "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                            }
                          >
                            {field.field_category}
                          </Badge>
                        ) : (
                          "-"
                        )}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {field.is_enum && field.enum_values ? (
                          <span className="text-green-600 dark:text-green-400">
                            {Object.keys(field.enum_values).length} 个值
                          </span>
                        ) : (
                          "-"
                        )}
                      </TableCell>
                      <TableCell className="p-3">
                        {field.is_public ? (
                          <Badge
                            variant="outline"
                            className="border-green-500 text-green-600 text-xs"
                          >
                            公开
                          </Badge>
                        ) : (
                          <Badge
                            variant="outline"
                            className="border-slate-400 text-slate-500 text-xs"
                          >
                            私有
                          </Badge>
                        )}
                      </TableCell>
                      <TableCell className="p-3 text-xs text-muted-foreground">
                        {field.sort_order}
                      </TableCell>
                      <TableCell className="p-3 text-right">
                        <div className="flex items-center justify-end gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7"
                            onClick={() => openEditDialog(field)}
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 text-red-500 hover:text-red-600"
                            onClick={() => openDeleteDialog(field)}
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
            <DialogTitle>{editingField ? "编辑字段" : "新建字段"}</DialogTitle>
          </DialogHeader>

          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            {/* 字段编码 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="field_code" className="text-right text-xs">
                字段编码 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="field_code"
                value={formData.field_code}
                onChange={(e) =>
                  setFormData({ ...formData, field_code: e.target.value })
                }
                placeholder="如: registration_date"
                className="col-span-3 text-xs h-8"
                disabled={!!editingField}
              />
            </div>

            {/* 字段名称 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="field_name" className="text-right text-xs">
                字段名称 <span className="text-red-500">*</span>
              </Label>
              <Input
                id="field_name"
                value={formData.field_name}
                onChange={(e) =>
                  setFormData({ ...formData, field_name: e.target.value })
                }
                placeholder="如: 登记时间"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 字段类型 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="field_type" className="text-right text-xs">
                字段类型
              </Label>
              <Select
                value={formData.field_type}
                onValueChange={(v) =>
                  setFormData({ ...formData, field_type: v })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {FIELD_TYPE_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 字段分类 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="field_category" className="text-right text-xs">
                字段分类
              </Label>
              <Select
                value={formData.field_category || "none"}
                onValueChange={(v) =>
                  setFormData({
                    ...formData,
                    field_category: v === "none" ? "" : v,
                  })
                }
              >
                <SelectTrigger className="col-span-3 text-xs h-8">
                  <SelectValue placeholder="选择字段分类" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">未分类</SelectItem>
                  {FIELD_CATEGORY_OPTIONS.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* 描述 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="description" className="text-right text-xs">
                描述
              </Label>
              <Input
                id="description"
                value={formData.description}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                placeholder="字段描述"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 示例值 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="example_value" className="text-right text-xs">
                示例值
              </Label>
              <Input
                id="example_value"
                value={formData.example_value}
                onChange={(e) =>
                  setFormData({ ...formData, example_value: e.target.value })
                }
                placeholder="如: 2024-01-10"
                className="col-span-3 text-xs h-8"
              />
            </div>

            {/* 验证规则 - 预设+自定义 */}
            <div className="grid grid-cols-4 items-start gap-2">
              <Label className="text-right text-xs pt-2">验证规则</Label>
              <div className="col-span-3 space-y-2">
                {/* 预设规则下拉 */}
                <Select
                  value={
                    !formData.validation_rule
                      ? "none"
                      : VALIDATION_PRESETS.find(
                          (p) => p.pattern === formData.validation_rule,
                        )?.value ||
                        (formData.validation_rule ? "custom" : "none")
                  }
                  onValueChange={(v) => {
                    if (v === "custom") {
                      // 保持当前值，用户可以编辑
                    } else if (v === "none") {
                      setFormData({ ...formData, validation_rule: "" })
                    } else {
                      const preset = VALIDATION_PRESETS.find(
                        (p) => p.value === v,
                      )
                      setFormData({
                        ...formData,
                        validation_rule: preset?.pattern || "",
                      })
                    }
                  }}
                >
                  <SelectTrigger className="text-xs h-8">
                    <SelectValue placeholder="选择预设或自定义" />
                  </SelectTrigger>
                  <SelectContent>
                    {VALIDATION_PRESETS.map((preset) => (
                      <SelectItem key={preset.value} value={preset.value}>
                        {preset.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {/* 自定义正则输入 */}
                <Input
                  id="validation_rule"
                  value={formData.validation_rule}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      validation_rule: e.target.value,
                    })
                  }
                  placeholder="自定义正则表达式"
                  className="text-xs h-8"
                />
                {formData.validation_rule && (
                  <p className="text-xs text-muted-foreground">
                    示例：
                    {VALIDATION_PRESETS.find(
                      (p) => p.pattern === formData.validation_rule,
                    )?.example || "无"}
                  </p>
                )}
              </div>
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
                公开字段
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

            {/* 是否枚举 */}
            <div className="grid grid-cols-4 items-center gap-2">
              <Label htmlFor="is_enum" className="text-right text-xs">
                枚举类型
              </Label>
              <div className="col-span-3 flex items-center">
                <Checkbox
                  id="is_enum"
                  checked={formData.is_enum}
                  onCheckedChange={(v) =>
                    setFormData({ ...formData, is_enum: v === true })
                  }
                />
              </div>
            </div>

            {/* 枚举值 - 仅当 is_enum 为 true 时显示 */}
            {formData.is_enum && (
              <>
                <div className="grid grid-cols-4 items-center gap-2">
                  <Label htmlFor="enum_values" className="text-right text-xs">
                    枚举值
                  </Label>
                  <Textarea
                    id="enum_values"
                    value={formData.enum_values}
                    onChange={(e) =>
                      setFormData({ ...formData, enum_values: e.target.value })
                    }
                    placeholder="每行一个枚举值"
                    className="col-span-3 text-xs h-20"
                  />
                </div>
                <div className="grid grid-cols-4 items-center gap-2">
                  <Label
                    htmlFor="enum_description"
                    className="text-right text-xs"
                  >
                    枚举说明
                  </Label>
                  <Input
                    id="enum_description"
                    value={formData.enum_description}
                    onChange={(e) =>
                      setFormData({
                        ...formData,
                        enum_description: e.target.value,
                      })
                    }
                    placeholder="枚举值说明"
                    className="col-span-3 text-xs h-8"
                  />
                </div>
              </>
            )}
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
              确定要删除字段 "
              <span className="font-medium">{deletingField?.field_name}</span>"
              吗？
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              删除后该字段将无法使用，但不会影响已使用该字段的历史数据。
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
