import { Link } from "@tanstack/react-router"
import { Landmark } from "lucide-react"

import { useTheme } from "@/components/theme-provider"
import { cn } from "@/lib/utils"

interface LogoProps {
  variant?: "full" | "icon" | "responsive"
  className?: string
  asLink?: boolean
}

export function Logo({
  variant = "full",
  className,
  asLink = true,
}: LogoProps) {
  const { resolvedTheme } = useTheme()
  const isDark = resolvedTheme === "dark"

  const textColor = isDark ? "text-white" : "text-zinc-900"
  const accentColor = "text-primary"

  const content = (
    <div className={cn("flex items-center gap-2 group", className)}>
      {variant !== "icon" && (
        <span
          className={cn(
            "font-bold text-base",
            "group-data-[collapsible=icon]:!hidden",
            textColor,
          )}
        >
          不动产<span className={accentColor}>AIOP</span>平台
        </span>
      )}
      {variant === "icon" && <Landmark className="size-6 text-red-500" />}
      {variant === "responsive" && (
        <Landmark className="size-6 text-red-500 hidden group-data-[collapsible=icon]:!block" />
      )}
    </div>
  )

  if (!asLink) {
    return content
  }

  return <Link to="/">{content}</Link>
}
