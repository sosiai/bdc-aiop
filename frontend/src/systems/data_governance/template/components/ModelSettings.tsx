/**
 * 模型设置组件
 * 配置 OCR 模型和提示词
 *
 * @module systems/data_governance/template/components/ModelSettings
 */

import { History, Lightbulb, RefreshCcw } from "lucide-react"
import { useEffect, useState } from "react"
import type { KeyboardEvent } from "react"

import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"

export interface ModelSettingsProps {
  /** 当前选中的模型 */
  ocrModel: string
  /** 系统提示词 */
  systemPrompt: string
  /** 用户提示词 */
  userPrompt: string
  /** 流程ID（测绘院大模型使用） */
  workflowId?: string
  /** 可用的 OCR 模型列表（从 API 加载） */
  ocrModels?: Array<{
    id: string
    name: string
    provider: "internal" | "ollama" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
  }>
  /** 提示词模板列表 */
  promptTemplates?: Array<{ id: string; name: string; content: string; archive_type?: string }>
  /** 历史提示词列表 */
  promptHistory?: string[]
  /** 档案类型列表（用于筛选模板） */
  archiveTypes?: Array<{ type_code: string; type_name: string }>
  /** 当前档案类型（用于模板筛选） */
  currentArchiveType?: string
  /** 设置模型回调 */
  onSetOcrModel: (model: string) => void
  /** 设置工作流ID回调（测绘院大模型） */
  onSetWorkflowId?: (workflowId: string) => void
  /** 设置系统提示词回调 */
  onSetSystemPrompt: (prompt: string) => void
  /** 设置用户提示词回调 */
  onSetUserPrompt: (prompt: string) => void
  /** 重新生成用户提示词 */
  onRegenerateUserPrompt?: () => void
}

/** 最大字数限制 */
const MAX_PROMPT_LENGTH = 5000

/**
 * 模型设置组件
 */
export function ModelSettings({
  ocrModel,
  systemPrompt,
  userPrompt,
  workflowId = "",
  ocrModels = [],
  promptTemplates = [],
  promptHistory = [],
  archiveTypes = [],
  currentArchiveType,
  onSetOcrModel,
  onSetWorkflowId,
  onSetSystemPrompt,
  onSetUserPrompt,
  onRegenerateUserPrompt,
}: ModelSettingsProps) {
  // 模板筛选状态
  const [filterArchiveType, setFilterArchiveType] = useState<string>("all")

  // 判断是否选择了测绘院大模型
  const isCeyuanModel = ocrModels.some(
    (m) => m.name === ocrModel && m.provider === "ceyuan",
  )

  // 过滤模板列表
  const filteredTemplates = promptTemplates.filter((t) => {
    if (filterArchiveType === "all") return true
    return t.archive_type === filterArchiveType
  })

  const userPromptLength = userPrompt.length
  const isOverLimit = userPromptLength > MAX_PROMPT_LENGTH
  const handleTemplateKeyDown = (
    event: KeyboardEvent<HTMLButtonElement>,
    action: () => void,
  ) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault()
      action()
    }
  }

  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 shadow-sm">
      {/* 标题 */}
      <div className="flex items-center gap-2 mb-4 border-b border-slate-50 dark:border-slate-700 pb-2">
        <span className="w-5 h-5 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-[10px] font-black">
          3
        </span>
        <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">
          模型设置
        </h3>
      </div>

      <div className="space-y-4">
        {/* 模型选择 */}
        <div className="space-y-2">
          <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
            OCR 模型
          </Label>
          <Select value={ocrModel || ""} onValueChange={onSetOcrModel}>
            <SelectTrigger className="w-full text-xs">
              <SelectValue placeholder="请选择模型" />
            </SelectTrigger>
            <SelectContent>
              {ocrModels.length > 0 ? (
                ocrModels.map((model) => (
                  <SelectItem key={model.id} value={model.name}>
                    <div className="flex flex-col gap-0.5">
                      <span>{model.name}</span>
                      {"description" in model && model.description ? (
                        <span className="text-[10px] text-slate-400">
                          {String(model.description)}
                        </span>
                      ) : null}
                    </div>
                  </SelectItem>
                ))
              ) : (
                <SelectItem value="default" disabled>
                  加载中...
                </SelectItem>
              )}
            </SelectContent>
          </Select>
        </div>

        {/* 测绘院大模型流程ID（仅 ceyuan 时显示） */}
        {isCeyuanModel ? (
          <div className="space-y-2">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              流程 ID
              <span className="text-red-500 ml-1">*</span>
            </Label>
            <Input
              value={workflowId}
              onChange={(e) => onSetWorkflowId?.(e.target.value)}
              placeholder="请输入测绘院大模型流程ID"
              className="text-xs"
            />
            <p className="text-[10px] text-slate-400">
              选择测绘院大模型时必须配置，用于关联指定的处理流程
            </p>
          </div>
        ) : null}

        {/* 系统提示词 */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              系统提示词
            </Label>
            {/* 模板库按钮 */}
            <Dialog>
              <DialogTrigger asChild>
                <Button variant="ghost" size="sm" className="text-xs h-6">
                  <Lightbulb className="h-3 w-3 mr-1" />
                  模板库
                </Button>
              </DialogTrigger>
              <DialogContent className="max-w-md">
                <DialogHeader>
                  <DialogTitle className="text-sm">选择提示词模板</DialogTitle>
                </DialogHeader>
                {/* 档案类型筛选 */}
                {archiveTypes.length > 0 && (
                  <div className="flex items-center gap-2 pb-2 border-b">
                    <Label className="text-xs text-slate-500">筛选:</Label>
                    <Select value={filterArchiveType} onValueChange={setFilterArchiveType}>
                      <SelectTrigger className="w-[180px] text-xs h-7">
                        <SelectValue placeholder="选择档案类型" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">全部类型</SelectItem>
                        {archiveTypes.map((type) => (
                          <SelectItem key={type.type_code} value={type.type_code}>
                            {type.type_name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                )}
                <ScrollArea className="h-[250px]">
                  <div className="space-y-2">
                    {filteredTemplates.length > 0 ? (
                      filteredTemplates.map((template) => (
                        <button
                          type="button"
                          key={template.id}
                          className="p-3 border rounded cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-700"
                          onClick={() => onSetSystemPrompt(template.content)}
                          onKeyDown={(event) =>
                            handleTemplateKeyDown(event, () =>
                              onSetSystemPrompt(template.content),
                            )
                          }
                        >
                          <p className="text-xs font-medium">{template.name}</p>
                          <p className="text-[10px] text-slate-500 truncate">
                            {template.content.slice(0, 100)}...
                          </p>
                        </button>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500 text-center py-4">
                        {filterArchiveType === "all"
                          ? "暂无模板，请先在系统中配置"
                          : "该类型暂无模板"}
                      </p>
                    )}
                  </div>
                </ScrollArea>
              </DialogContent>
            </Dialog>
          </div>
          <Textarea
            value={systemPrompt}
            onChange={(e) => onSetSystemPrompt(e.target.value)}
            placeholder="输入系统提示词..."
            className="min-h-[100px] text-xs font-mono"
          />
        </div>

        {/* 用户提示词 */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <Label className="text-xs font-bold text-slate-700 dark:text-slate-200">
              用户提示词
            </Label>
            <div className="flex items-center gap-2">
              {onRegenerateUserPrompt ? (
                <Button
                  variant="ghost"
                  size="sm"
                  className="text-xs h-6"
                  onClick={onRegenerateUserPrompt}
                >
                  <RefreshCcw className="h-3 w-3 mr-1" />
                  重新生成
                </Button>
              ) : null}
              {/* 历史按钮 */}
              <Dialog>
                <DialogTrigger asChild>
                  <Button variant="ghost" size="sm" className="text-xs h-6">
                    <History className="h-3 w-3 mr-1" />
                    历史
                  </Button>
                </DialogTrigger>
                <DialogContent className="max-w-md">
                  <DialogHeader>
                    <DialogTitle className="text-sm">历史提示词</DialogTitle>
                  </DialogHeader>
                  <ScrollArea className="h-[300px]">
                    <div className="space-y-2">
                      {promptHistory.length > 0 ? (
                        promptHistory.map((prompt, index) => (
                          <button
                            type="button"
                            key={index}
                            className="p-3 border rounded cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-700"
                            onClick={() => onSetUserPrompt(prompt)}
                            onKeyDown={(event) =>
                              handleTemplateKeyDown(event, () =>
                                onSetUserPrompt(prompt),
                              )
                            }
                          >
                            <p className="text-[10px] text-slate-500 truncate">
                              {prompt.slice(0, 100)}...
                            </p>
                          </button>
                        ))
                      ) : (
                        <p className="text-xs text-slate-500 text-center py-4">
                          暂无历史记录
                        </p>
                      )}
                    </div>
                  </ScrollArea>
                </DialogContent>
              </Dialog>
              {/* 字数统计 */}
              <span
                className={`text-xs ${
                  isOverLimit ? "text-red-500 font-bold" : "text-slate-400"
                }`}
              >
                {userPromptLength}/{MAX_PROMPT_LENGTH}
              </span>
            </div>
          </div>
          <Textarea
            value={userPrompt}
            onChange={(e) => onSetUserPrompt(e.target.value)}
            placeholder="输入用户提示词..."
            className={`min-h-[150px] text-xs ${
              isOverLimit ? "border-red-500 focus-visible:ring-red-500" : ""
            }`}
          />
          {isOverLimit && (
            <p className="text-xs text-red-500">
              提示词已超过 {MAX_PROMPT_LENGTH} 字限制，请精简内容
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
