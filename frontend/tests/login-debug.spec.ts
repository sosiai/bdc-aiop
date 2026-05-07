import { test, expect } from '@playwright/test';

test('debug login flow', async ({ page }) => {
  // Setup debugging
  page.on('console', msg => console.log('Browser console:', msg.text()));
  page.on('request', req => console.log('Request:', req.url()));
  page.on('response', res => console.log('Response:', res.status(), res.url()));
  
  await page.goto('/login');
  console.log('Login page URL:', page.url());
  
  // Fill form
  await page.getByTestId('email-input').fill('admin@example.com');
  await page.getByTestId('password-input').fill('admin123');
  
  // Click and wait
  await page.getByRole('button', { name: '登录' }).click();
  
  // Wait for navigation
  await page.waitForTimeout(5000);
  console.log('After login URL:', page.url());
  
  // Check token
  const token = await page.evaluate(() => localStorage.getItem('access_token'));
  console.log('Has token:', !!token);
  
  // If successful, navigate to create page
  if (token) {
    await page.goto('/data-governance/ocr/tasks/create');
    await page.waitForTimeout(3000);
    console.log('Create page URL:', page.url());
    
    // Take screenshot
    await page.screenshot({ path: 'test-results/ocr-create-page.png', fullPage: true });
  }
});
