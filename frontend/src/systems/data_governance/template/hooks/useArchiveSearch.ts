/**
 * 档案搜索 Hook
 * 管理档案批次、档案列表的加载和搜索
 *
 * @module systems/data_governance/template/hooks/useArchiveSearch
 */

import { useCallback, useEffect } from "react"
import { archiveApi } from "../api"
import type {
  PaginatedArchiveResponse,
  WrappedPaginatedResponse,
} from "../api/types"
import { useTemplateStore } from "../stores/templateStore"
import type { Archive, ArchiveBatch } from "../types"

function convertBatch(apiBatch: {
  id: number
  batch_name: string
}): ArchiveBatch {
  return { id: String(apiBatch.id), name: apiBatch.batch_name }
}

function convertArchive(apiArchive: {
  id: number
  business_id: string
  archive_type: string
  archive_type_name?: string
  page_count?: number
  division_id: number
  has_file?: boolean
}): Archive {
  return {
    id: String(apiArchive.id),
    businessId: apiArchive.business_id,
    archiveType: apiArchive.archive_type,
    archiveTypeName: apiArchive.archive_type_name,
    // page_count 可能不存在，使用 has_file 估算
    pages: apiArchive.page_count ?? (apiArchive.has_file ? 1 : 0),
    dataSourceId: String(apiArchive.division_id),
  }
}

/** 从包装响应中提取 data 字段 */
function unwrapResponse(
  response: WrappedPaginatedResponse,
): PaginatedArchiveResponse {
  // archive-api 返回的是 PaginatedArchiveResponse 格式（直接数据）
  // 兼容包装格式 {success, data} 和直接数据格式
  if (response && typeof response === "object" && "success" in response) {
    if (response.success && response.data) {
      return response.data
    }
    // 包装格式但 success=false 或无 data
    throw new Error(response.message || "API 返回错误")
  }
  // 直接数据格式（archive-api 当前返回的格式）
  return response as PaginatedArchiveResponse
}

/**
 * 档案搜索 Hook
 *
 * @example
 * ```tsx
 * function ArchiveSection() {
 *   const { loadBatches, loadArchives, isLoadingBatches, isLoadingArchives } = useArchiveSearch()
 *
 *   useEffect(() => { loadBatches() }, [])
 *
 *   return (
 *     <>
 *       {isLoadingBatches ? <Spinner /> : <BatchList />}
 *       {isLoadingArchives ? <Spinner /> : <ArchiveList />}
 *     </>
 *   )
 * }
 * ```
 */
export function useArchiveSearch() {
  const store = useTemplateStore()

  const {
    uploadMode,
    selectedBatchId,
    selectedArchiveType,
    archiveTypeNameToCode,
    archiveKeyword,
    loadingBatches,
    loadingArchives,
    setArchiveBatches,
    setArchives,
    setArchivePage,
    setArchiveTotal,
    setArchiveTotalPages,
    setLoadingBatches,
    setLoadingArchives,
  } = store

  /** 加载档案批次 */
  const loadBatches = useCallback(async () => {
    setLoadingBatches(true)
    try {
      const response = await archiveApi.listBatches({
        page_size: 100,
      })
      const batchItems =
        (response as { items?: Array<{ id: number; batch_name: string }> })
          .items ??
        ((response as {
          data?: { items?: Array<{ id: number; batch_name: string }> }
        }).data?.items ?? [])
      setArchiveBatches(batchItems.map(convertBatch))
    } catch (error) {
      console.error("加载批次失败:", error)
    } finally {
      setLoadingBatches(false)
    }
  }, [setArchiveBatches, setLoadingBatches])

  /** 加载档案列表 */
  const loadArchives = useCallback(
    async (page = 1) => {
      setLoadingArchives(true)
      const archiveTypeCode =
        selectedArchiveType
          ? (archiveTypeNameToCode[selectedArchiveType] ?? selectedArchiveType)
          : undefined
      try {
        const rawResponse = await archiveApi.listArchives({
          page,
          page_size: 5,
          batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
          archive_type: archiveTypeCode,
          business_id: archiveKeyword || undefined,
        })
        const data = unwrapResponse(rawResponse)
        setArchives(data.items.map(convertArchive))
        setArchivePage(page)
        setArchiveTotal(data.total)
        setArchiveTotalPages(data.total_pages)
      } catch (error) {
        console.error("加载档案失败:", error)
      } finally {
        setLoadingArchives(false)
      }
    },
    [
      selectedBatchId,
      selectedArchiveType,
      archiveTypeNameToCode,
      archiveKeyword,
      setArchives,
      setArchivePage,
      setArchiveTotal,
      setArchiveTotalPages,
      setLoadingArchives,
    ],
  )

  /** 搜索档案 */
  const searchArchives = useCallback(async () => {
    if (!archiveKeyword.trim()) {
      return loadArchives(1)
    }
    const archiveTypeCode =
      selectedArchiveType
        ? (archiveTypeNameToCode[selectedArchiveType] ?? selectedArchiveType)
        : undefined
    setLoadingArchives(true)
    try {
      const rawResponse = await archiveApi.listArchives({
        page: 1,
        page_size: 5,
        batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
        archive_type: archiveTypeCode,
        business_id: archiveKeyword,
      })
      const data = unwrapResponse(rawResponse)
      setArchives(data.items.map(convertArchive))
      setArchivePage(1)
      setArchiveTotal(data.total)
      setArchiveTotalPages(data.total_pages)
    } catch (error) {
      console.error("搜索档案失败:", error)
    } finally {
      setLoadingArchives(false)
    }
  }, [
    archiveKeyword,
    selectedBatchId,
    selectedArchiveType,
    archiveTypeNameToCode,
    loadArchives,
    setArchives,
    setArchivePage,
    setArchiveTotal,
    setArchiveTotalPages,
    setLoadingArchives,
  ])

  // 注意：移除自动触发逻辑，档案加载完全由用户点击"查询"按钮触发
  // 进入编辑模式时，通过 archive_id 直接加载对应档案（见 loadTemplate 中的显式调用）

  return {
    loadBatches,
    loadArchives,
    searchArchives,
    isLoadingBatches: loadingBatches,
    isLoadingArchives: loadingArchives,
  }
}
