import { defineConfig, devices } from "@playwright/test"

export default defineConfig({
  testDir: "./tests",
  testIgnore: "**/*.test.ts",
  fullyParallel: false,
  retries: 0,
  reporter: [["html"], ["json"]],
  use: {
    baseURL: process.env.PW_BASE_URL || "http://localhost:5174",
    trace: "on-first-retry",
  },
  projects: [
    { name: "setup", testMatch: /.*\.setup\.ts/ },
    {
      name: "chrome-real",
      use: {
        ...devices["Desktop Chrome"],
        channel: "chrome",
      },
      dependencies: ["setup"],
    },
  ],
})
