/**
 * 合并多个 OpenAPI spec 到单个文件
 * 解决 schema 命名冲突问题
 *
 * 用法: node scripts/merge-openapi.js
 */

import { readFileSync, writeFileSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(__dirname, '..')

// 要合并的 spec 文件
const SPECS = [
  { name: 'main', path: resolve(ROOT, 'openapi.json') },
  { name: 'ocr', path: resolve(ROOT, 'openapi-ocr.json') },
]

/**
 * 递归替换对象中所有的 $ref 引用
 */
function replaceAllRefs(obj, replacer) {
  if (typeof obj !== 'object' || obj === null) return

  if (Array.isArray(obj)) {
    for (const item of obj) {
      replaceAllRefs(item, replacer)
    }
    return
  }

  for (const [key, value] of Object.entries(obj)) {
    if (key === '$ref' && typeof value === 'string') {
      obj[key] = replacer(value)
    } else if (typeof value === 'object') {
      replaceAllRefs(value, replacer)
    }
  }
}

/**
 * 给 schema 名称添加前缀，避免冲突
 */
function prefixSchemaNames(spec, prefix) {
  const newSpec = JSON.parse(JSON.stringify(spec)) // deep clone
  const schemaPrefix = `#/components/schemas/${prefix}`

  // 获取所有 schema 名称
  const schemaNames = new Set(Object.keys(newSpec.components?.schemas || {}))

  // 创建替换函数：所有对这个 spec 中 schema 的引用都要更新
  const replacer = (ref) => {
    if (ref.startsWith('#/components/schemas/')) {
      const name = ref.replace('#/components/schemas/', '')
      // 如果是当前 spec 中定义的 schema（且还没有前缀），则添加前缀
      if (schemaNames.has(name) && !name.startsWith(prefix)) {
        return ref.replace('#/components/schemas/', schemaPrefix)
      }
    }
    return ref
  }

  // 递归替换所有 $ref
  replaceAllRefs(newSpec, replacer)

  // 遍历 components/schemas，添加前缀并重命名（只对还没有前缀的加前缀）
  if (newSpec.components?.schemas) {
    const prefixedSchemas = {}
    for (const [key, value] of Object.entries(newSpec.components.schemas)) {
      // 只对还没有 OCR 前缀的 schema 添加前缀
      if (key.startsWith(prefix)) {
        prefixedSchemas[key] = value  // 已有前缀，保持不变
      } else {
        prefixedSchemas[`${prefix}${key}`] = value  // 添加前缀
      }
    }
    newSpec.components.schemas = prefixedSchemas
  }

  return newSpec
}

/**
 * 合并两个 OpenAPI spec
 */
function mergeSpecs(specs) {
  // 使用 main API 作为基础
  const base = JSON.parse(JSON.stringify(specs[0].spec))

  // 依次合并其他 spec
  for (let i = 1; i < specs.length; i++) {
    const other = specs[i].spec

    // 合并 paths
    for (const [path, methods] of Object.entries(other.paths || {})) {
      if (!base.paths[path]) {
        base.paths[path] = methods
      } else {
        // 路径冲突，打印警告（理论上不应该发生）
        console.warn(`Warning: Path conflict: ${path}`)
      }
    }

    // 合并 components/schemas
    if (!base.components) {
      base.components = {}
    }
    if (!base.components.schemas) {
      base.components.schemas = {}
    }
    for (const [name, schema] of Object.entries(other.components?.schemas || {})) {
      if (!base.components.schemas[name]) {
        // 只添加不存在的 schema（避免覆盖 main-api 的同名类型）
        base.components.schemas[name] = schema
      }
    }
  }

  return base
}

async function main() {
  console.log('=== Merging OpenAPI specs ===\n')

  // 读取并前缀化所有 spec
  const prefixedSpecs = []

  for (const api of SPECS) {
    console.log(`Loading ${api.name} from ${api.path}...`)
    try {
      const content = readFileSync(api.path, 'utf-8')
      const spec = JSON.parse(content)

      // 只有 OCR API 需要前缀（因为 main API 是基础）
      const prefixed = api.name === 'ocr'
        ? prefixSchemaNames(spec, 'Ocr')
        : spec

      prefixedSpecs.push({ name: api.name, spec: prefixed })
      console.log(`  -> Loaded ${Object.keys(spec.components?.schemas || {}).length} schemas`)
    } catch (error) {
      console.error(`  -> Failed to load: ${error.message}`)
    }
  }

  if (prefixedSpecs.length < SPECS.length) {
    console.error('\nFailed to load all specs. Exiting.')
    process.exit(1)
  }

  // 合并
  console.log('\nMerging specs...')
  const merged = mergeSpecs(prefixedSpecs)

  // 保存
  const outputPath = resolve(ROOT, 'openapi.json')
  writeFileSync(outputPath, JSON.stringify(merged, null, 2, '\t'))
  console.log(`\n-> Merged spec saved to ${outputPath}`)
  console.log(`   Total schemas: ${Object.keys(merged.components?.schemas || {}).length}`)
  console.log('\n=== Done ===')
}

main()
