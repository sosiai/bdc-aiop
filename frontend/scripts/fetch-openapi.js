/**
 * 从各个 API 服务获取 OpenAPI spec 并保存到本地
 *
 * 用法: node scripts/fetch-openapi.js
 */

import { writeFileSync } from 'node:fs'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(__dirname, '..')

// API 服务配置
const APIs = [
  {
    name: 'main',
    url: 'http://localhost:8000/api/v1/openapi.json',
    output: resolve(ROOT, 'openapi.json'),
  },
  {
    name: 'ocr',
    url: 'http://localhost:8001/api/v1/openapi.json',
    output: resolve(ROOT, 'openapi-ocr.json'),
  },
]

async function fetchSpec(api) {
  console.log(`Fetching ${api.name} API from ${api.url}...`)
  try {
    const response = await fetch(api.url)
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }
    const spec = await response.json()
    writeFileSync(api.output, JSON.stringify(spec, null, 2, '\t'))
    console.log(`  -> Saved to ${api.output}`)
    return spec
  } catch (error) {
    console.error(`  -> Failed: ${error.message}`)
    return null
  }
}

async function main() {
  console.log('=== Fetching OpenAPI specs ===\n')
  const results = await Promise.all(APIs.map(fetchSpec))
  console.log('\n=== Done ===')
  if (results.every(Boolean)) {
    console.log('All specs fetched successfully')
    process.exit(0)
  } else {
    console.log('Some specs failed to fetch')
    process.exit(1)
  }
}

main()
