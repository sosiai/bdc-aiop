/**
 * 模型配置 Hook
 * 管理 OCR 模型选择和提示词配置
 *
 * @module systems/data_governance/template/hooks/useModelConfig
 */

import { useCallback, useEffect } from "react"
import { useTemplateStore } from "../stores/templateStore"
import {
  generateSystemPrompt,
  generateUserPrompt,
  generateUserPromptWithMappings,
} from "../utils/promptGenerator"

/** 可用 OCR 模型 */
export const OCR_MODELS = [
  {
    id: "internal",
    name: "内部模型",
    provider: "internal" as const,
    description: "高速稳定，适合标准档案类型",
  },
  {
    id: "ollama",
    name: "本地多模态模型",
    provider: "ollama" as const,
    description: "支持本地部署，成本低，适合大批量处理",
  },
  {
    id: "custom",
    name: "自定义模型",
    provider: "custom" as const,
    description: "接入第三方模型，灵活配置",
  },
  {
    id: "paddleocr",
    name: "PaddleOCR",
    provider: "paddleocr" as const,
    description: "PaddleOCR 本地检测+识别",
  },
  {
    id: "ceyuan",
    name: "测绘院大模型",
    provider: "ceyuan" as const,
    description: "测绘院大模型，需要配置 workflow_id",
  },
  {
    id: "ppocrv6",
    name: "PP-OCRv6",
    provider: "ppocrv6" as const,
    description: "本地 PP-OCRv6 模型，适合中文文档/表格识别",
  },
]

/** 最大提示词长度 */
export const MAX_PROMPT_LENGTH = 5000

/**
 * 模型配置 Hook
 *
 * @example
 * ```tsx
 * function ModelSection() {
 *   const {
 *     ocrModel,
 *     systemPrompt,
 *     userPrompt,
 *     setOcrModel,
 *     setSystemPrompt,
 *     setUserPrompt,
 *     userPromptLength,
 *     isOverLimit,
 *   } = useModelConfig()
 *
 *   return <ModelSettings {...} />
 * }
 * ```
 */
export function useModelConfig() {
  const store = useTemplateStore()

  const {
    ocrModel,
    workflowId,
    systemPrompt,
    userPrompt,
    selectedFieldIds,
    businessFields,
    fieldMappings,
    setOcrModel,
    setWorkflowId,
    setSystemPrompt,
    setUserPrompt,
    promptHistory,
    loadPromptHistory,
  } = store

  /** 当前选中的字段 - 带映射信息，用于生成提示词 */
  const selectedFieldsWithMappings = businessFields
    .filter((f) => selectedFieldIds.includes(f.id))
    .map((field) => ({
      field,
      mappings: fieldMappings[field.id] ?? [],
    }))

  /** 用户提示词字数 */
  const userPromptLength = userPrompt.length

  /** 是否超过字数限制 */
  const isOverLimit = userPromptLength > MAX_PROMPT_LENGTH

  /** 设置 OCR 模型 */
  const handleSetOcrModel = useCallback(
    (model: string) => {
      setOcrModel(model)
    },
    [setOcrModel],
  )

  /** 默认选中第一个模型 */
  useEffect(() => {
    if (!ocrModel) {
      // 从 OCR_MODELS 常量中获取第一个
      const firstModel = OCR_MODELS[0]?.name
      if (firstModel) {
        setOcrModel(firstModel)
      }
    }
  }, [ocrModel, setOcrModel])

  /** 设置系统提示词 */
  const handleSetSystemPrompt = useCallback(
    (prompt: string) => {
      setSystemPrompt(prompt)
    },
    [setSystemPrompt],
  )

  /** 设置用户提示词 */
  const handleSetUserPrompt = useCallback(
    (prompt: string) => {
      // 超过限制时截断
      if (prompt.length > MAX_PROMPT_LENGTH) {
        prompt = prompt.slice(0, MAX_PROMPT_LENGTH)
      }
      setUserPrompt(prompt)
    },
    [setUserPrompt],
  )

  /** 根据字段配置重新生成用户提示词 */
  const regenerateUserPrompt = useCallback(() => {
    const newPrompt = generateUserPromptWithMappings(selectedFieldsWithMappings)
    setUserPrompt(newPrompt)
  }, [selectedFieldsWithMappings, setUserPrompt])

  /** 重置为默认系统提示词 */
  const resetSystemPrompt = useCallback(() => {
    const defaultPrompt = generateSystemPrompt()
    setSystemPrompt(defaultPrompt)
  }, [setSystemPrompt])

  /** 模型列表 */
  const modelOptions = OCR_MODELS

  return {
    // State
    ocrModel,
    workflowId,
    systemPrompt,
    userPrompt,
    userPromptLength,
    isOverLimit,
    selectedFieldsWithMappings,
    modelOptions,
    maxPromptLength: MAX_PROMPT_LENGTH,
    promptHistory,
    // Actions
    setOcrModel: handleSetOcrModel,
    setWorkflowId,
    setSystemPrompt: handleSetSystemPrompt,
    setUserPrompt: handleSetUserPrompt,
    regenerateUserPrompt,
    resetSystemPrompt,
    loadPromptHistory,
  }
}
