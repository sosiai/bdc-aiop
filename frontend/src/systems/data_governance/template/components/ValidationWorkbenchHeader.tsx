import { ArrowLeft, Loader2, Play, Save, TestTube } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import type { ProcessState } from "../types"

type DraftStatus = "idle" | "dirty" | "saving" | "saved" | "error"

export interface ValidationWorkbenchHeaderProps {
  templateName: string
  archiveType: string
  draftStatus: DraftStatus
  processState: ProcessState
  onBack: () => void
  onExecute: () => void
  onSave: () => void
  onSaveAndTest: () => void
}

const draftStatusLabel: Record<DraftStatus, string> = {
  idle: "未保存",
  dirty: "待保存",
  saving: "自动保存中",
  saved: "已自动保存",
  error: "保存失败",
}

const draftStatusVariant: Record<DraftStatus, "outline" | "secondary" | "default" | "destructive"> = {
  idle: "outline",
  dirty: "secondary",
  saving: "default",
  saved: "outline",
  error: "destructive",
}

export function ValidationWorkbenchHeader({
  templateName,
  archiveType,
  draftStatus,
  processState,
  onBack,
  onExecute,
  onSave,
  onSaveAndTest,
}: ValidationWorkbenchHeaderProps) {
  const isProcessing = processState === "loading"

  return (
    <div className="sticky top-0 z-10 border-b bg-background/95 px-4 py-3 backdrop-blur supports-[backdrop-filter]:bg-background/80">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-lg font-semibold text-foreground">
              OCR 模板验证
            </h1>
            <Badge
              variant={draftStatusVariant[draftStatus]}
              className={`text-xs ${
                draftStatus === "saving"
                  ? "animate-pulse"
                  : draftStatus === "error"
                    ? "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                    : ""
              }`}
            >
              {draftStatus === "saving" && (
                <Loader2 className="h-3 w-3 mr-1 animate-spin" />
              )}
              {draftStatusLabel[draftStatus]}
            </Badge>
            {archiveType ? (
              <Badge variant="secondary" className="text-xs">
                {archiveType}
              </Badge>
            ) : null}
          </div>
          <p className="text-sm text-muted-foreground">
            {templateName || "未命名模板"}
          </p>
        </div>

        <div className="flex flex-wrap items-center justify-end gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={onBack}
            className="gap-1 text-xs"
          >
            <ArrowLeft className="h-4 w-4" />
            返回列表
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={onSave}
            className="gap-1 text-xs"
          >
            <Save className="h-4 w-4" />
            保存模板
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={onSaveAndTest}
            className="gap-1 text-xs"
          >
            <TestTube className="h-4 w-4" />
            保存并测试
          </Button>
          <Button
            size="sm"
            onClick={onExecute}
            disabled={isProcessing}
            className="gap-1 text-xs"
          >
            {isProcessing ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Play className="h-4 w-4" />
            )}
            {isProcessing ? "处理中..." : "执行提取"}
          </Button>
        </div>
      </div>
    </div>
  )
}
