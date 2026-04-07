/**
 * JSON Key 生成工具
 * 用于将中文字段名稳定转换为 ASCII key，避免前端引入重量级拼音词库。
 *
 * @module systems/data_governance/template/utils/pinyin
 */

/**
 * 将字段名转换为稳定的 ASCII key。
 * 英文/数字会保留，中文字符会编码为 unicode 片段。
 *
 * @param chinese - 中文字符串
 * @returns 可安全作为 JSON key 的字符串
 *
 * @example
 * ```ts
 * toPinyin("登记时间") // "u767bu8bb0u65f6u95f4"
 * toPinyin("交易价格") // "u4ea4u6613u4ef7u683c"
 * toPinyin("Room Number") // "room_number"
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

  const encoded = Array.from(cleaned)
    .map((char) => {
      const codePoint = char.codePointAt(0)
      const isAscii = (codePoint ?? Number.POSITIVE_INFINITY) <= 0x7f

      if (/[\p{L}\p{N}]/u.test(char) && isAscii) {
        return char.toLowerCase()
      }

      if (/\s/u.test(char)) {
        return "_"
      }

      return codePoint ? `u${codePoint.toString(16)}` : "_"
    })
    .join("")

  const sanitized = sanitizeJsonKey(encoded.replace(/_+/g, "_"))

  if (!sanitized) {
    return "field"
  }

  return /^[a-z_]/.test(sanitized) ? sanitized : `field_${sanitized}`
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
