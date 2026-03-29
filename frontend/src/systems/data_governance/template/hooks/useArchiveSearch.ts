/**
 * 档案搜索 Hook
 * 管理档案批次、档案列表的加载和搜索
 *
 * @module systems/data_governance/template/hooks/useArchiveSearch
 */

import { useCallback, useEffect, useRef } from "react"
import { archiveApi } from "../api"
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
  page_count: number
  division_id: number
}): Archive {
  return {
    id: String(apiArchive.id),
    businessId: apiArchive.business_id,
    archiveType: apiArchive.archive_type,
    pages: apiArchive.page_count,
    dataSourceId: String(apiArchive.division_id),
  }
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
      const response = await archiveApi.listBatches({ page_size: 100 })
      setArchiveBatches(response.items.map(convertBatch))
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
      try {
        const response = await archiveApi.listArchives({
          page,
          page_size: 20,
          batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
          archive_type: selectedArchiveType || undefined,
        })
        setArchives(response.items.map(convertArchive))
        setArchivePage(page)
        setArchiveTotal(response.total)
        setArchiveTotalPages(response.total_pages)
      } catch (error) {
        console.error("加载档案失败:", error)
      } finally {
        setLoadingArchives(false)
      }
    },
    [
      selectedBatchId,
      selectedArchiveType,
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
    setLoadingArchives(true)
    try {
      const response = await archiveApi.listArchives({
        page: 1,
        page_size: 20,
        batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
        archive_type: selectedArchiveType || undefined,
        business_id: archiveKeyword,
      })
      setArchives(response.items.map(convertArchive))
      setArchivePage(1)
      setArchiveTotal(response.total)
      setArchiveTotalPages(response.total_pages)
    } catch (error) {
      console.error("搜索档案失败:", error)
    } finally {
      setLoadingArchives(false)
    }
  }, [
    archiveKeyword,
    selectedBatchId,
    selectedArchiveType,
    loadArchives,
    setArchives,
    setArchivePage,
    setArchiveTotal,
    setArchiveTotalPages,
    setLoadingArchives,
  ])

  // 批次变化时自动加载档案
  useEffect(() => {
    if (selectedBatchId && uploadMode === "existing") {
      // 直接调用，避免 useCallback 循环依赖问题
      const load = async () => {
        const store = useTemplateStore.getState()
        store.setLoadingArchives(true)
        try {
          const response = await archiveApi.listArchives({
            page: 1,
            page_size: 20,
            batch_id: selectedBatchId ? Number(selectedBatchId) : undefined,
            archive_type: selectedArchiveType || undefined,
          })
          store.setArchives(response.items.map(convertArchive))
          store.setArchivePage(1)
          store.setArchiveTotal(response.total)
          store.setArchiveTotalPages(response.total_pages)
        } catch (error) {
          console.error("加载档案失败:", error)
        } finally {
          store.setLoadingArchives(false)
        }
      }
      load()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedBatchId, uploadMode, selectedArchiveType])

  return {
    loadBatches,
    loadArchives,
    searchArchives,
    isLoadingBatches: loadingBatches,
    isLoadingArchives: loadingArchives,
  }
}
