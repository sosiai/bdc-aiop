/**
 * 区县管理 Hook
 * 加载区县列表、用户关联区县，提供区县选择状态管理
 *
 * @module systems/data_governance/template/hooks/useDistrict
 */

import { useCallback } from "react"
import { toast } from "sonner"
import {
  type DivisionTreeResponse,
  Rbac权限模块Service,
  type UserDivisionResponse,
} from "@/client"
import useAuth from "@/hooks/useAuth"
import { useTemplateStore } from "../stores/templateStore"

export function useDistrict() {
  const { user } = useAuth()
  const store = useTemplateStore()

  const {
    divisions,
    userDivisionIds,
    selectedDivisionId,
    loadingDivisions,
    setDivisions,
    setUserDivisionIds,
    setSelectedDivisionId,
    setLoadingDivisions,
  } = store

  /** 扁平化区县树 */
  const flattenDivisionTree = (
    nodes: DivisionTreeResponse[],
  ): Array<{ id: number; name: string }> => {
    const result: Array<{ id: number; name: string }> = []
    for (const node of nodes) {
      result.push({ id: node.id, name: node.division_name })
      if (node.children) {
        for (const child of node.children) {
          result.push({ id: child.id, name: child.division_name })
          if (child.children) {
            for (const grandchild of child.children) {
              result.push({ id: grandchild.id, name: grandchild.division_name })
            }
          }
        }
      }
    }
    return result
  }

  /** 加载区县数据 */
  const loadDivisions = useCallback(async () => {
    setLoadingDivisions(true)
    try {
      // 1. 获取区县树（扁平化）
      const tree: DivisionTreeResponse[] =
        await Rbac权限模块Service.getDivisionTree()
      const flatDivisions = flattenDivisionTree(tree)
      setDivisions(flatDivisions)

      // 2. 获取当前用户关联的区县
      if (user?.id) {
        try {
          const userDivisions: UserDivisionResponse[] =
            await Rbac权限模块Service.getUserDivisions({
              userId: Number(user.id),
            })
          const ids = userDivisions.map((d) => d.division_id)
          setUserDivisionIds(ids)

          // 默认选中用户第一个关联区县；无关联则保持 null（全部）
          if (ids.length > 0) {
            setSelectedDivisionId(ids[0])
          } else {
            setSelectedDivisionId(null)
          }
        } catch {
          // 用户无区县关联
          setUserDivisionIds([])
          setSelectedDivisionId(null)
        }
      }
    } catch (error) {
      console.error("加载区县失败:", error)
      toast.error("加载区县失败")
    } finally {
      setLoadingDivisions(false)
    }
  }, [
    user?.id,
    setDivisions,
    setUserDivisionIds,
    setSelectedDivisionId,
    setLoadingDivisions,
    flattenDivisionTree,
  ])

  return {
    divisions,
    userDivisionIds,
    selectedDivisionId,
    loadingDivisions,
    loadDivisions,
    setSelectedDivisionId,
  }
}
