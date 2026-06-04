/**
 * 预警规则管理页面
 */

import { AlertCircle, Bell, Plus, Trash2 } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { toast } from "sonner"

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"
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
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

import {
  ALERT_TYPES,
  type AlertRule,
  type AlertRuleCreate,
  type AlertRuleUpdate,
  alertApi,
} from "../api/client"

export function AlertRuleListPage() {
  const [rules, setRules] = useState<AlertRule[]>([])
  const [loading, setLoading] = useState(true)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<AlertRule | null>(null)
  const [formData, setFormData] = useState<AlertRuleCreate>({
    rule_name: "",
    alert_type: "SUCCESS_RATE",
    threshold_value: 0.95,
    threshold_period_minutes: 5,
    enabled: true,
  })
  const [saving, setSaving] = useState(false)

  // 加载预警规则列表
  const loadRules = useCallback(async () => {
    setLoading(true)
    try {
      const response = await alertApi.listRules()
      setRules(response.data)
    } catch (error) {
      console.error("加载预警规则失败:", error)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadRules()
  }, [loadRules])

  // 打开新建对话框
  const openCreateDialog = () => {
    setEditingRule(null)
    setFormData({
      rule_name: "",
      alert_type: "SUCCESS_RATE",
      threshold_value: 0.95,
      threshold_period_minutes: 5,
      enabled: true,
    })
    setDialogOpen(true)
  }

  // 打开编辑对话框
  const openEditDialog = (rule: AlertRule) => {
    setEditingRule(rule)
    setFormData({
      rule_name: rule.rule_name,
      alert_type: rule.alert_type,
      threshold_value: rule.threshold_value,
      threshold_period_minutes: rule.threshold_period_minutes,
      enabled: rule.enabled,
      division_id: rule.division_id,
      notify_emails: rule.notify_emails,
      description: rule.description,
    })
    setDialogOpen(true)
  }

  // 保存规则
  const handleSave = async () => {
    setSaving(true)
    try {
      if (editingRule) {
        const updateData: AlertRuleUpdate = {}
        if (formData.rule_name !== editingRule.rule_name)
          updateData.rule_name = formData.rule_name
        if (formData.alert_type !== editingRule.alert_type)
          updateData.alert_type = formData.alert_type
        if (formData.threshold_value !== editingRule.threshold_value)
          updateData.threshold_value = formData.threshold_value
        if (
          formData.threshold_period_minutes !==
          editingRule.threshold_period_minutes
        )
          updateData.threshold_period_minutes =
            formData.threshold_period_minutes
        if (formData.enabled !== editingRule.enabled)
          updateData.enabled = formData.enabled

        await alertApi.updateRule(editingRule.id, updateData)
      } else {
        await alertApi.createRule(formData)
      }
      setDialogOpen(false)
      loadRules()
    } catch (error) {
      console.error("保存预警规则失败:", error)
    } finally {
      setSaving(false)
    }
  }

  // 删除规则
  const handleDelete = async (id: number) => {
    try {
      await alertApi.deleteRule(id)
      loadRules()
    } catch (error) {
      console.error("删除预警规则失败:", error)
    }
  }

  // 测试通知
  const handleTestNotification = async (rule: AlertRule) => {
    if (!rule.notify_emails) {
      toast.error("该规则未配置通知邮箱")
      return
    }
    try {
      const result = await alertApi.testNotification(rule.id)
      if (result.success) {
        toast.success(result.message)
      } else {
        toast.error(result.message)
      }
    } catch (error) {
      console.error("测试通知失败:", error)
      toast.error("测试通知失败")
    }
  }

  // 获取预警类型标签
  const getAlertTypeLabel = (type: string) => {
    return ALERT_TYPES.find((t) => t.value === type)?.label || type
  }

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">预警规则</h1>
          <p className="text-muted-foreground">配置系统预警规则和阈值</p>
        </div>
        <Button onClick={openCreateDialog}>
          <Plus className="h-4 w-4 mr-1" />
          新建规则
        </Button>
      </div>

      {/* 规则列表 */}
      <Card>
        <CardHeader>
          <CardTitle>预警规则列表</CardTitle>
          <CardDescription>
            管理系统中的预警规则，包括识别成功率、队列积压、处理超时等预警
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="text-muted-foreground">加载中...</div>
            </div>
          ) : rules.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-8 text-muted-foreground">
              <AlertCircle className="h-8 w-8 mb-2" />
              <p>暂无预警规则</p>
              <p className="text-sm">点击"新建规则"创建第一个预警规则</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>规则名称</TableHead>
                  <TableHead>预警类型</TableHead>
                  <TableHead>阈值</TableHead>
                  <TableHead>统计周期</TableHead>
                  <TableHead>状态</TableHead>
                  <TableHead>操作</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rules.map((rule) => (
                  <TableRow
                    key={rule.id}
                    className="cursor-pointer hover:bg-teal-50/70 dark:hover:bg-teal-900/20"
                    onClick={() => openEditDialog(rule)}
                  >
                    <TableCell className="font-medium">
                      {rule.rule_name}
                    </TableCell>
                    <TableCell>{getAlertTypeLabel(rule.alert_type)}</TableCell>
                    <TableCell>
                      {rule.alert_type === "SUCCESS_RATE"
                        ? `${(rule.threshold_value * 100).toFixed(0)}%`
                        : rule.threshold_value}
                    </TableCell>
                    <TableCell>{rule.threshold_period_minutes} 分钟</TableCell>
                    <TableCell>
                      <span
                        className={`px-2 py-1 rounded text-xs ${
                          rule.enabled
                            ? "bg-green-100 text-green-800"
                            : "bg-gray-100 text-gray-800"
                        }`}
                      >
                        {rule.enabled ? "已启用" : "已禁用"}
                      </span>
                    </TableCell>
                    <TableCell onClick={(e) => e.stopPropagation()}>
                      <div className="flex items-center gap-2">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => openEditDialog(rule)}
                        >
                          编辑
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleTestNotification(rule)}
                          disabled={!rule.notify_emails}
                          title={rule.notify_emails ? "发送测试通知" : "未配置通知邮箱"}
                        >
                          <Bell className="h-4 w-4" />
                        </Button>
                        <AlertDialog>
                          <AlertDialogTrigger asChild>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="text-red-600"
                            >
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </AlertDialogTrigger>
                          <AlertDialogContent>
                            <AlertDialogHeader>
                              <AlertDialogTitle>确认删除</AlertDialogTitle>
                              <AlertDialogDescription>
                                确定要删除预警规则 "{rule.rule_name}"
                                吗？此操作不可撤销。
                              </AlertDialogDescription>
                            </AlertDialogHeader>
                            <AlertDialogFooter>
                              <AlertDialogCancel>取消</AlertDialogCancel>
                              <AlertDialogAction
                                onClick={() => handleDelete(rule.id)}
                              >
                                删除
                              </AlertDialogAction>
                            </AlertDialogFooter>
                          </AlertDialogContent>
                        </AlertDialog>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* 新建/编辑对话框 */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle>
              {editingRule ? "编辑预警规则" : "新建预警规则"}
            </DialogTitle>
            <DialogDescription>
              {editingRule ? "修改预警规则配置" : "创建新的预警规则"}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="rule_name">规则名称</Label>
              <Input
                id="rule_name"
                value={formData.rule_name}
                onChange={(e) =>
                  setFormData({ ...formData, rule_name: e.target.value })
                }
                placeholder="如：识别成功率预警"
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="alert_type">预警类型</Label>
              <Select
                value={formData.alert_type}
                onValueChange={(value) =>
                  setFormData({ ...formData, alert_type: value })
                }
              >
                <SelectTrigger>
                  <SelectValue placeholder="选择预警类型" />
                </SelectTrigger>
                <SelectContent>
                  {ALERT_TYPES.map((type) => (
                    <SelectItem key={type.value} value={type.value}>
                      {type.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="grid gap-2">
              <Label htmlFor="threshold_value">
                阈值 {formData.alert_type === "SUCCESS_RATE" && "(成功率，0-1)"}
              </Label>
              <Input
                id="threshold_value"
                type="number"
                step="0.01"
                min="0"
                max={formData.alert_type === "SUCCESS_RATE" ? 1 : undefined}
                value={formData.threshold_value}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    threshold_value: parseFloat(e.target.value),
                  })
                }
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="threshold_period_minutes">统计周期（分钟）</Label>
              <Input
                id="threshold_period_minutes"
                type="number"
                min="1"
                value={formData.threshold_period_minutes}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    threshold_period_minutes: parseInt(e.target.value, 10),
                  })
                }
              />
            </div>

            <div className="flex items-center gap-2">
              <Switch
                id="enabled"
                checked={formData.enabled}
                onCheckedChange={(checked) =>
                  setFormData({ ...formData, enabled: checked })
                }
              />
              <Label htmlFor="enabled">启用此规则</Label>
            </div>

            <div className="grid gap-2">
              <Label htmlFor="notify_emails">通知邮箱（逗号分隔）</Label>
              <Input
                id="notify_emails"
                value={formData.notify_emails || ""}
                onChange={(e) =>
                  setFormData({ ...formData, notify_emails: e.target.value })
                }
                placeholder="如：admin@example.com,user@example.com"
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="description">描述</Label>
              <Input
                id="description"
                value={formData.description || ""}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                placeholder="规则描述..."
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDialogOpen(false)}>
              取消
            </Button>
            <Button onClick={handleSave} disabled={saving}>
              {saving ? "保存中..." : "保存"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
