import { test, expect } from '@playwright/test';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

test.describe('档案管理界面测试', () => {
  test.use({ storageState: path.join(__dirname, '../playwright/.auth/user.json') });

  test('档案批次管理界面加载', async ({ page }) => {
    await page.goto('http://localhost:5173/data-governance/archive-batch');
    await page.waitForLoadState('networkidle');

    const content = await page.content();
    const hasArchiveBatch = content.includes('档案批次') || content.includes('archive-batch');
    expect(hasArchiveBatch).toBe(true);
  });

  test('档案管理界面加载', async ({ page }) => {
    await page.goto('http://localhost:5173/data-governance/archive/');
    await page.waitForLoadState('networkidle');

    const content = await page.content();
    const hasArchive = content.includes('档案');
    expect(hasArchive).toBe(true);
  });
});
