/**
 * Archive API 类型定义
 * 对应 services/archive-api/app/systems/data_governance/archive/schemas.py
 */

export interface ArchiveBatchResponse {
  id: number
  batch_no: string
  batch_name: string
  division_id: number
  data_source_id?: number
  data_source_sql_id?: number
  source_type: string
  archive_type?: string
  query_conditions?: Record<string, unknown>
  total_count: number
  status: string
  created_by?: number
  created_at?: string
  updated_at?: string
}

export interface ArchiveResponse {
  id: number
  business_id: string
  business_type: string
  division_id: number
  archive_type: string
  batch_id?: number
  archive_code?: string
  archive_title?: string
  datasource: string
  page_count: number
  has_file: boolean
  file_status: string
  preprocess_fail_reason?: string
  created_at?: string
  updated_at?: string
}

export interface ArchiveFileResponse {
  id: number
  archive_id: number
  file_uuid: string
  file_name: string
  file_path?: string
  file_size?: number
  file_type?: string
  page_number: number
  width?: number
  height?: number
  dpi?: number
  is_preprocessed: boolean
  storage_location?: string
  created_at?: string
}

export interface ArchiveFileUploadResponse {
  file_uuid: string
  file_path: string
  file_size: number
  file_type: string
  storage_location: string
}

export interface PaginatedArchiveBatchResponse {
  total: number
  page: number
  page_size: number
  total_pages: number
  items: ArchiveBatchResponse[]
}

export interface PaginatedArchiveResponse {
  total: number
  page: number
  page_size: number
  total_pages: number
  items: ArchiveResponse[]
}

export interface PaginatedArchiveFileResponse {
  total: number
  page: number
  page_size: number
  total_pages: number
  items: ArchiveFileResponse[]
}

/** 包装的分页响应格式 */
export interface WrappedPaginatedResponse {
  success: boolean
  data?: PaginatedArchiveResponse
  message?: string
  code?: number
}
