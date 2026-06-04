/**
 * Archive API 客户端
 * 调用档案管理相关接口
 */

import axios from "axios"
import { useDistrictStore } from "@/hooks/useDistrictStore"
import { getDivisionRequestHeaders } from "../../shared/division-headers"

const ARCHIVE_API_BASE = "/api/v1/dg/archive"
const ARCHIVE_API_URL = import.meta.env.VITE_ARCHIVE_API_URL ?? ""

const archiveApiClient = axios.create({
  // 优先使用显式环境变量；未配置时走同源 + Vite proxy
  baseURL: ARCHIVE_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
})

function resolveDivisionId(explicit?: number): number | undefined {
  if (explicit !== undefined) return explicit
  const { selectedDivisionId } = useDistrictStore.getState()
  return selectedDivisionId ?? undefined
}

// 请求拦截器 - 添加 auth token
archiveApiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  const divisionHeaders = getDivisionRequestHeaders()
  if (divisionHeaders) {
    Object.assign(config.headers ?? {}, divisionHeaders)
  }
  return config
})

// 响应拦截器 - 处理 401 未授权，自动退出登录
archiveApiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

import type {
  ArchiveBatchResponse,
  ArchiveFileResponse,
  ArchiveFileUploadResponse,
  ArchiveResponse,
  PaginatedArchiveBatchResponse,
  PaginatedArchiveFileResponse,
  PaginatedBusinessSourceResponse,
  WrappedPaginatedResponse,
  BatchStatsResponse,
} from "./types"

export const archiveApi = {
  // ===== 档案批次 =====

  /** 获取档案批次列表 */
  async listBatches(params?: {
    page?: number
    page_size?: number
    division_id?: number
    status?: string
    archive_type?: string
  }): Promise<PaginatedArchiveBatchResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await archiveApiClient.get<PaginatedArchiveBatchResponse>(
      `${ARCHIVE_API_BASE}/batches`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取批次详情 */
  async getBatch(batchId: number): Promise<ArchiveBatchResponse> {
    const { data } = await archiveApiClient.get<ArchiveBatchResponse>(
      `${ARCHIVE_API_BASE}/batches/${batchId}`,
    )
    return data
  },

  /** 删除批次 */
  async deleteBatch(batchId: number): Promise<{ success: boolean; message: string }> {
    const { data } = await archiveApiClient.delete<{ success: boolean; message: string }>(
      `${ARCHIVE_API_BASE}/batches/${batchId}`,
    )
    return data
  },

  /** 获取批次统计 */
  async getBatchStats(batchId: number): Promise<BatchStatsResponse> {
    // API 直接返回 BatchStatsResponse，不包装在 {success, data} 中
    const { data } = await archiveApiClient.get<BatchStatsResponse>(
      `${ARCHIVE_API_BASE}/batches/${batchId}/stats`,
    )
    return data
  },

  /** 创建档案批次 */
  async createBatch(params: {
    batch_name: string
    division_id: number
    batch_category?: "registered" | "non_registered"
    source_type?: string
    data_source_id?: number
    sql_content?: string
    data_source_sql_id?: number
    archive_type?: string
    query_conditions?: Record<string, unknown>
  }): Promise<ArchiveBatchResponse> {
    const response = await archiveApiClient.post<
      { success: boolean; data?: ArchiveBatchResponse }
    >(`${ARCHIVE_API_BASE}/batches`, params)
    if (response.data.data) {
      return response.data.data
    }
    return response.data as unknown as ArchiveBatchResponse
  },

  /** 预览批次数据 */
  async previewBatch(params: {
    data_source_id: number
    sql_content: string
    division_id: number
    query_conditions?: Record<string, unknown>
  }): Promise<{ success: boolean; data?: { rows: Record<string, unknown>[]; total_count: number }; message?: string }> {
    const response = await archiveApiClient.post<{
      success: boolean
      data?: { rows: Record<string, unknown>[]; total_count: number }
      message?: string
    }>(`${ARCHIVE_API_BASE}/batches/preview`, params)
    return response.data
  },

  /** 上传Excel创建批次（非登记类业务） */
  async uploadExcelBatch(formData: FormData): Promise<{ success: boolean; message: string; data?: ArchiveBatchResponse }> {
    const response = await archiveApiClient.post<{
      success: boolean
      message: string
      data?: ArchiveBatchResponse
    }>(`${ARCHIVE_API_BASE}/batches/upload-excel`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    })
    return response.data
  },

  // ===== 档案 =====

  /** 获取档案列表 */
  async listArchives(params?: {
    page?: number
    page_size?: number
    batch_id?: number
    division_id?: number
    archive_type?: string
    business_id?: string
    has_file?: boolean
  }): Promise<WrappedPaginatedResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } = await archiveApiClient.get<WrappedPaginatedResponse>(
      `${ARCHIVE_API_BASE}`,
      { params: mergedParams },
    )
    return data
  },

  /** 获取档案详情 */
  async getArchive(archiveId: number): Promise<ArchiveResponse> {
    const { data } = await archiveApiClient.get<ArchiveResponse>(
      `${ARCHIVE_API_BASE}/${archiveId}`,
    )
    return data
  },

  /** 创建档案 */
  async createArchive(params: {
    business_id: string
    business_type: string
    division_id?: number
    archive_type: string
    batch_id?: number
    datasource?: string
  }): Promise<{ id: number; business_id: string }> {
    const payload = {
      ...params,
      division_id: resolveDivisionId(params.division_id),
    }
    const { data } = await archiveApiClient.post<{
      success: boolean
      data?: { id: number; business_id: string }
      id?: number
      business_id?: string
    }>(`${ARCHIVE_API_BASE}`, payload)
    // 兼容包装格式 {success, data: {id, business_id}} 或直接返回 {id, business_id}
    if (data.data) {
      return data.data
    }
    return { id: data.id!, business_id: data.business_id! }
  },

  /** 获取档案文件列表 */
  async getArchiveFiles(
    archiveId: number,
    page: number = 1,
    pageSize: number = 50
  ): Promise<PaginatedArchiveFileResponse> {
    const response = await archiveApiClient.get<{
      success: boolean
      data?: PaginatedArchiveFileResponse
    }>(`${ARCHIVE_API_BASE}/${archiveId}/files?page=${page}&page_size=${pageSize}`)
    // 兼容包装格式 {success, data: {...}} 和直接返回数组的情况
    const raw = response.data?.data ?? response.data
    // 如果是数组，说明是直接返回的文件列表，转为 PaginatedArchiveFileResponse 格式
    if (Array.isArray(raw)) {
      return {
        total: raw.length,
        page,
        page_size: pageSize,
        total_pages: 1,
        items: raw,
      }
    }
    return raw as PaginatedArchiveFileResponse
  },

  // ===== 文件上传 =====

  /** 上传档案文件 */
  async uploadArchiveFile(
    archiveId: number,
    file: File,
  ): Promise<ArchiveFileUploadResponse> {
    const formData = new FormData()
    formData.append("file", file)

    const response = await archiveApiClient.post<{
      success: boolean
      data?: ArchiveFileUploadResponse
    }>(`${ARCHIVE_API_BASE}/upload?archive_id=${archiveId}`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    })
    // 兼容包装格式
    if (response.data.data) {
      return response.data.data
    }
    return response.data as unknown as ArchiveFileUploadResponse
  },

  /** 上传多个档案文件并返回文件信息 */
  async uploadArchiveFiles(
    archiveId: number,
    files: File[],
  ): Promise<Array<ArchiveFileUploadResponse & { page_number: number }>> {
    const results = []
    for (let i = 0; i < files.length; i++) {
      const file = files[i]
      const result = await this.uploadArchiveFile(archiveId, file)
      results.push({
        ...result,
        page_number: i + 1,
      })
    }
    return results
  },

  /** 创建档案并上传文件，返回档案ID和预览URL */
  async createArchiveWithFiles(params: {
    business_id: string
    business_type: string
    division_id?: number
    archive_type: string
    batch_id?: number
    datasource?: string
    files: File[]
  }): Promise<{
    archiveId: number
    files: Array<{ id: number; file_path: string; page_number: number; file_name: string }>
    previewUrls: string[]
  }> {
    // 1. 创建档案
    const archive = await this.createArchive(params)

    // 2. 上传文件
    await this.uploadArchiveFiles(archive.id, params.files)

    // 3. 预处理（PDF转图片）
    await this.preprocessArchive(archive.id, "pdf_to_image", 150)

    // 4. 获取档案文件列表（包含文件ID和预处理后的路径）
    const archiveFiles = await this.getArchiveFiles(archive.id)

    // 5. 生成预览URL
    const previewUrls = archiveFiles.items.map(
      (f) => `/api/v1/dg/archive/files/${f.id}/preview`,
    )

    return {
      archiveId: archive.id,
      files: archiveFiles.items.map((f) => ({
        id: f.id,
        file_path: f.file_path ?? "",
        page_number: f.page_number,
        file_name: f.file_name,
      })),
      previewUrls,
    }
  },

  // ===== 批量操作 =====

  /** 批量删除档案 */
  async batchDeleteArchives(archiveIds: number[]): Promise<{
    success: boolean
    message: string
    deleted_count: number
    failed_ids: number[]
  }> {
    const response = await archiveApiClient.post(`${ARCHIVE_API_BASE}/batch-delete`, {
      archive_ids: archiveIds,
    })
    return response.data as unknown as {
      success: boolean
      message: string
      deleted_count: number
      failed_ids: number[]
    }
  },

  /** 批量下载档案 */
  async batchDownloadArchives(archiveIds: number[]): Promise<{
    success: boolean
    message: string
    archives: Array<{
      id: number
      business_id: string
      archive_type: string
      files: Array<{ file_id: number; file_name: string; file_path: string }>
    }>
  }> {
    const response = await archiveApiClient.post(`${ARCHIVE_API_BASE}/batch-download`, {
      archive_ids: archiveIds,
    })
    return response.data as unknown as {
      success: boolean
      message: string
      archives: Array<{
        id: number
        business_id: string
        archive_type: string
        files: Array<{ file_id: number; file_name: string; file_path: string }>
      }>
    }
  },

  /** 更新批次状态 */
  async updateBatchStatus(batchId: number, status: string): Promise<ArchiveBatchResponse> {
    const { data } = await archiveApiClient.patch<ArchiveBatchResponse>(
      `${ARCHIVE_API_BASE}/batches/${batchId}/status`,
      { status }
    )
    return data
  },

  /** 从数据源导入档案 */
  async importArchivesFromDatasource(batchId: number): Promise<{
    success: boolean
    message: string
    imported_count: number
    failed_count: number
  }> {
    const response = await archiveApiClient.post<{
      success: boolean
      message: string
      imported_count: number
      failed_count: number
    }>(`${ARCHIVE_API_BASE}/batches/${batchId}/import`)
    return response.data as unknown as {
      success: boolean
      message: string
      imported_count: number
      failed_count: number
    }
  },

  /** 触发批次预处理 */
  async triggerBatchPreprocess(batchId: number): Promise<{
    success: boolean
    message: string
    triggered_count: number
  }> {
    const response = await archiveApiClient.post<{
      success: boolean
      message: string
      triggered_count: number
    }>(`${ARCHIVE_API_BASE}/batches/${batchId}/trigger`)
    return response.data as unknown as {
      success: boolean
      message: string
      triggered_count: number
    }
  },

  /** 预处理单个档案 */
  async preprocessArchive(
    archiveId: number,
    preprocessType = "pdf_to_image",
    dpi = 150
  ): Promise<{
    success: boolean
    message: string
    is_preprocessed: boolean
  }> {
    const response = await archiveApiClient.post<{
      success: boolean
      message: string
      is_preprocessed: boolean
    }>(`${ARCHIVE_API_BASE}/archives/${archiveId}/preprocess`, {
      preprocess_type: preprocessType,
      dpi,
    })
    return response.data as unknown as {
      success: boolean
      message: string
      is_preprocessed: boolean
    }
  },

  /** 批量预处理档案 */
  async batchPreprocessArchives(
    archiveIds: number[],
    preprocessType = "pdf_to_image",
    dpi = 150
  ): Promise<{
    success: boolean
    message: string
    processed_count: number
    failed_count: number
  }> {
    const response = await archiveApiClient.post<{
      success: boolean
      message: string
      processed_count: number
      failed_count: number
    }>(`${ARCHIVE_API_BASE}/archives/batch-preprocess`, {
      archive_ids: archiveIds,
      preprocess_type: preprocessType,
      dpi,
    })
    return response.data as unknown as {
      success: boolean
      message: string
      processed_count: number
      failed_count: number
    }
  },

  /** 分页获取业务来源列表 */
  async listBusinessSources(params?: {
    page?: number
    page_size?: number
    division_id?: number
    batch_id?: number
    business_id?: string
    business_type?: string
    datasource?: string
  }): Promise<PaginatedBusinessSourceResponse> {
    const mergedParams = {
      ...params,
      division_id: resolveDivisionId(params?.division_id),
    }
    const { data } =
      await archiveApiClient.get<PaginatedBusinessSourceResponse>(
        `${ARCHIVE_API_BASE}/business-sources`,
        { params: mergedParams },
      )
    return data
  },
}

export default archiveApi
