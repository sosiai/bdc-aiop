import type { PlatformUserPublic } from "@/client"

export interface AuthenticatedUser {
  id: string
  username: string
  real_name: string
  full_name: string | null
  email: string
  is_active?: boolean
  is_superuser?: boolean
  created_at?: string | null
  last_login_at?: string | null
}

export function normalizePlatformUser(
  user: PlatformUserPublic,
): AuthenticatedUser {
  return {
    id: String(user.id),
    username: user.username,
    real_name: user.real_name,
    full_name: user.real_name || null,
    email: user.email ?? "",
    is_active: user.is_active,
    is_superuser: user.is_superuser,
    created_at: user.created_at,
    last_login_at: user.last_login_at,
  }
}
