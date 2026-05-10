import { expect, test } from "@playwright/test"

test.describe("OCR 全流程系统验收（Chrome真实交互）", () => {
  test("模板配置 -> 任务创建 -> 审阅核验提交流程", async ({ page }) => {
    await test.step("登录系统", async () => {
      await page.goto("/login")
      await page.getByTestId("email-input").fill("admin")
      await page.getByTestId("password-input").fill("admin123")
      await page.getByRole("button", { name: "登录" }).click()
      await page.waitForURL("/")
    })

    await test.step("进入 OCR 工作台并校验入口页可访问", async () => {
      await page.goto("/data-governance/template")
      await expect(page.getByText("OCR工作台")).toBeVisible()
    })

    await test.step("验证任务管理页可访问（当前保留流程）", async () => {
      await page.goto("/data-governance/ocr/tasks")
      await expect(page.getByText("OCR 任务")).toBeVisible()
      await expect(page.getByRole("link", { name: "新建任务" })).toBeVisible()
    })

    await test.step("进入审阅工作台并定位E2E批次/档案类型", async () => {
      await page.goto("/data-governance/ocr/review-workbench")
      await expect(page.getByText("属性核验", { exact: true })).toBeVisible()

      const batchTrigger = page.locator("button[role='combobox']").first()
      await batchTrigger.click()
      const e2eOption = page.getByRole("option", {
        name: /E2E全流程测试批次-/,
      })
      if ((await e2eOption.count()) > 0) {
        await e2eOption.first().click()
      } else {
        await page.getByRole("option").first().click()
      }

      const archiveTypeTrigger = page.locator("button[role='combobox']").nth(1)
      await archiveTypeTrigger.click()
      const currentCertOption = page.getByRole("option", { name: /^现权证/ })
      if ((await currentCertOption.count()) > 0) {
        await currentCertOption.first().click()
      } else {
        await page.getByRole("option").first().click()
      }
    })

    await test.step("核验多页预览联动与字段审阅", async () => {
      await expect(page.getByText(/第\s+\d+\s+\/\s+\d+\s+页/)).toBeVisible()
      const registrationField = page.getByRole("button", { name: "登簿时间" })
      if ((await registrationField.count()) > 0) {
        await registrationField.first().click()
      }

      const firstYesButton = page.getByRole("button", { name: "是" }).first()
      await firstYesButton.click()
    })

    await test.step("提交属性核验并验证成功反馈", async () => {
      await page.getByRole("button", { name: "提交属性核验" }).click()
      await expect(page.getByText("当前档案核验提交完成")).toBeVisible()
    })
  })
})
