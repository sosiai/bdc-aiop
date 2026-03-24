import path from "node:path"
import tailwindcss from "@tailwindcss/vite"
import { tanstackRouter } from "@tanstack/router-plugin/vite"
import react from "@vitejs/plugin-react-swc"
import { defineConfig } from "vite"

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
  server: {
    proxy: {
      "/api/v1/dg/ocr": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/v1/dg/archive": {
        target: "http://localhost:8002",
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
    },
  },
})
