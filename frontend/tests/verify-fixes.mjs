/**
 * 修复验证脚本 - 运行于 Node.js 环境
 * 验证以下纯函数修复：
 * 1. isValidBBox 零值检测
 * 2. normalizeBBox 零值 fallback
 */

// ============================================================
// Test 1: isValidBBox 零值检测
// ============================================================
function isValidBBox(bbox) {
  if (
    bbox.x === undefined ||
    bbox.y === undefined ||
    bbox.width === undefined ||
    bbox.height === undefined
  ) {
    return false
  }

  // 零面积或负值视为无效（与"无标注"等价）
  if (bbox.width <= 0 || bbox.height <= 0) {
    return false
  }

  return (
    bbox.x >= 0 &&
    bbox.x <= 1 &&
    bbox.y >= 0 &&
    bbox.y <= 1 &&
    bbox.width > 0 &&
    bbox.width <= 1 &&
    bbox.height > 0 &&
    bbox.height <= 1
  )
}

console.log("=== Test 1: isValidBBox 零值检测 ===")
const tests1 = [
  {
    input: { x: 0, y: 0, width: 0, height: 0 },
    expected: false,
    desc: "全零坐标",
  },
  {
    input: { x: 0.1, y: 0.1, width: 0, height: 0.1 },
    expected: false,
    desc: "width=0",
  },
  {
    input: { x: 0.1, y: 0.1, width: 0.2, height: 0 },
    expected: false,
    desc: "height=0",
  },
  {
    input: { x: 0.1, y: 0.2, width: 0.3, height: 0.4 },
    expected: true,
    desc: "合法 bbox",
  },
  {
    input: { x: 0, y: 0, width: 0.5, height: 0.5 },
    expected: true,
    desc: "x=0 合法",
  },
]

let passed1 = 0,
  failed1 = 0
for (const t of tests1) {
  const result = isValidBBox(t.input)
  const ok = result === t.expected
  console.log(
    `  ${ok ? "✓" : "✗"} ${t.desc}: ${result} (expected: ${t.expected})`,
  )
  ok ? passed1++ : failed1++
}
console.log(`  结果: ${passed1}/${passed1 + failed1} 通过\n`)

// ============================================================
// Test 2: normalizeBBox 零值 fallback
// ============================================================
function normalizeBBox(rawBBox, fallbackPage) {
  if (!rawBBox || typeof rawBBox !== "object") {
    return undefined
  }

  const bbox = rawBBox
  const x = typeof bbox.x === "number" ? bbox.x : undefined
  const y = typeof bbox.y === "number" ? bbox.y : undefined
  const width = typeof bbox.width === "number" ? bbox.width : undefined
  const height = typeof bbox.height === "number" ? bbox.height : undefined

  if (
    x === undefined ||
    y === undefined ||
    width === undefined ||
    height === undefined
  ) {
    return undefined
  }

  // 零面积 bbox 视为无效，触发 fallback 到 collection 级标注
  if (width <= 0 || height <= 0) {
    return undefined
  }

  const page =
    typeof bbox.page === "number"
      ? bbox.page
      : typeof fallbackPage === "number"
        ? fallbackPage
        : undefined

  return { x, y, width, height, page }
}

console.log("=== Test 2: normalizeBBox 零值 fallback ===")
const tests2 = [
  {
    input: { x: 0, y: 0, width: 0, height: 0 },
    fallback: 1,
    expected: undefined,
    desc: "全零 -> undefined",
  },
  {
    input: { x: 0.1, y: 0.1, width: 0, height: 0.1 },
    fallback: 1,
    expected: undefined,
    desc: "width=0 -> undefined",
  },
  {
    input: { x: 0.1, y: 0.2, width: 0.3, height: 0.4 },
    fallback: 1,
    expected: { x: 0.1, y: 0.2, width: 0.3, height: 0.4, page: 1 },
    desc: "合法 bbox + fallbackPage",
  },
  { input: null, fallback: 1, expected: undefined, desc: "null -> undefined" },
  {
    input: undefined,
    fallback: 1,
    expected: undefined,
    desc: "undefined -> undefined",
  },
]

let passed2 = 0,
  failed2 = 0
for (const t of tests2) {
  const result = normalizeBBox(t.input, t.fallback)
  const ok = JSON.stringify(result) === JSON.stringify(t.expected)
  console.log(
    `  ${ok ? "✓" : "✗"} ${t.desc}: ${JSON.stringify(result)} (expected: ${JSON.stringify(t.expected)})`,
  )
  ok ? passed2++ : failed2++
}
console.log(`  结果: ${passed2}/${passed2 + failed2} 通过\n`)

// ============================================================
// 汇总
// ============================================================
console.log("=== 汇总 ===")
const total =
  ((passed1 + passed2) / (passed1 + failed1 + passed2 + failed2)) * 100
console.log(`  总通过率: ${total.toFixed(1)}%`)
if (failed1 > 0 || failed2 > 0) {
  console.log(`  失败: ${failed1 + failed2} 项`)
  process.exit(1)
} else {
  console.log("  所有验证通过 ✓")
  process.exit(0)
}
