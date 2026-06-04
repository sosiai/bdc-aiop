/**
 * JSON Key 生成工具
 * 用于将中文字段名稳定转换为 ASCII key
 *
 * @module systems/data_governance/template/utils/pinyin
 */

import { pinyin } from "pinyin"

/**
 * 将字段名转换为稳定的 ASCII key。
 * 英文/数字会保留，中文会转换为真实拼音。
 *
 * @param chinese - 中文字符串
 * @returns 可安全作为 JSON key 的字符串
 *
 * @example
 * ```ts
 * toPinyin("登记时间") // "deng_ji_shi_jian"
 * toPinyin("交易价格") // "jiao_yi_jia_ge"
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

  // 如果全部是英文和数字，直接返回小写
  if (/^[a-zA-Z0-9\s]+$/.test(cleaned)) {
    return cleaned.toLowerCase().replace(/\s+/g, "_")
  }

  // 使用 pinyin 库将中文转为拼音
  const pinyinArray = pinyin(cleaned, {
    style: "normal", // 普通风格，不带声调
    heteronym: false, // 不返回多音字所有读音
    segment: true, // 分词
  })

  // 拼接拼音，用下划线连接
  const pinyinStr = pinyinArray
    .flat()
    .map((py) => (typeof py === "string" ? py : py[0]))
    .join("_")
    .replace(/_+/g, "_")
    .replace(/^_|_$/g, "")

  const sanitized = sanitizeJsonKey(pinyinStr || cleaned)

  if (!sanitized) {
    return "field"
  }

  return /^[a-z_]/.test(sanitized) ? sanitized : `field_${sanitized}`
}

/**
 * 将中文字符串转换为拼音首字母简写。
 * 英文/数字保留原样，中文取每个字拼音的首字母。
 *
 * @param chinese - 中文字符串
 * @returns 拼音首字母简写
 *
 * @example
 * ```ts
 * toPinyinAbbreviation("建筑面积") // "jzmj"
 * toPinyinAbbreviation("登记时间") // "djsj"
 * toPinyinAbbreviation("土地使用期限开始时间") // "tdsyqxkssj"
 * ```
 */
export function toPinyinAbbreviation(chinese: string): string {
  if (!chinese || typeof chinese !== "string") {
    return ""
  }

  // 提取纯中文字符，忽略英文、数字、括号等
  const chineseChars = chinese.replace(/[^一-鿿]/g, "")

  if (!chineseChars) {
    // 没有中文，返回英文/数字的小写
    return chinese.replace(/[^a-zA-Z0-9]/g, "").toLowerCase()
  }

  const pinyinArray = pinyin(chineseChars, {
    style: "normal",
    heteronym: false,
    segment: false,
  })

  const result = pinyinArray
    .flat()
    .map((py) => {
      const s = typeof py === "string" ? py : py[0]
      return s ? s[0] : ""
    })
    .join("")
    .toLowerCase()

  return result || ""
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
