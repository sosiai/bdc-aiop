"""
Test all OCR pages - standalone
"""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    console_messages = []
    page.on("console", lambda msg: console_messages.append(f"[{msg.type}] {msg.text}") if msg.type == "error" else None)

    # 登录
    page.goto('http://localhost:5173/login')
    page.wait_for_load_state('networkidle')
    page.fill('input[name="username"]', 'admin')
    page.fill('input[name="password"]', 'admin123')
    page.click('button[type="submit"]')
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(2000)
    print(f"After login: {page.url}")

    # 测试模板列表页
    page.goto('http://localhost:5173/data-governance/template')
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(2000)
    print(f"Template list: {page.url}")
    page.screenshot(path='/tmp/page1_template_list.png', full_page=True)

    # 测试新建任务页
    page.goto('http://localhost:5173/data-governance/ocr/tasks/new')
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(2000)
    print(f"New task: {page.url}")
    page.screenshot(path='/tmp/page2_new_task.png', full_page=True)

    # 测试任务列表页
    page.goto('http://localhost:5173/data-governance/ocr/tasks')
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(2000)
    print(f"Task list: {page.url}")
    page.screenshot(path='/tmp/page3_task_list.png', full_page=True)

    # 测试模板验证页
    page.goto('http://localhost:5173/data-governance/template-validation')
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(2000)
    print(f"Template validation: {page.url}")
    page.screenshot(path='/tmp/page4_validation.png', full_page=True)

    if console_messages:
        print("Console errors:")
        for msg in console_messages[:10]:
            print(f"  {msg}")
    else:
        print("No console errors")

    browser.close()
    print("Test completed")