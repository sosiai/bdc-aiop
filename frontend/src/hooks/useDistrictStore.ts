/**
 * 全局区县状态管理
 * 提供跨页面共享的区县选择状态
 *
 * @module hooks/useDistrictStore
 */

import { toast } from "sonner"
import { create } from "zustand"
import { devtools } from "zustand/middleware"
import {
  type DivisionTreeResponse,
  Rbac权限模块Service,
  type UserDivisionResponse,
} from "@/client"

const SELECTED_DIVISION_STORAGE_KEY = "selected_division_id"

function readStoredSelectedDivisionId(): number | null {
  if (typeof window === "undefined") {
    return null
  }
  const raw = window.localStorage.getItem(SELECTED_DIVISION_STORAGE_KEY)
  if (raw === null || raw === "all") {
    return null
  }
  const parsed = Number(raw)
  return Number.isFinite(parsed) ? parsed : null
}

function persistSelectedDivisionId(id: number | null) {
  if (typeof window === "undefined") {
    return
  }
  if (id === null) {
    window.localStorage.setItem(SELECTED_DIVISION_STORAGE_KEY, "all")
    return
  }
  window.localStorage.setItem(SELECTED_DIVISION_STORAGE_KEY, String(id))
}

interface Division {
  id: number
  name: string
}

interface DistrictState {
  divisions: Division[]
  userDivisionIds: number[]
  selectedDivisionId: number | null
  loading: boolean
}

interface DistrictActions {
  setDivisions: (divisions: Division[]) => void
  setUserDivisionIds: (ids: number[]) => void
  setSelectedDivisionId: (id: number | null) => void
  setLoading: (loading: boolean) => void
  loadDivisions: (userId?: string) => Promise<void>
}

type DistrictStore = DistrictState & DistrictActions

export const useDistrictStore = create<DistrictStore>()(
  devtools(
    (set) => ({
      divisions: [],
      userDivisionIds: [],
      selectedDivisionId: null,
      loading: false,

      setDivisions: (divisions) => set({ divisions }),
      setUserDivisionIds: (ids) => set({ userDivisionIds: ids }),
      setSelectedDivisionId: (id) => {
        persistSelectedDivisionId(id)
        set({ selectedDivisionId: id })
      },
      setLoading: (loading) => set({ loading }),

      loadDivisions: async (userId?: string) => {
        set({ loading: true })
        try {
          // 1. 获取区县树
          const tree: DivisionTreeResponse[] =
            await Rbac权限模块Service.getDivisionTree()

          // 2. 如果树没有子节点（只有根），直接获取所有区县列表
          let flatDivisions: Division[] = []
          if (tree.length > 0 && (!tree[0].children || tree[0].children.length === 0)) {
            // 树形结构为空，获取所有区县
            const allDivisions = await Rbac权限模块Service.getDivisions({ skip: 0, limit: 1000 })
            flatDivisions = allDivisions.map((d) => ({ id: d.id, name: d.division_name }))
          } else {
            flatDivisions = flattenDivisionTree(tree)
          }
          // 3. 获取当前用户关联的区县
          if (userId) {
            try {
              const userDivisions: UserDivisionResponse[] =
                await Rbac权限模块Service.getUserDivisions({
                  userId: Number(userId),
                })
              const ids = userDivisions.map((d) => d.division_id)
              const visibleDivisions =
                ids.length > 0
                  ? flatDivisions.filter((division) => ids.includes(division.id))
                  : flatDivisions
              const storedDivisionId = readStoredSelectedDivisionId()
              const nextSelectedDivisionId =
                storedDivisionId !== null && visibleDivisions.some((d) => d.id === storedDivisionId)
                  ? storedDivisionId
                  : ids.length > 0
                    ? ids[0]
                    : null

              persistSelectedDivisionId(nextSelectedDivisionId)
              set({
                divisions: visibleDivisions,
                userDivisionIds: ids,
                selectedDivisionId: nextSelectedDivisionId,
              })
            } catch {
              const storedDivisionId = readStoredSelectedDivisionId()
              const nextSelectedDivisionId =
                storedDivisionId !== null && flatDivisions.some((d) => d.id === storedDivisionId)
                  ? storedDivisionId
                  : null
              persistSelectedDivisionId(nextSelectedDivisionId)
              set({
                divisions: flatDivisions,
                userDivisionIds: [],
                selectedDivisionId: nextSelectedDivisionId,
              })
            }
          } else {
            const storedDivisionId = readStoredSelectedDivisionId()
            const nextSelectedDivisionId =
              storedDivisionId !== null && flatDivisions.some((d) => d.id === storedDivisionId)
                ? storedDivisionId
                : null
            persistSelectedDivisionId(nextSelectedDivisionId)
            set({
              divisions: flatDivisions,
              selectedDivisionId: nextSelectedDivisionId,
            })
          }
        } catch (error) {
          console.error("加载区县失败:", error)
          toast.error("加载区县失败")
        } finally {
          set({ loading: false })
        }
      },
    }),
    { name: "district-store" },
  ),
)

/** 扁平化区县树 */
function flattenDivisionTree(nodes: DivisionTreeResponse[]): Division[] {
  const result: Division[] = []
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
