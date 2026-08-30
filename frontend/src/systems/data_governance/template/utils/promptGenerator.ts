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
    return "你将收到一组图片和一个JSON SCHEMA，请严格按照JSON Schema的字段定义，从图片中提取对应信息，并输出符合该Schema的JSON结果。注意page用于标识上传图片序号，不是文档原始页码，也不是图片内容中显示的页码。"
  }

  let prompt = `你将收到一组图片和一个JSON SCHEMA，请严格按照JSON Schema的字段定义，从图片中提取对应信息，并输出符合该Schema的JSON结果。注意page用于标识上传图片序号，不是文档原始页码，也不是图片内容中显示的页码。\n`

  fields.forEach((field) => {
    prompt += `\n${field.name}：提取${field.description || field.name}的内容`

    if (field.isEnum && field.enumValues?.length) {
      prompt += `，可选值为：${field.enumValues.join("、")}`
    }
  })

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
    return "你将收到一组图片和一个JSON SCHEMA，请严格按照JSON Schema的字段定义，从图片中提取对应信息，并输出符合该Schema的JSON结果。注意page用于标识上传图片序号，不是文档原始页码，也不是图片内容中显示的页码。"
  }

  let prompt = `你将收到一组图片和一个JSON SCHEMA，请严格按照JSON Schema的字段定义，从图片中提取对应信息，并输出符合该Schema的JSON结果。注意page用于标识上传图片序号，不是文档原始页码，也不是图片内容中显示的页码。\n`

  fields.forEach(({ field, mappings }) => {
    // 收集映射描述
    const descriptions = mappings
      .map((m) => m.description)
      .filter((d): d is string => !!d)

    // 无映射描述时跳过，schema 已有完整信息
    if (descriptions.length === 0) return

    // 过滤泛化的自动生成描述（如 "提取表格中XX列的字段内容"）
    const meaningful = descriptions.filter(
      (d) => !/^提取表格中.{1,20}列?的字段内容$/.test(d),
    )
    if (meaningful.length === 0) return

    prompt += `\n${field.name}：${meaningful.join("；")}`

    if (field.isEnum && field.enumValues?.length) {
      prompt += `，可选值为：${field.enumValues.join("、")}`
    }
  })

  return prompt
}

/**
 * 生成系统提示词
 *
 * @returns 系统提示词
 */
export function generateSystemPrompt(): string {
  return `## Role
你是一位有多年经验的OCR识别专家。
## Goal
按照JSON SCHEMA要求输出结果。`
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
