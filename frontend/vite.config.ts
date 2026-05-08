import path from "node:path"
import tailwindcss from "@tailwindcss/vite"
import { tanstackRouter } from "@tanstack/router-plugin/vite"
import react from "@vitejs/plugin-react-swc"
import { defineConfig } from "vite"

function getNodeModulePackageName(id: string) {
  const nodeModulesSegments = id.split("node_modules/")
  const packagePath = nodeModulesSegments.at(-1)

  if (!packagePath) {
    return null
  }

  const parts = packagePath.split("/")

  if (parts[0]?.startsWith("@")) {
    return parts.slice(0, 2).join("/")
  }

  return parts[0] ?? null
}

// https://vitejs.dev/config/
export default defineConfig({
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  plugins: [
    tanstackRouter({
      target: "react",
      autoCodeSplitting: true,
    }),
    react(),
    tailwindcss(),
  ],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("node_modules")) {
            const packageName = getNodeModulePackageName(id)

            if (!packageName) {
              return "vendor-misc"
            }

            if (
              packageName.startsWith("@tanstack/") ||
              packageName === "@tanstack/router-plugin"
            ) {
              return "tanstack"
            }

            if (
              packageName.startsWith("@radix-ui/") ||
              packageName === "radix-ui" ||
              packageName === "class-variance-authority" ||
              packageName === "clsx" ||
              packageName === "tailwind-merge" ||
              packageName === "lucide-react" ||
              packageName === "goober" ||
              packageName === "sonner"
            ) {
              return "ui-vendor"
            }

            if (
              packageName === "react" ||
              packageName === "react-dom" ||
              packageName === "scheduler"
            ) {
              return "react-vendor"
            }

            if (packageName === "zustand") {
              return "state-vendor"
            }

            if (
              packageName === "seroval" ||
              packageName === "seroval-plugins" ||
              packageName === "detect-node-es"
            ) {
              return
            }

            return `vendor-${packageName.replace("@", "").replace("/", "-")}`
          }

          if (id.includes("/src/client/")) {
            return "generated-api"
          }

          if (id.includes("/src/systems/data_governance/template/")) {
            return "template-core"
          }
        },
      },
    },
  },
  server: {
    proxy: {
      "/api/v1/dg/business-fields": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/archive-types": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/ocr-models": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/ocr": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/v1/dg/archive": {
        target: "http://localhost:8002",
        changeOrigin: true,
      },
      "/api/v1/dg/audit-logs": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/data-sources": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/data-source-sqls": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/dg/statistics": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/v1/dg/alerts": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/v1/dg/events": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/v1/auth": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/admin": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/users": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/rbac": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api/v1/menus": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
})
