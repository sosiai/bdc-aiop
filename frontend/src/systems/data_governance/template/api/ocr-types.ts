/**
 * OCR API 类型定义
 * 对应 services/ocr-api/app/schemas.py
 */

export type TemplateStatus = "draft" | "official" | "deprecated"
export type VersionChangeType = "create" | "update" | "publish" | "deprecate"

export interface OcrReturnFieldResponse {
  id: string
  label: string
  json_key: string
  priority: number
}

export interface TemplateVersionResponse {
  id: string
  version: string
  change_type: VersionChangeType
  change_description?: string
  is_active: boolean
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  created_at: string
}

export interface OcrTemplateResponse {
  id: string
  name: string
  archive_type: string
  description?: string
  model_name: string
  status: TemplateStatus
  current_version: number
  created_at: string
  updated_at: string
}

export interface OcrTemplateDetailResponse extends OcrTemplateResponse {
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  versions: TemplateVersionResponse[]
}

export interface OcrTemplateCreate {
  name: string
  archive_type: string
  description?: string
  model_name?: string
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  version?: TemplateVersionCreate
}

export interface TemplateVersionCreate {
  change_type: VersionChangeType
  change_description?: string
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  fields?: TemplateFieldCreate[]
}

export interface TemplateFieldCreate {
  business_field_id: string
  business_field_name: string
  field_type: string
  field_priority?: number
  archive_type_priority?: number
  description?: string
  enum_values?: string[]
  return_fields?: OcrReturnFieldCreate[]
}

export interface OcrReturnFieldCreate {
  label: string
  json_key: string
  priority?: number
}

export interface OcrTemplateUpdate {
  name?: string
  description?: string
  model_name?: string
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  change_description?: string
}

export type TaskStatus =
  | "PENDING"
  | "PROCESSING"
  | "COMPLETED"
  | "FAILED"
  | "CANCELLED"
export type SubtaskStatus =
  | "PENDING"
  | "PROCESSING"
  | "COMPLETED"
  | "FAILED"
  | "SKIPPED"
export type TaskType = "SINGLE" | "BATCH"
export type SatisfactionRating = "satisfied" | "neutral" | "unsatisfied"

export interface OcrTaskResponse {
  id: string
  task_type: TaskType
  priority: string
  status: TaskStatus
  total_count: number
  completed_count: number
  failed_count: number
  progress: number
  description?: string
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface OcrSubtaskResponse {
  id: string
  archive_id?: string
  status: SubtaskStatus
  retry_count: number
  error_message?: string
  queue_name?: string
  processing_time_ms?: number
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface OcrResultResponse {
  id: string
  field_name: string
  field_value?: string
  confidence?: number
  source_field_id?: string
}

export interface OcrTaskDetailResponse extends OcrTaskResponse {
  subtasks: OcrSubtaskResponse[]
}

export interface TemplateValidationResponse {
  id: string
  template_id: string
  archive_id?: string
  task_id?: string
  status: string
  progress: number
  ocr_result_json?: Record<string, unknown>
  satisfaction_rating?: SatisfactionRating
  satisfaction_feedback?: string
  created_at: string
}

export interface ValidationCreate {
  template_id: string
  archive_id?: string
}

export interface OcrTaskCreate {
  task_type: TaskType
  priority: "HIGH" | "NORMAL" | "LOW"
  template_id: number
  batch_id?: number
  archive_ids?: number[]
  description?: string
}

export interface MessageResponse {
  success: boolean
  message: string
  data?: Record<string, unknown>
}

export interface PaginatedResponse<T> {
  success: boolean
  data: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}
