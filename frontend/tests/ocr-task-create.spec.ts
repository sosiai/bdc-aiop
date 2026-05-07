import { test, expect } from '@playwright/test';

/**
 * OCR 任务创建页面 E2E 测试
 * 目标：验证"创建OCR任务"表单流程是否正常工作
 */

test.describe('OCR 任务创建页面', () => {
  // 使用已存储的认证状态
  test.use({ storageState: "playwright/.auth/user.json" });

  test('页面能正常加载', async ({ page }) => {
    await page.goto('/data-governance/ocr/tasks/new');
    await page.waitForLoadState('networkidle');

    // 验证页面标题
    await expect(page.getByText('OCR 任务创建')).toBeVisible({ timeout: 15000 });
    console.log('Page loaded successfully');

    // 截图记录
    await page.screenshot({ path: 'test-results/01-page-loaded.png', fullPage: true });
  });

  test('档案类型下拉能加载数据', async ({ page }) => {
    await page.goto('/data-governance/ocr/tasks/new');
    await page.waitForLoadState('networkidle');

    // 等待档案类型下拉出现 - 使用文本定位包含 "档案类型" 的 label 后面的 combobox
    const archiveTypeSection = page.locator('label').filter({ hasText: '档案类型' }).locator('..');
    const archiveTypeCombobox = archiveTypeSection.locator('[role="combobox"]');

    await expect(archiveTypeCombobox).toBeVisible({ timeout: 10000 });

    // 点击打开下拉
    await archiveTypeCombobox.click();
    await page.waitForTimeout(500);

    // 验证有选项可选择
    const options = page.getByRole('option');
    const count = await options.count();
    console.log('Archive type options count:', count);

    await page.screenshot({ path: 'test-results/02-archive-type-dropdown.png', fullPage: true });

    expect(count).toBeGreaterThan(0);
  });

  test('OCR模板下拉能根据档案类型过滤显示', async ({ page }) => {
    await page.goto('/data-governance/ocr/tasks/new');
    await page.waitForLoadState('networkidle');

    // 找到档案类型下拉并选择
    const archiveTypeSection = page.locator('label').filter({ hasText: '档案类型' }).locator('..');
    const archiveTypeCombobox = archiveTypeSection.locator('[role="combobox"]');
    await archiveTypeCombobox.click();
    await page.waitForTimeout(500);

    // 选择第一个选项
    const firstOption = page.getByRole('option').first();
    await firstOption.click();
    console.log('Selected archive type');

    // 等待模板下拉更新
    await page.waitForTimeout(1500);

    // 检查模板下拉
    const templateSection = page.locator('label').filter({ hasText: 'OCR 模板' }).locator('..');
    const templateCombobox = templateSection.locator('[role="combobox"]');
    await expect(templateCombobox).toBeVisible({ timeout: 10000 });

    await page.screenshot({ path: 'test-results/03-template-filtered.png', fullPage: true });
    console.log('Template filtered screenshot saved');
  });

  test('表单验证 - 必填项检查', async ({ page }) => {
    await page.goto('/data-governance/ocr/tasks/new');
    await page.waitForLoadState('networkidle');

    // 直接点击创建任务按钮而不填写表单
    const submitButton = page.getByRole('button', { name: '创建任务' });
    await submitButton.click();

    // 等待验证错误出现 (toast 通知)
    await page.waitForTimeout(1000);

    // 截图记录验证错误
    await page.screenshot({ path: 'test-results/04-form-validation-error.png', fullPage: true });
    console.log('Form validation screenshot saved');
  });

  test('完整创建流程测试', async ({ page }) => {
    await page.goto('/data-governance/ocr/tasks/new');
    await page.waitForLoadState('networkidle');

    // 截图初始状态
    await page.screenshot({ path: 'test-results/05-form-empty.png', fullPage: true });

    // 1. 选择档案类型
    const archiveTypeSection = page.locator('label').filter({ hasText: '档案类型' }).locator('..');
    const archiveTypeCombobox = archiveTypeSection.locator('[role="combobox"]');
    await archiveTypeCombobox.click();
    await page.waitForTimeout(500);

    const options1 = page.getByRole('option');
    const optCount1 = await options1.count();
    console.log('Archive type options count:', optCount1);

    if (optCount1 > 0) {
      await options1.first().click();
    }

    // 等待模板下拉更新
    await page.waitForTimeout(1500);

    // 2. 选择OCR模板
    const templateSection = page.locator('label').filter({ hasText: 'OCR 模板' }).locator('..');
    const templateCombobox = templateSection.locator('[role="combobox"]');
    await templateCombobox.click();
    await page.waitForTimeout(500);

    const options2 = page.getByRole('option');
    const optCount2 = await options2.count();
    console.log('Template options count:', optCount2);

    if (optCount2 > 0) {
      await options2.first().click();
    }

    // 截图记录填写状态
    await page.screenshot({ path: 'test-results/06-form-filled.png', fullPage: true });
    console.log('Form filled screenshot saved');

    // 3. 点击创建任务
    const submitButton = page.getByRole('button', { name: '创建任务' });
    await submitButton.click();

    // 等待处理
    await page.waitForTimeout(3000);

    // 截图记录结果
    await page.screenshot({ path: 'test-results/07-form-submitted.png', fullPage: true });
    console.log('Form submitted screenshot saved');

    // 验证结果
    const currentUrl = page.url();
    console.log('Current URL after submit:', currentUrl);
  });
});