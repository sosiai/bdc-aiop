/**
 * 用户组管理页面
 */

import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Label } from "@/components/ui/label"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

interface UserGroup {
  id: number
  group_name: string
  group_code: string | null
  description: string | null
  is_active: boolean
  created_by: number | null
  created_at: string | null
}

interface UserGroupCreate {
  group_name: string
  group_code?: string
  description?: string
  is_active?: boolean
  user_ids?: number[]
}

const API_BASE = "/api/v1/rbac"

async function fetchUserGroups(): Promise<{
  data: UserGroup[]
  total: number
}> {
  const response = await fetch(`${API_BASE}/user-groups`, {
    headers: {
      Authorization: `Bearer ${localStorage.getItem("access_token") || ""}`,
    },
  })
  if (!response.ok) throw new Error("获取用户组列表失败")
  return response.json()
}

async function createUserGroup(data: UserGroupCreate): Promise<UserGroup> {
  const response = await fetch(`${API_BASE}/user-groups`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${localStorage.getItem("access_token") || ""}`,
    },
    body: JSON.stringify(data),
  })
  if (!response.ok) throw new Error("创建用户组失败")
  return response.json()
}

async function updateUserGroup(id: number, data: Partial<UserGroupCreate>): Promise<UserGroup> {
  const response = await fetch(`${API_BASE}/user-groups/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${localStorage.getItem("access_token") || ""}`,
    },
    body: JSON.stringify(data),
  })
  if (!response.ok) throw new Error("更新用户组失败")
  return response.json()
}

async function deleteUserGroup(id: number): Promise<void> {
  const response = await fetch(`${API_BASE}/user-groups/${id}`, {
    method: "DELETE",
    headers: {
      Authorization: `Bearer ${localStorage.getItem("access_token") || ""}`,
    },
  })
  if (!response.ok) throw new Error("删除用户组失败")
}

export function UserGroupListPage() {
  const [groups, setGroups] = useState<UserGroup[]>([])
  const [loading, setLoading] = useState(true)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingGroup, setEditingGroup] = useState<UserGroup | null>(null)
  const [formData, setFormData] = useState<UserGroupCreate>({
    group_name: "",
    group_code: "",
    description: "",
    is_active: true,
  })
  const [saving, setSaving] = useState(false)
  const [search, setSearch] = useState("")

  // 加载用户组列表
  const loadGroups = useCallback(async () => {
    setLoading(true)
    try {
      const result = await fetchUserGroups()
      setGroups(result.data)
    } catch (error) {
      console.error("加载用户组失败:", error)
      toast.error("加载用户组失败")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadGroups()
  }, [loadGroups])

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingGroup(null)
    setFormData({
      group_name: "",
      group_code: "",
      description: "",
      is_active: true,
    })
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (group: UserGroup) => {
    setEditingGroup(group)
    setFormData({
      group_name: group.group_name,
      group_code: group.group_code || "",
      description: group.description || "",
      is_active: group.is_active,
    })
    setDialogOpen(true)
  }

  // 保存用户组
  const handleSave = async () => {
    setSaving(true)
    try {
      if (editingGroup) {
        await updateUserGroup(editingGroup.id, formData)
        toast.success("用户组更新成功")
      } else {
        await createUserGroup(formData)
        toast.success("用户组创建成功")
      }
      setDialogOpen(false)
      loadGroups()
    } catch (error) {
      console.error("保存用户组失败:", error)
      toast.error("保存用户组失败")
    } finally {
      setSaving(false)
    }
  }

  // 删除用户组
  const handleDelete = async (id: number) => {
    if (!confirm("确定要删除该用户组吗？")) return
    try {
      await deleteUserGroup(id)
      toast.success("用户组删除成功")
      loadGroups()
    } catch (error) {
      console.error("删除用户组失败:", error)
      toast.error("删除用户组失败")
    }
  }

  const filteredGroups = groups.filter((g) => {
    if (!search) return true
    const q = search.toLowerCase()
    return (
      g.group_name?.toLowerCase().includes(q) ||
      g.group_code?.toLowerCase().includes(q)
    )
  })

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* 用户组列表 */}
      <Card>
        <CardHeader className="pb-4">
          <div className="flex items-center justify-end gap-2">
            <Input
              placeholder="搜索组名称或编码..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="max-w-sm"
            />
            <Button onClick={openCreateDialog}>
              新建用户组
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>ID</TableHead>
                <TableHead>组名称</TableHead>
                <TableHead>组编码</TableHead>
                <TableHead>描述</TableHead>
                <TableHead>状态</TableHead>
                <TableHead>创建时间</TableHead>
                <TableHead className="text-right">操作</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center p-8">
                    加载中...
                  </TableCell>
                </TableRow>
              ) : filteredGroups.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center p-8 text-muted-foreground">
                    暂无用户组
                  </TableCell>
                </TableRow>
              ) : (
                filteredGroups.map((group) => (
                  <TableRow
                    key={group.id}
                    className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                    onClick={() => openEditDialog(group)}
                  >
                    <TableCell className="font-mono text-xs">{group.id}</TableCell>
                    <TableCell className="font-medium">{group.group_name}</TableCell>
                    <TableCell>
                      {group.group_code ? (
                        <Badge variant="outline">{group.group_code}</Badge>
                      ) : (
                        "-"
                      )}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground max-w-[200px] truncate">
                      {group.description || "-"}
                    </TableCell>
                    <TableCell>
                      <Badge variant={group.is_active ? "default" : "secondary"}>
                        {group.is_active ? "启用" : "禁用"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {group.created_at
                        ? new Date(group.created_at).toLocaleDateString()
                        : "-"}
                    </TableCell>
                    <TableCell className="text-right" onClick={(e) => e.stopPropagation()}>
                      <div className="flex items-center justify-end gap-2">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => openEditDialog(group)}
                        >
                          编辑
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="text-red-600"
                          onClick={() => handleDelete(group.id)}
                        >
                          删除
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* 新建/编辑对话框 */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>
              {editingGroup ? "编辑用户组" : "新建用户组"}
            </DialogTitle>
            <DialogDescription>
              {editingGroup
                ? "修改用户组信息"
                : "创建一个新的用户组"}
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="group_name">组名称 *</Label>
              <Input
                id="group_name"
                value={formData.group_name}
                onChange={(e) =>
                  setFormData({ ...formData, group_name: e.target.value })
                }
                placeholder="请输入组名称"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="group_code">组编码</Label>
              <Input
                id="group_code"
                value={formData.group_code || ""}
                onChange={(e) =>
                  setFormData({ ...formData, group_code: e.target.value })
                }
                placeholder="请输入组编码（可选）"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="description">描述</Label>
              <Input
                id="description"
                value={formData.description || ""}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                placeholder="请输入描述（可选）"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDialogOpen(false)}>
              取消
            </Button>
            <Button onClick={handleSave} disabled={saving || !formData.group_name}>
              {saving ? "保存中..." : "保存"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
