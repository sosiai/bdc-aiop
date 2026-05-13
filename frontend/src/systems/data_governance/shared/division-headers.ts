import { useDistrictStore } from "@/hooks/useDistrictStore"

export function getDivisionHeaderValue(): string | undefined {
  const { userDivisionIds, loading } = useDistrictStore.getState()
  if (loading) return undefined
  return userDivisionIds.join(",")
}

export function getDivisionRequestHeaders():
  | Record<string, string>
  | undefined {
  const value = getDivisionHeaderValue()
  if (value === undefined) return undefined
  return { "x-division-ids": value }
}
