"""
调试测试 - 检查页面实际URL和内容
"""

from playwright.sync_api import sync_playwright
import time


def debug_pages():
    print("=" * 60)
    print("调试测试 - 检查页面实际URL和内容")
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
        print(f"   当前URL: {page.url}")

        # 检查业务字段页
        print("\n2. 业务字段页...")
        page.goto("http://localhost:5173/data-governance/field")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")
        print(f"   URL包含field: {'field' in page.url}")

        # 检查档案页
        print("\n3. 档案列表页...")
        page.goto("http://localhost:5173/data-governance/archive")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        # 打印页面中的所有按钮文本
        buttons = page.locator("button").all()
        print(f"   页面有 {len(buttons)} 个按钮")
        for i, btn in enumerate(buttons[:10]):
            text = btn.inner_text().strip()
            if text:
                print(f"      按钮{i}: {text[:50]}")

        # 检查预警页
        print("\n4. 预警规则页...")
        page.goto("http://localhost:5173/data-governance/alert")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        buttons = page.locator("button").all()
        print(f"   页面有 {len(buttons)} 个按钮")
        for i, btn in enumerate(buttons[:10]):
            text = btn.inner_text().strip()
            if text:
                print(f"      按钮{i}: {text[:50]}")

        # 检查审计日志页
        print("\n5. 审计日志页...")
        page.goto("http://localhost:5173/data-governance/audit")
        page.wait_for_load_state("networkidle")
        time.sleep(3)  # 给更多时间加载
        print(f"   当前URL: {page.url}")

        # 获取页面文本内容前500字符
        body_text = page.locator("body").inner_text()[:500]
        print(f"   页面文本前500字符: {body_text}")

        # 打印所有heading
        headings = page.locator("h1, h2, h3").all()
        print(f"   找到 {len(headings)} 个标题")
        for h in headings[:5]:
            print(f"      {h.inner_text()[:50]}")

        # 检查统计页
        print("\n6. 统计页...")
        page.goto("http://localhost:5173/data-governance/statistics")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        # 打印所有heading
        headings = page.locator("h1, h2, h3").all()
        print(f"   找到 {len(headings)} 个标题")
        for h in headings[:5]:
            print(f"      {h.inner_text()[:50]}")

        # 查找recharts相关元素
        recharts = page.locator("[class*='recharts'], .recharts-wrapper").all()
        print(f"   找到 {len(recharts)} 个recharts元素")

        # 检查模板页
        print("\n7. 模板页...")
        page.goto("http://localhost:5173/data-governance/template")
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        print(f"   当前URL: {page.url}")

        buttons = page.locator("button").all()
        print(f"   页面有 {len(buttons)} 个按钮")
        for i, btn in enumerate(buttons[:15]):
            text = btn.inner_text().strip()
            if text:
                print(f"      按钮{i}: {text[:50]}")

        # 找版本历史按钮
        history = page.locator("button:has-text('版本历史')").all()
        print(f"   版本历史按钮: {len(history)}")

        browser.close()

    print("\n" + "=" * 60)
    print("调试完成")
    print("=" * 60)


if __name__ == "__main__":
    debug_pages()
