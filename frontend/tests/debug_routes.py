"""
调试脚本：测试不同的URL变体
"""
from playwright.sync_api import sync_playwright


TEST_EMAIL = "admin@bdc-aiop.local"
TEST_PASSWORD = "admin123"


def debug_url_variants():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        print("1. 登录...")
        page.goto("http://localhost:5173/login")
        page.wait_for_load_state("networkidle")
        page.fill('input[name="username"]', TEST_EMAIL)
        page.fill('input[name="password"]', TEST_PASSWORD)
        page.click('button:has-text("登录")')
        page.wait_for_timeout(3000)

        # 测试不同URL
        urls_to_test = [
            "/data-governance/template",
            "/data-governance/template/",
            "/data-governance/template/new",
        ]

        for url in urls_to_test:
            print(f"\n2. 测试 URL: {url}")
            page.goto(f"http://localhost:5173{url}")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(3000)

            print(f"   当前 URL: {page.url}")

            body_text = page.locator('body').inner_text()

            # 检查关键内容
            if "OCR 模板验证" in body_text:
                print("   ✅ 找到 'OCR 模板验证'")
            if "新建模板" in body_text:
                print("   ✅ 找到 '新建模板'")
            if "买卖合同" in body_text:
                print("   ✅ 找到 '买卖合同' (模板数据)")

        context.close()
        browser.close()


if __name__ == "__main__":
    debug_url_variants()
