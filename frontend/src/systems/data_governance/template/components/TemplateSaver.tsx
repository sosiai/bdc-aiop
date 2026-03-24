/**
 * 模板保存组件
 * 保存 OCR 模板配置
 *
 * @module systems/data_governance/template/components/TemplateSaver
 */

import { Save, TestTube } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { Textarea } from "@/components/ui/textarea"
import type { TemplateStatus } from "../types"

export interface TemplateSaverProps {
  /** 模板名称 */
  templateName: string
  /** 模板状态 */
  templateStatus: TemplateStatus
  /** 变更说明 */
  changeDescription: string
  /** 字段数量 */
  fieldCount: number
  /** 档案类型 */
  archiveType: string
  /** 设置模板名称回调 */
  onSetTemplateName: (name: string) => void
  /** 设置模板状态回调 */
  onSetTemplateStatus: (status: TemplateStatus) => void
  /** 设置变更说明回调 */
  onSetChangeDescription: (desc: string) => void
  /** 保存模板回调 */
  onSave: () => void
  /** 保存并测试回调 */
  onSaveAndTest: (executeOcr: () => Promise<void>) => void
  /** 执行 OCR 回调 */
  onExecuteOcr: () => Promise<void>
}

/**
 * 模板保存组件
 */
export function TemplateSaver({
  templateName,
  templateStatus,
  changeDescription,
  fieldCount,
  archiveType,
  onSetTemplateName,
  onSetTemplateStatus,
  onSetChangeDescription,
  onSave,
  onSaveAndTest,
  onExecuteOcr,
}: TemplateSaverProps) {
  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 shadow-sm">
      {/* 标题 */}
      <div className="flex items-center gap-2 mb-4 border-b border-slate-50 dark:border-slate-700 pb-2">
        <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
          5
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          保存模板
        </h3>
      </div>

      <div className="space-y-4">
        {/* 模板名称 */}
        <div className="space-y-2">
          <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
            模板名称 <span className="text-red-500">*</span>
          </Label>
          <Input
            value={templateName}
            onChange={(e) => onSetTemplateName(e.target.value)}
            placeholder="输入模板名称..."
            className="text-xs"
          />
        </div>

        {/* 模板状态 */}
        <div className="space-y-2">
          <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
            模板状态
          </Label>
          <RadioGroup
            value={templateStatus}
            onValueChange={(value) =>
              onSetTemplateStatus(value as TemplateStatus)
            }
            className="flex gap-4"
          >
            <div className="flex items-center space-x-2">
              <RadioGroupItem value="draft" id="draft" />
              <Label htmlFor="draft" className="text-xs cursor-pointer">
                草稿
              </Label>
            </div>
            <div className="flex items-center space-x-2">
              <RadioGroupItem value="official" id="official" />
              <Label htmlFor="official" className="text-xs cursor-pointer">
                正式
              </Label>
            </div>
          </RadioGroup>
        </div>

        {/* 变更说明 */}
        <div className="space-y-2">
          <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
            变更说明
          </Label>
          <Textarea
            value={changeDescription}
            onChange={(e) => onSetChangeDescription(e.target.value)}
            placeholder="描述本次模板的变更内容..."
            className="min-h-[80px] text-xs"
          />
        </div>

        {/* 配置摘要 */}
        <Card className="bg-slate-50 dark:bg-slate-700/30 border-slate-200 dark:border-slate-700">
          <CardHeader className="p-3 pb-0">
            <CardTitle className="text-xs font-bold">配置摘要</CardTitle>
          </CardHeader>
          <CardContent className="p-3 pt-2">
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="text-slate-500 dark:text-slate-400">
                字段数量：
              </div>
              <div className="font-medium text-right">{fieldCount} 个</div>
              <div className="text-slate-500 dark:text-slate-400">
                档案类型：
              </div>
              <div className="font-medium text-right">
                {archiveType || "未选择"}
              </div>
              <div className="text-slate-500 dark:text-slate-400">
                模板状态：
              </div>
              <div className="font-medium text-right">
                {templateStatus === "draft" ? "草稿" : "正式"}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* 保存按钮 */}
        <div className="flex gap-2">
          <Button
            variant="outline"
            className="flex-1 text-xs"
            onClick={onSave}
            disabled={!templateName}
          >
            <Save className="mr-2 h-4 w-4" />
            保存模板
          </Button>
          <Button
            className="flex-1 text-xs bg-primary hover:bg-primary/90"
            onClick={() => onSaveAndTest(onExecuteOcr)}
            disabled={!templateName}
          >
            <TestTube className="mr-2 h-4 w-4" />
            保存并测试
          </Button>
        </div>
      </div>
    </div>
  )
}
