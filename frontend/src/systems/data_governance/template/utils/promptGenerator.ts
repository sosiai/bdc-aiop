/**
 * 提示词生成器
 * 根据字段配置自动生成用户提示词
 *
 * @module systems/data_governance/template/utils/promptGenerator
 */

import type { BusinessField, OcrReturnField } from "../types"

/**
 * 带映射的字段信息，用于生成提示词
 */
export interface FieldWithMapping {
  field: BusinessField
  mappings: OcrReturnField[]
}

/**
 * 根据业务字段列表生成用户提示词
 *
 * @param fields - 已选择的业务字段列表
 * @returns 自动生成的用户提示词
 *
 * @example
 * ```ts
 * const fields = [
 *   { id: "reg_date", name: "登记时间", type: "date", description: "登记日期" },
 *   { id: "price", name: "交易价格", type: "number", description: "房屋总价" }
 * ]
 * generateUserPrompt(fields)
 * // "任务：提取登记时间、交易价格\n\n注意：\n- 找不到时直接输出空字符串\n..."
 * ```
 */
export function generateUserPrompt(fields: BusinessField[]): string {
  if (!fields.length) {
    return "任务：请根据档案内容提取所需字段信息\n\n注意：\n- 找不到时直接输出空字符串\n- 严格遵守 JSON Schema 规范输出 JSON"
  }

  const fieldNames = fields.map((f) => f.name).join("、")
  let prompt = `任务：提取${fieldNames}\n\n字段说明：\n`

  fields.forEach((field) => {
    prompt += `\n- ${field.name}：${field.description || "无特殊说明"}`

    if (field.isEnum && field.enumValues?.length) {
      prompt += `，可选值为：${field.enumValues.join("、")}`
    }

    if (field.type === "date") {
      prompt += "，格式为 YYYY-MM-DD"
    } else if (field.type === "number") {
      prompt += "，单位为元（数字）"
    }
  })

  prompt += `\n\n注意事项：\n`
  prompt += `- 找不到对应字段时直接输出空字符串，不要编造数据\n`
  prompt += `- 严格按照字段说明提取，不要混淆相似字段\n`
  prompt += `- 输出结果必须符合 JSON Schema 规范\n`

  return prompt
}

/**
 * 根据带映射的字段信息生成用户提示词
 * 使用提取关键字描述而非仅字段名
 *
 * @param fields - 带映射的字段信息列表
 * @returns 自动生成的用户提示词
 */
export function generateUserPromptWithMappings(
  fields: FieldWithMapping[],
): string {
  if (!fields.length) {
    return "任务：请根据档案内容提取所需字段信息\n\n提取关键字说明：\n\n注意事项：\n- 找不到对应字段时直接输出空字符串，不要编造数据\n- 严格按照字段说明提取，不要混淆相似字段\n- 输出结果必须符合 JSON Schema 规范"
  }

  const fieldNames = fields.map((f) => f.field.name).join("、")
  let prompt = `任务：提取${fieldNames}\n\n提取关键字说明：\n`

  fields.forEach(({ field, mappings }) => {
    // 构建提取说明
    let extractDesc = ""

    if (mappings.length > 0) {
      // 使用映射的 description 作为提取说明
      const descriptions = mappings
        .filter((m) => m.description)
        .map((m) => `提取${m.description}的内容`)
      if (descriptions.length > 0) {
        extractDesc = descriptions.join("；")
      }
    }

    if (!extractDesc) {
      extractDesc = field.description
        ? `提取${field.description}的内容`
        : "无特殊说明"
    }

    prompt += `\n- ${field.name}：${extractDesc}`

    if (field.isEnum && field.enumValues?.length) {
      prompt += `，可选值为：${field.enumValues.join("、")}`
    }

    if (field.type === "date") {
      prompt += "，格式为 YYYY-MM-DD"
    } else if (field.type === "number") {
      prompt += "，单位为元（数字）"
    }
  })

  prompt += `\n\n注意事项：\n`
  prompt += `- 找不到对应字段时直接输出空字符串，不要编造数据\n`
  prompt += `- 严格按照字段说明提取，不要混淆相似字段\n`
  prompt += `- 输出结果必须符合 JSON Schema 规范\n`

  return prompt
}

/**
 * 生成系统提示词
 *
 * @returns 系统提示词
 */
export function generateSystemPrompt(): string {
  return `## Role
你是一位有多年经验的 OCR 识别专家，擅长从不动产档案中提取结构化信息。

## Goal
根据提供的档案图像，按照 JSON Schema 要求提取指定字段，并以 JSON 格式输出结果。

## Rules
1. 严格按照 JSON Schema 中的字段定义提取信息
2. 字段的 description 和 pattern 必须遵守
3. 找不到的信息输出空字符串，严禁编造不存在的值
4. 只输出 JSON，不要有任何额外解释

## Output Format
仅输出符合 JSON Schema 的 JSON 对象，不要包含 markdown 代码块标记。`
}

/**
 * 估算提示词字数
 *
 * @param prompt - 提示词内容
 * @returns 字符数（不含空格）
 */
export function countPromptChars(prompt: string): number {
  return prompt.length
}

/**
 * 截断提示词到指定长度
 *
 * @param prompt - 原始提示词
 * @param maxLength - 最大长度
 * @returns 截断后的提示词
 */
export function truncatePrompt(
  prompt: string,
  maxLength: number = 5000,
): string {
  if (prompt.length <= maxLength) {
    return prompt
  }
  return `${prompt.slice(0, maxLength - 3)}...`
}
