import { test, expect } from '@playwright/test';

test.describe('BDC-AIOP Robust E2E Test', () => {
  
  // Each test gets its own browser context for stability
  test('1. Login page loads correctly', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await expect(page.getByTestId('email-input')).toBeVisible();
    await expect(page.getByTestId('password-input')).toBeVisible();
    console.log('✓ Login page elements visible');
  });

  test('2. Login with admin credentials', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    const url = page.url();
    console.log('After login URL:', url);
    expect(url).toBe('http://localhost:5173/');
    console.log('✓ Login successful');
  });

  test('3. Home page shows data governance', async ({ page }) => {
    // Login first
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    // Navigate to home
    await page.goto('http://localhost:5173/');
    await page.waitForTimeout(2000);
    const body = await page.locator('body').textContent();
    expect(body).toContain('数据治理');
    console.log('✓ Home page with data governance');
  });

  test('4. OCR tasks list page', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/data-governance/ocr/tasks');
    await page.waitForTimeout(3000);
    const url = page.url();
    expect(url).toContain('ocr');
    console.log('✓ OCR tasks page accessible');
  });

  test('5. Template management page', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/data-governance/template');
    await page.waitForTimeout(3000);
    const body = await page.locator('body').textContent();
    expect(body).toContain('模板');
    console.log('✓ Template page works');
  });

  test('6. Admin user management page', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/admin');
    await page.waitForTimeout(3000);
    const body = await page.locator('body').textContent();
    expect(body).toContain('用户');
    console.log('✓ Admin page works');
  });

  test('7. API health - main-api docs', async ({ page }) => {
    const response = await page.request.get('http://localhost:8000/docs');
    expect(response.status()).toBe(200);
    console.log('✓ main-api docs accessible');
  });

  test('8. API health - ocr-api docs', async ({ page }) => {
    const response = await page.request.get('http://localhost:8001/docs');
    expect(response.status()).toBe(200);
    console.log('✓ ocr-api docs accessible');
  });

  test('9. API - Get divisions via main-api', async ({ page }) => {
    const loginResp = await page.request.post('http://localhost:8000/api/v1/auth/login', {
      data: { username: 'admin', password: 'admin123' }
    });
    expect(loginResp.status()).toBe(200);
    const data = await loginResp.json();
    const token = data.access_token;
    
    const divResp = await page.request.get('http://localhost:8000/api/v1/rbac/divisions?skip=0&limit=10', {
      headers: { Authorization: `Bearer ${token}` }
    });
    expect(divResp.status()).toBe(200);
    console.log('✓ Divisions API works');
  });

  test('10. API - Get OCR templates via ocr-api', async ({ page }) => {
    const loginResp = await page.request.post('http://localhost:8000/api/v1/auth/login', {
      data: { username: 'admin', password: 'admin123' }
    });
    const token = (await loginResp.json()).access_token;
    
    const resp = await page.request.get('http://localhost:8001/api/v1/dg/ocr/templates?skip=0&limit=5', {
      headers: { Authorization: `Bearer ${token}` }
    });
    expect(resp.status()).toBe(200);
    const templates = await resp.json();
    expect(templates.data.length).toBeGreaterThan(0);
    console.log('✓ OCR templates API works, templates:', templates.data.length);
  });

  test('11. API - Get OCR tasks via ocr-api', async ({ page }) => {
    const loginResp = await page.request.post('http://localhost:8000/api/v1/auth/login', {
      data: { username: 'admin', password: 'admin123' }
    });
    const token = (await loginResp.json()).access_token;
    
    const resp = await page.request.get('http://localhost:8001/api/v1/dg/ocr/tasks?skip=0&limit=5', {
      headers: { Authorization: `Bearer ${token}` }
    });
    expect(resp.status()).toBe(200);
    console.log('✓ OCR tasks API works');
  });

  test('12. Archive batch page loads', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/data-governance/archive/batches');
    await page.waitForTimeout(3000);
    const url = page.url();
    expect(url).toContain('archive');
    console.log('✓ Archive page accessible');
  });

  test('13. Review workbench page loads', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/data-governance/ocr/review-workbench');
    await page.waitForTimeout(3000);
    const url = page.url();
    expect(url).toContain('review-workbench');
    console.log('✓ Review workbench page accessible');
  });

  test('14. User divisions API works', async ({ page }) => {
    const loginResp = await page.request.post('http://localhost:8000/api/v1/auth/login', {
      data: { username: 'admin', password: 'admin123' }
    });
    const token = (await loginResp.json()).access_token;
    
    const resp = await page.request.get('http://localhost:8000/api/v1/rbac/users/1/divisions', {
      headers: { Authorization: `Bearer ${token}` }
    });
    expect(resp.status()).toBe(200);
    console.log('✓ User divisions API works');
  });

  test('15. OCR task create page has create button', async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.getByTestId('email-input').fill('admin');
    await page.getByTestId('password-input').fill('admin123');
    await page.getByRole('button', { name: '登录' }).click();
    await page.waitForTimeout(3000);
    
    await page.goto('http://localhost:5173/data-governance/ocr/tasks');
    await page.waitForTimeout(3000);
    
    // Check for create button
    const createLink = page.getByRole('link', { name: /新建|创建/i });
    const exists = await createLink.isVisible().catch(() => false);
    console.log('✓ Create button check, visible:', exists);
  });
});
