/**
 * 拼音转换工具
 * 用于将中文字段名转换为拼音/英文 JSON Key
 *
 * @module systems/data_governance/template/utils/pinyin
 */

import pinyin from "pinyin"

/**
 * 将中文转换为拼音（下划线连接格式）
 *
 * @param chinese - 中文字符串
 * @returns 拼音字符串，如 "登记时间" -> "dengji_shijian"
 *
 * @example
 * ```ts
 * toPinyin("登记时间") // "dengji_shijian"
 * toPinyin("交易价格") // "jiaoyi_jiage"
 * toPinyin("房屋性质") // "fangwu_xingzhi"
 * ```
 */
export function toPinyin(chinese: string): string {
  if (!chinese || typeof chinese !== "string") {
    return ""
  }

  // 清理特殊字符
  const cleaned = chinese
    .replace(/[（）()[\]【】]/g, " ")
    .replace(/\s+/g, " ")
    .trim()

  try {
    const result = pinyin(cleaned, {
      style: "normal",
      segment: false,
    })

    return result
      .map((arr) => arr[0] as string)
      .join("_")
      .replace(/_+/g, "_")
      .toLowerCase()
  } catch {
    // 拼音转换失败时返回 cleaned 的驼峰形式
    return cleaned
      .split(/\s+/)
      .map((word, i) =>
        i === 0
          ? word.toLowerCase()
          : word.charAt(0).toUpperCase() + word.slice(1).toLowerCase(),
      )
      .join("_")
      .toLowerCase()
  }
}

/**
 * 生成唯一的 JSON Key
 *
 * @param baseKey - 基础 key
 * @param existingKeys - 已存在的 key 列表
 * @returns 唯一的 key
 *
 * @example
 * ```ts
 * generateUniqueKey("dengji", ["dengji", "dengji_1"]) // "dengji_2"
 * ```
 */
export function generateUniqueKey(
  baseKey: string,
  existingKeys: string[],
): string {
  if (!existingKeys.includes(baseKey)) {
    return baseKey
  }

  let counter = 1
  let newKey = `${baseKey}_${counter}`
  while (existingKeys.includes(newKey)) {
    counter++
    newKey = `${baseKey}_${counter}`
  }
  return newKey
}

/**
 * 验证 JSON Key 格式
 *
 * @param key - 待验证的 key
 * @returns 是否合法
 */
export function isValidJsonKey(key: string): boolean {
  return /^[a-zA-Z_][a-zA-Z0-9_]*$/.test(key)
}

/**
 * 清理 JSON Key（移除非法字符）
 *
 * @param key - 原始 key
 * @returns 清理后的 key
 */
export function sanitizeJsonKey(key: string): string {
  return key
    .replace(/[^a-zA-Z0-9_]/g, "_")
    .replace(/^_+/, "")
    .replace(/_+$/, "")
    .toLowerCase()
}
