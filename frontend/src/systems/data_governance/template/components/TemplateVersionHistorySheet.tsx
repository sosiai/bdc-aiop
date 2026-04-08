/**
 * 模板版本历史侧边栏
 *
 * @module systems/data_governance/template/components/TemplateVersionHistorySheet
 */

import { History, RotateCcw } from "lucide-react"
import { useState } from "react"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import type { TemplateVersionResponse } from "../api/ocr-types"
import { ocrApi } from "../api/ocr-client"

interface TemplateVersionHistorySheetProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  templateId: string
  templateName: string
  currentVersion: number
  versions: TemplateVersionResponse[]
  onRollbackSuccess?: () => void
}

/** 变更类型徽章映射 */
const CHANGE_TYPE_CONFIG: Record<
  string,
  { label: string; className: string }
> = {
  create: {
    label: "创建",
    className: "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400",
  },
  update: {
    label: "更新",
    className: "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400",
  },
  publish: {
    label: "发布",
    className: "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
  },
  deprecate: {
    label: "废弃",
    className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
  },
}

export function TemplateVersionHistorySheet({
  open,
  onOpenChange,
  templateId,
  templateName,
  currentVersion,
  versions,
  onRollbackSuccess,
}: TemplateVersionHistorySheetProps) {
  const [selectedVersion, setSelectedVersion] =
    useState<TemplateVersionResponse | null>(null)
  const [snapshotOpen, setSnapshotOpen] = useState(false)
  const [rollbackConfirmOpen, setRollbackConfirmOpen] = useState(false)
  const [rollingBack, setRollingBack] = useState(false)

  const handleViewSnapshot = (version: TemplateVersionResponse) => {
    setSelectedVersion(version)
    setSnapshotOpen(true)
  }

  const handleRollback = async () => {
    if (!selectedVersion) return
    setRollingBack(true)
    try {
      const response = await ocrApi.rollbackTemplateVersion(
        templateId,
        selectedVersion.id,
      )
      if (response.success) {
        toast.success(`已回滚到版本 ${selectedVersion.version}`)
        setRollbackConfirmOpen(false)
        setSnapshotOpen(false)
        onRollbackSuccess?.()
        onOpenChange(false)
      } else {
        toast.error(response.message || "回滚失败")
      }
    } catch (error) {
      console.error("回滚失败:", error)
      toast.error("回滚失败，请重试")
    } finally {
      setRollingBack(false)
    }
  }

  const handleRollbackClick = (version: TemplateVersionResponse) => {
    setSelectedVersion(version)
    setRollbackConfirmOpen(true)
  }

  return (
    <>
      <Sheet open={open} onOpenChange={onOpenChange}>
        <SheetContent side="right" className="w-full sm:max-w-xl">
          <SheetHeader>
            <SheetTitle className="flex items-center gap-2">
              <History className="h-5 w-5" />
              版本历史
            </SheetTitle>
            <SheetDescription>
              模板「{templateName}」的所有版本记录，点击「查看快照」可查看该版本的详细配置。
            </SheetDescription>
          </SheetHeader>

          <ScrollArea className="h-[calc(100vh-140px)] mt-4">
            {versions.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
                <History className="h-12 w-12 mb-4 opacity-20" />
                <p>暂无版本记录</p>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-[100px]">版本号</TableHead>
                    <TableHead className="w-[80px]">类型</TableHead>
                    <TableHead className="w-[80px]">状态</TableHead>
                    <TableHead>变更说明</TableHead>
                    <TableHead className="w-[120px] text-right">
                      创建时间
                    </TableHead>
                    <TableHead className="w-[120px] text-right">
                      操作
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {versions.map((version) => {
                    const changeConfig =
                      CHANGE_TYPE_CONFIG[version.change_type] ||
                      CHANGE_TYPE_CONFIG.update
                    return (
                      <TableRow key={version.id}>
                        <TableCell className="font-mono font-medium">
                          v{version.version}
                        </TableCell>
                        <TableCell>
                          <Badge
                            className={changeConfig.className}
                            variant="secondary"
                          >
                            {changeConfig.label}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          {version.is_active ? (
                            <Badge
                              variant="outline"
                              className="border-green-500 text-green-600"
                            >
                              当前
                            </Badge>
                          ) : (
                            <span className="text-xs text-muted-foreground">
                              历史
                            </span>
                          )}
                        </TableCell>
                        <TableCell className="text-xs text-muted-foreground max-w-[200px] truncate">
                          {version.change_description || "-"}
                        </TableCell>
                        <TableCell className="text-xs text-muted-foreground text-right">
                          {new Date(version.created_at).toLocaleString()}
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex items-center justify-end gap-1">
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 px-2 text-xs"
                              onClick={() => handleViewSnapshot(version)}
                            >
                              查看
                            </Button>
                            {!version.is_active && (
                              <Button
                                variant="ghost"
                                size="sm"
                                className="h-7 px-2 text-xs text-amber-600 hover:text-amber-700"
                                onClick={() => handleRollbackClick(version)}
                              >
                                <RotateCcw className="h-3 w-3 mr-1" />
                                回滚
                              </Button>
                            )}
                          </div>
                        </TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>
            )}
          </ScrollArea>
        </SheetContent>
      </Sheet>

      {/* 快照查看对话框 */}
      <Dialog open={snapshotOpen} onOpenChange={setSnapshotOpen}>
        <DialogContent className="sm:max-w-2xl max-h-[80vh]">
          <DialogHeader>
            <DialogTitle>
              版本快照 {selectedVersion?.version && `v${selectedVersion.version}`}
            </DialogTitle>
            <DialogDescription>
              {selectedVersion?.change_description && (
                <span className="block mt-1">
                  变更说明：{selectedVersion.change_description}
                </span>
              )}
              创建时间：{" "}
              {selectedVersion?.created_at &&
                new Date(selectedVersion.created_at).toLocaleString()}
            </DialogDescription>
          </DialogHeader>
          <ScrollArea className="max-h-[50vh]">
            <div className="space-y-4 p-1">
              {selectedVersion?.system_prompt && (
                <div>
                  <h4 className="text-sm font-medium mb-1">系统提示词</h4>
                  <pre className="rounded-lg border bg-slate-950 p-3 text-xs text-slate-100 overflow-x-auto">
                    {selectedVersion.system_prompt}
                  </pre>
                </div>
              )}
              {selectedVersion?.user_prompt && (
                <div>
                  <h4 className="text-sm font-medium mb-1">用户提示词</h4>
                  <pre className="rounded-lg border bg-slate-950 p-3 text-xs text-slate-100 overflow-x-auto">
                    {selectedVersion.user_prompt}
                  </pre>
                </div>
              )}
              {selectedVersion?.output_schema && (
                <div>
                  <h4 className="text-sm font-medium mb-1">输出 Schema</h4>
                  <pre className="rounded-lg border bg-slate-950 p-3 text-xs text-slate-100 overflow-x-auto">
                    {JSON.stringify(selectedVersion.output_schema, null, 2)}
                  </pre>
                </div>
              )}
              {!selectedVersion?.system_prompt &&
                !selectedVersion?.user_prompt &&
                !selectedVersion?.output_schema && (
                  <p className="text-muted-foreground text-sm text-center py-4">
                    该版本无详细快照数据
                  </p>
                )}
            </div>
          </ScrollArea>
          <DialogFooter>
            {!selectedVersion?.is_active && (
              <Button
                variant="default"
                onClick={() => {
                  setSnapshotOpen(false)
                  setRollbackConfirmOpen(true)
                }}
              >
                <RotateCcw className="h-4 w-4 mr-1" />
                回滚到此版本
              </Button>
            )}
            <Button variant="outline" onClick={() => setSnapshotOpen(false)}>
              关闭
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* 回滚确认对话框 */}
      <Dialog open={rollbackConfirmOpen} onOpenChange={setRollbackConfirmOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>确认回滚</DialogTitle>
            <DialogDescription>
              确定要将模板「{templateName}」回滚到版本{" "}
              <span className="font-mono font-medium">
                v{selectedVersion?.version}
              </span>{" "}
              吗？该版本的配置将覆盖当前配置。
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setRollbackConfirmOpen(false)}
            >
              取消
            </Button>
            <Button
              variant="default"
              onClick={handleRollback}
              disabled={rollingBack}
            >
              {rollingBack ? "回滚中..." : "确认回滚"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}
