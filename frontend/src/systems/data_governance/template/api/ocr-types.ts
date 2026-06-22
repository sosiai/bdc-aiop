/**
 * OCR API 类型定义
 * 对应 services/ocr-api/app/schemas.py
 *
 * ⚠️ 注意：OcrTemplateUpdate 等核心类型应与后端 schemas.py 保持同步
 * 如需从 OpenAPI spec 重新生成，请运行:
 *   pnpm fetch-openapi && pnpm merge-openapi && pnpm generate-client
 */

export type TemplateStatus = "DRAFT" | "OFFICIAL" | "DEPRECATED"
export type ModelProvider = "ollama" | "internal" | "custom" | "ceyuan" | "paddleocr" | "http" | "aliyun" | "ppocrv6"
export type VersionChangeType = "create" | "update" | "publish" | "deprecate"

export interface OcrReturnFieldResponse {
  id: number
  label: string
  json_key: string
  priority: number
}

export interface TemplateVersionResponse {
  id: number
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
  id: number
  name: string
  archive_type: string
  archive_id?: number
  batch_id?: number
  batch_name?: string
  description?: string
  model_name: string
  model_provider: ModelProvider
  workflow_id?: string
  status: TemplateStatus
  current_version: number
  division_id?: number
  created_at: string
  updated_at: string
}

export interface OcrTemplateDetailResponse extends OcrTemplateResponse {
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  workflow_id?: string
  versions: TemplateVersionResponse[]
}

export interface OcrTemplateCreate {
  name: string
  archive_type: string
  archive_id?: number
  description?: string
  model_name?: string
  model_provider?: ModelProvider
  workflow_id?: string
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

/**
 * OCR模板更新 - 注意：archive_type 字段必须与后端 OcrTemplateUpdate schema 保持同步
 */
export interface OcrTemplateUpdate {
  name?: string
  archive_type?: string
  archive_id?: number
  description?: string
  model_name?: string
  model_provider?: ModelProvider
  workflow_id?: string
  system_prompt?: string
  user_prompt?: string
  output_schema?: Record<string, unknown>
  change_description?: string
}

export type TaskStatus =
  | "pending"
  | "processing"
  | "completed"
  | "failed"
  | "paused"
  | "cancelled"
export type SubtaskStatus =
  | "pending"
  | "processing"
  | "completed"
  | "failed"
  | "cancelled"
export type TaskType = "validation" | "batch"
export type SatisfactionRating = "satisfied" | "neutral" | "unsatisfied"

export interface OcrTaskResponse {
  id: number
  task_no?: string
  task_type: TaskType
  priority: string
  status: TaskStatus
  template_id?: number
  batch_id?: number
  total_count: number
  completed_count: number
  failed_count: number
  progress: number
  description?: string
  division_id?: number
  created_by?: number
  concurrency?: number
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface OcrSubtaskResponse {
  id: number
  task_id: number
  subtask_no?: string
  business_id?: string
  archive_id?: number
  archive_type?: string
  template_version_id?: number
  status: SubtaskStatus
  retry_count: number
  error_message?: string
  queue_name?: string
  message_id?: string
  processing_time_ms?: number
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface OcrResultResponse {
  id: number
  field_name: string
  field_value?: string
  confidence?: number
  source_field_id?: string
}

export interface OcrTaskDetailResponse extends OcrTaskResponse {
  template_name?: string
  batch_name?: string
  archive_type?: string
  archive_type_name?: string
  subtasks: OcrSubtaskResponse[]
}

export interface OcrSubtaskResultResponse {
  subtask_id: number
  ocr_result_json?: Record<string, unknown> | null
}

export interface TemplateValidationResponse {
  id: number
  template_id: number
  archive_id?: number
  task_id?: number
  status: string
  progress: number
  division_id?: number
  ocr_result_json?: Record<string, unknown>
  satisfaction_rating?: SatisfactionRating
  satisfaction_feedback?: string
  validated_by?: number
  created_at: string
  updated_at?: string
}

export interface ValidationCreate {
  template_id: number
  archive_id?: number
  division_id?: number
}

export interface OcrTaskCreate {
  task_type: TaskType
  priority: "HIGH" | "NORMAL" | "LOW"
  template_id: number
  batch_id?: number
  archive_ids?: number[]
  description?: string
  division_id?: number
  concurrency?: number
}

export interface ValidationResultResponse {
  validation: TemplateValidationResponse
  task: OcrTaskDetailResponse
  subtask_results: OcrSubtaskResponse[]
  field_results: OcrResultResponse[]
}

export interface ReviewWorkbenchOptionResponse {
  value: number | string
  label: string
  total_count: number
  completed_count: number
}

export interface ReviewWorkbenchFileResponse {
  file_id: number
  file_name: string
  file_path?: string | null
  preview_url: string
  page_number: number
}

export interface ReviewWorkbenchFieldResponse {
  id: number
  ocr_result_id: number
  field_key: string
  field_category: string
  field_path?: string | null
  source_name?: string | null
  field_order: number
  field_type: string
  field_value?: string | null
  field_value_result?: string | null
  field_confidence?: number | null
  field_bbox?: number[] | null
  field_page?: number | null
  parent_key?: string | null
  line_index: number
  audit_status: string
  audit_decision?: string | null
  field_corrected_value?: string | null
  audited_by?: number | null
  audited_at?: string | null
  audit_comment?: string | null
  review_status: "pending" | "confirmed" | "rejected" | "uncertain"
  review_result?: string | null
  issue_category?: string | null
  issue_subcategory?: string | null
  review_note?: string | null
  reviewed_by?: number | null
  reviewed_at?: string | null
  created_at: string
  ori_field_value?: string | null
  is_same?: number | null
}

export interface ReviewWorkbenchBusinessResponse {
  result_id: number
  task_id: number
  subtask_id: number
  batch_id?: number | null
  batch_name: string
  archive_type: string
  business_id: string
  business_no: string
  archive_id?: number | null
  archive_code?: string | null
  archive_title?: string | null
  owner?: string | null
  pages: number
  workflow_state: string
  total_fields: number
  confirmed_fields: number
  rejected_fields: number
  uncertain_fields: number
  pending_fields: number
  review_rate: number
  raw_json?: Record<string, unknown> | null
  file_previews: ReviewWorkbenchFileResponse[]
  fields: ReviewWorkbenchFieldResponse[]
}

export interface ReviewWorkbenchFieldUpdateRequest {
  field_id: number
  review_status: "pending" | "confirmed" | "rejected" | "uncertain"
  review_result?: string | null
  issue_category?: string | null
  issue_subcategory?: string | null
  review_note?: string | null
  field_corrected_value?: string | null
}

export interface ReviewWorkbenchBatchUpdateRequest {
  fields: ReviewWorkbenchFieldUpdateRequest[]
}

export interface ReviewWorkbenchOptionsResponse {
  batch_options: ReviewWorkbenchOptionResponse[]
  archive_type_options: ReviewWorkbenchOptionResponse[]
}

export interface FieldConflictResponse {
  id: number
  subtask_id: number
  field_name: string
  conflict_values?: Array<{
    value: string
    source: string
    confidence?: number
  }>
  resolved_value?: string
  resolution?: string
  created_at: string
  updated_at?: string
}

export interface ConflictResolveRequest {
  resolved_value: string
  resolution?: "manual" | "auto"
}

export interface BatchConflictResolveRequest {
  conflicts: ConflictResolveRequest[]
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

// ===== 提示词模板类型 =====

export type PromptTemplateCategory = "system" | "user"

export interface PromptTemplateResponse {
  id: number
  name: string
  description?: string
  system_prompt: string
  user_prompt?: string
  category: PromptTemplateCategory
  is_default: boolean
  division_id?: number
  created_by?: number
  created_at: string
  updated_at?: string
}

export interface PromptTemplateCreate {
  name: string
  description?: string
  system_prompt: string
  user_prompt?: string
  category?: PromptTemplateCategory
  is_default?: boolean
  division_id?: number
}

export interface PromptTemplateUpdate {
  name?: string
  description?: string
  system_prompt?: string
  user_prompt?: string
  category?: PromptTemplateCategory
  is_default?: boolean
}

export interface PromptTemplateListResponse {
  success: boolean
  data: PromptTemplateResponse[]
  total: number
}
