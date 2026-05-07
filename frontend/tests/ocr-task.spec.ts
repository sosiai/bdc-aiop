import { expect, test } from "@playwright/test"

/**
 * OCR 任务管理 E2E 测试
 * 验证任务列表、创建、详情查看等 UI 功能和交互
 */

// 使用已存储的认证状态
test.describe("OCR 任务管理", () => {
  test.use({ storageState: "playwright/.auth/user.json" })

  test("任务列表页面可访问并显示正确元素", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks")

    // 验证页面标题
    await expect(page.getByText("OCR 任务")).toBeVisible()

    // 验证新建按钮
    await expect(page.getByRole("link", { name: "新建任务" })).toBeVisible()

    // 验证筛选区域 - 使用 columnheader 定位
    await expect(page.getByRole("columnheader", { name: "任务ID" })).toBeVisible()
    await expect(page.getByRole("columnheader", { name: "任务类型" })).toBeVisible()
    await expect(page.getByRole("columnheader", { name: "状态" })).toBeVisible()
    await expect(page.getByRole("columnheader", { name: "进度" })).toBeVisible()
  })

  test("新建任务页面显示正确表单", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks/new")

    // 验证页面标题
    await expect(page.getByText("OCR 任务创建")).toBeVisible()

    // 验证表单元素存在
    await expect(page.getByText("任务配置")).toBeVisible()
    await expect(page.getByText("任务类型")).toBeVisible()

    // 验证按钮
    await expect(page.getByRole("button", { name: "取消" })).toBeVisible()
    await expect(page.getByRole("button", { name: "创建任务" })).toBeVisible()
  })

  test("分页数量选择器可用", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks")

    // 点击分页数量选择
    const pageSizeSelect = page.getByRole("combobox").filter({ hasText: /条\/页/ })
    if (await pageSizeSelect.isVisible()) {
      await pageSizeSelect.click()
      await expect(page.getByRole("option", { name: "20条/页" })).toBeVisible()
      await expect(page.getByRole("option", { name: "50条/页" })).toBeVisible()
    }
  })

  test("状态筛选可用", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks")

    // 点击状态筛选
    const statusSelect = page.getByRole("combobox").first()
    if (await statusSelect.isVisible()) {
      await statusSelect.click()
      await expect(page.getByRole("option", { name: "处理中" })).toBeVisible()
      await expect(page.getByRole("option", { name: "已完成" })).toBeVisible()
      await expect(page.getByRole("option", { name: "失败" })).toBeVisible()
    }
  })

  test("可以导航到任务详情", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks")

    // 查找查看按钮
    const viewButton = page.getByRole("button", { name: "查看" }).first()
    if (await viewButton.isVisible()) {
      await viewButton.click()
      await expect(page.getByText("任务详情")).toBeVisible()
      await expect(page.getByText("任务信息")).toBeVisible()
    }
  })

  test("批量选择功能", async ({ page }) => {
    await page.goto("/data-governance/ocr/tasks")

    // 查找表格中的复选框
    const checkbox = page.locator("table tbody input[type='checkbox']").first()
    if (await checkbox.isVisible()) {
      await checkbox.click()
      // 应该显示已选标签
      await expect(page.getByText(/已选 \d+/)).toBeVisible()
    }
  })
})
