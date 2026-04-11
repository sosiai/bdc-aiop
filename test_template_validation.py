from playwright.sync_api import sync_playwright
import time

def test_template_validation():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Login first
        print("1. Login...")
        page.goto('http://localhost:5173')
        page.wait_for_load_state('networkidle')
        time.sleep(2)

        page.fill('input[name="username"]', 'admin')
        page.fill('input[name="password"]', 'admin123')
        page.click('button[type="submit"]')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        print("   Logged in")

        # Navigate to template list page first
        print("2. Navigate to template list...")
        page.goto('http://localhost:5173/data-governance/ocr/template')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        page.screenshot(path='/tmp/template_list.png', full_page=True)
        print("   Template list page loaded")

        # Find template rows
        rows = page.locator('tbody tr, [class*="row"]').all()
        print(f"   Found {len(rows)} rows")

        # Look for any clickable template link
        links = page.locator('a[href*="template"], button:has-text("验证")').all()
        print(f"   Found {len(links)} template/verify links")
        for link in links[:5]:
            print(f"     - {link.inner_text()[:50]}")

        # Find "验证" buttons
        verify_btns = page.locator('button:has-text("验证")').all()
        if verify_btns:
            print(f"   Clicking '验证' button...")
            verify_btns[0].click()
            page.wait_for_load_state('networkidle')
            time.sleep(3)
            page.screenshot(path='/tmp/after_verify_click.png', full_page=True)
            print("   After clicking verify")

        # Navigate directly to validation with a template ID
        print("3. Navigate directly to validation page...")
        # Try to get a template ID from the list
        page.goto('http://localhost:5173/data-governance/ocr/template/validation?templateId=28')
        page.wait_for_load_state('networkidle')
        time.sleep(5)
        page.screenshot(path='/tmp/validation_direct.png', full_page=True)
        print("   Direct validation page loaded")

        # Check for validation components
        components = ['档案选择', '字段配置', '模型设置', '执行提取', '查看结果', '选择档案']
        for comp in components:
            count = page.locator(f'text={comp}').count()
            if count > 0:
                print(f"   '{comp}': FOUND")

        browser.close()
        print("Done!")

if __name__ == "__main__":
    test_template_validation()