/**
 * 提示词模板 Hook
 * 获取和管理提示词模板库
 *
 * @module systems/data_governance/template/hooks/usePromptTemplates
 */

import { useCallback, useState } from "react"
import { ocrApi } from "../api/ocr-client"
import type { PromptTemplateResponse } from "../api/ocr-types"

export interface PromptTemplate {
  id: string
  name: string
  description?: string
  system_prompt: string
  user_prompt?: string
  category: "system" | "user"
  is_default: boolean
  division_id?: number
  created_by?: number
  created_at: string
  updated_at?: string
  content: string  // system_prompt 的别名，兼容性
}

/**
 * 将 API 提示词模板转换为前端类型
 */
function convertPromptTemplate(apiTemplate: PromptTemplateResponse): PromptTemplate {
  return {
    id: String(apiTemplate.id),
    name: apiTemplate.name,
    description: apiTemplate.description,
    system_prompt: apiTemplate.system_prompt,
    user_prompt: apiTemplate.user_prompt,
    category: apiTemplate.category,
    is_default: apiTemplate.is_default,
    division_id: apiTemplate.division_id,
    created_by: apiTemplate.created_by,
    created_at: apiTemplate.created_at,
    updated_at: apiTemplate.updated_at,
    content: apiTemplate.system_prompt,
  }
}

/**
 * 提示词模板 Hook
 */
export function usePromptTemplates() {
  const [promptTemplates, setPromptTemplates] = useState<PromptTemplate[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  /** 加载提示词模板列表 */
  const loadPromptTemplates = useCallback(async (params?: {
    category?: string
    search?: string
  }) => {
    setLoading(true)
    setError(null)
    try {
      const response = await ocrApi.listPromptTemplates(params)
      if (response.success) {
        const converted = response.data.map(convertPromptTemplate)
        setPromptTemplates(converted)
      } else {
        setError("加载提示词模板失败")
      }
    } catch (err) {
      console.error("加载提示词模板失败:", err)
      setError("加载提示词模板失败")
    } finally {
      setLoading(false)
    }
  }, [])

  /** 创建提示词模板 */
  const createPromptTemplate = useCallback(async (template: {
    name: string
    description?: string
    system_prompt: string
    user_prompt?: string
    category?: "system" | "user"
    is_default?: boolean
  }) => {
    try {
      const response = await ocrApi.createPromptTemplate(template)
      if (response.success) {
        // 刷新列表
        await loadPromptTemplates()
        return true
      }
      return false
    } catch (err) {
      console.error("创建提示词模板失败:", err)
      return false
    }
  }, [loadPromptTemplates])

  /** 更新提示词模板 */
  const updatePromptTemplate = useCallback(async (
    id: number,
    template: {
      name?: string
      description?: string
      system_prompt?: string
      user_prompt?: string
      category?: "system" | "user"
      is_default?: boolean
    }
  ) => {
    try {
      const response = await ocrApi.updatePromptTemplate(id, template)
      if (response.success) {
        // 刷新列表
        await loadPromptTemplates()
        return true
      }
      return false
    } catch (err) {
      console.error("更新提示词模板失败:", err)
      return false
    }
  }, [loadPromptTemplates])

  /** 删除提示词模板 */
  const deletePromptTemplate = useCallback(async (id: number) => {
    try {
      const response = await ocrApi.deletePromptTemplate(id)
      if (response.success) {
        // 刷新列表
        await loadPromptTemplates()
        return true
      }
      return false
    } catch (err) {
      console.error("删除提示词模板失败:", err)
      return false
    }
  }, [loadPromptTemplates])

  return {
    promptTemplates,
    loading,
    error,
    loadPromptTemplates,
    createPromptTemplate,
    updatePromptTemplate,
    deletePromptTemplate,
  }
}
