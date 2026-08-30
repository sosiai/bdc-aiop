/**
 * 模板验证模块类型定义
 *
 * @module systems/data_governance/template/types
 */

import type { LucideIcon } from "lucide-react"
import type { AbsoluteBBox, BBox } from "../utils/bbox"

/** 页面类型 */
export type PageKey = "dashboard" | "template-validation"

/** 上传模式 */
export type UploadMode = "existing" | "upload"

/** 结果视图模式 */
export type ResultViewMode = "form" | "json"

/** 处理状态 */
export type ProcessState = "idle" | "loading" | "success" | "error"

/** 主题 */
export type Theme = "light" | "dark"

/** 导航项 */
export interface NavItem {
  key: PageKey
  label: string
  icon: LucideIcon
}

/** 业务字段 */
export interface BusinessField {
  id: string
  name: string
  type: "string" | "number" | "date" | "boolean"
  description: string
  category?: string
  enumValues?: string[]
  isEnum?: boolean
}

/** OCR 返回字段 */
export interface OcrReturnField {
  id: string
  label: string
  jsonKey: string
  description?: string
}

/** 档案 */
export interface Archive {
  id: string
  businessId: string
  archiveType: string
  archiveTypeName?: string
  pages: number
  dataSourceId: string
}

/** 档案批次 */
export interface ArchiveBatch {
  id: string
  name: string
}

/** 数据源配置 */
export interface DataSourceConfig {
  id: string
  name: string
  divisionId: string
}

/** OCR 任务 */
export interface OcrTask {
  id: string
  status: "PENDING" | "PROCESSING" | "SUCCESS" | "FAILED"
  queueName: string
  progress?: number
}

/** OCR 结果 */
export interface OcrResult {
  fields: Array<{
    name: string
    value: string | number | boolean
    confidence: number
    sourceFieldName?: string
    bbox?: BBox | AbsoluteBBox
    page?: number
    status?: "success" | "low_confidence" | "empty"
  }>
  rawJson: Record<string, unknown>
}

/** 队列指标 */
export interface QueueMetrics {
  pendingCount: number
  processingCount: number
  completedCount: number
}

/** 区县 */
export interface Division {
  id: string
  name: string
}

/** 模板状态 */
export type TemplateStatus = "DRAFT" | "OFFICIAL" | "DEPRECATED"

/** OCR 模型 */
export interface OcrModel {
  id: string
  name: string
  provider: "internal" | "ollama" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
}

/** 字段映射配置 */
export interface FieldMappingConfig {
  [fieldId: string]: OcrReturnField[]
}

/** 用户配置 */
export interface UserProfile {
  id: string
  username: string
  divisions: Division[]
}
