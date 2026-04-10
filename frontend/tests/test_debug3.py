"""
调试测试 - 使用正确的URL测试
"""

from playwright.sync_api import sync_playwright
import time


def debug_pages():
    print("=" * 60)
    print("调试测试 - 使用正确的URL")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # 登录
        print("\n1. 登录...")
        page.goto("http://localhost:5173/login")
        page.wait_for_load_state("networkidle")
        page.fill('input[name="username"]', "admin")
        page.fill('input[name="password"]', "admin123")
        page.click('button[type="submit"]')
        page.wait_for_load_state("networkidle")
        time.sleep(2)

        # 检查预警规则页 (正确URL)
        print("\n2. 预警规则页 (正确URL: /data-governance/alert-rules)...")
        page.goto("http://localhost:5173/data-governance/alert-rules")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        buttons = page.locator("button").all()
        print(f"   页面有 {len(buttons)} 个按钮")
        for i, btn in enumerate(buttons[:15]):
            text = btn.inner_text().strip()
            if text:
                print(f"      按钮{i}: {text[:50]}")

        # 检查审计日志页 (正确URL，带尾部斜杠)
        print("\n3. 审计日志页 (正确URL: /data-governance/audit/)...")
        page.goto("http://localhost:5173/data-governance/audit/")
        page.wait_for_load_state("networkidle")
        time.sleep(3)
        print(f"   当前URL: {page.url}")

        headings = page.locator("h1, h2, h3").all()
        print(f"   找到 {len(headings)} 个标题")
        for h in headings[:5]:
            print(f"      {h.inner_text()[:50]}")

        # 检查用户组页 (正确URL)
        print("\n4. 用户组页 (正确URL: /data-governance/user/group)...")
        page.goto("http://localhost:5173/data-governance/user/group")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        headings = page.locator("h1, h2, h3").all()
        print(f"   找到 {len(headings)} 个标题")
        for h in headings[:5]:
            print(f"      {h.inner_text()[:50]}")

        # 检查业务字段页
        print("\n5. 业务字段页...")
        page.goto("http://localhost:5173/data-governance/business-field")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        headings = page.locator("h1, h2, h3").all()
        print(f"   找到 {len(headings)} 个标题")
        for h in headings[:5]:
            print(f"      {h.inner_text()[:50]}")

        # 打印页面文本前500字符
        body_text = page.locator("body").inner_text()[:500]
        print(f"   页面文本: {body_text}")

        # 检查档案页
        print("\n6. 档案列表页...")
        page.goto("http://localhost:5173/data-governance/archive")
        page.wait_for_load_state("networkidle")
        time.sleep(2)

        # 打印所有按钮文本
        buttons = page.locator("button").all()
        print(f"   页面有 {len(buttons)} 个按钮")
        for i, btn in enumerate(buttons[:15]):
            text = btn.inner_text().strip()
            if text:
                print(f"      按钮{i}: {text[:50]}")

        # 检查input[type=checkbox]
        checkboxes = page.locator("input[type='checkbox']").all()
        print(f"   找到 {len(checkboxes)} 个checkbox")

        browser.close()

    print("\n" + "=" * 60)
    print("调试完成")
    print("=" * 60)


if __name__ == "__main__":
    debug_pages()
