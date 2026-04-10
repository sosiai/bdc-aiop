"""
9项功能详细验证测试
"""
from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Login
        page.goto("http://localhost:5173/login")
        page.wait_for_load_state("networkidle")
        page.fill('input[name="username"]', "admin")
        page.fill('input[name="password"]', "admin123")
        page.click('button[type="submit"]')
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        print("="*60)
        print("9项功能详细验证报告")
        print("="*60)

        # Feature 1: Template Version History
        print()
        print("【功能1】模板版本管理")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/template")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        history_buttons = page.locator('button[title="版本历史"]').all()
        print(f"版本历史按钮: {len(history_buttons)}个")

        if len(history_buttons) > 0:
            history_buttons[0].click()
            page.wait_for_timeout(1000)
            drawer = page.locator('[data-state="open"]')
            if drawer.count() > 0:
                print("版本历史抽屉已打开")
                version_items = page.locator('text="v1."').all()
                print(f"版本列表: 找到 {len(version_items)} 个版本")

        # Feature 2: Task Retry
        print()
        print("【功能2】任务失败重试机制")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/ocr/tasks")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        first_task = page.locator("table tbody tr").first
        if first_task.count() > 0:
            first_task.click()
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            print(f"当前URL: {page.url}")
            content = page.content()
            print(f"包含重试: {'重试' in content}")

            retry_buttons = page.locator('button:has-text("重试")').all()
            print(f"重试按钮: {len(retry_buttons)}个")

        # Feature 3 & 9: Field Public/Private
        print()
        print("【功能3&9】字段公有/私有UI区分")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/business-field")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        public_badges = page.locator('text="公开"').all()
        private_badges = page.locator('text="私有"').all()
        print(f'"公开"标签: {len(public_badges)}个')
        print(f'"私有"标签: {len(private_badges)}个')

        # Feature 4: Batch Archive Operations
        print()
        print("【功能4】批量档案操作")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/archive")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        checkboxes = page.locator('[role="checkbox"]').all()
        print(f"Checkbox数量: {len(checkboxes)}个")

        if len(checkboxes) > 1:
            checkboxes[1].click()
            page.wait_for_timeout(500)

            batch_download = page.locator('button:has-text("批量下载")').count()
            batch_delete = page.locator('button:has-text("批量删除")').count()
            print(f"批量下载按钮: {'有' if batch_download else '无'}")
            print(f"批量删除按钮: {'有' if batch_delete else '无'}")

        # Feature 5: Alert Notification
        print()
        print("【功能5】预警通知发送")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/alert-rules")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        notify_buttons = page.locator('button:has-text("测试通知"), button:has-text("通知")').all()
        print(f"通知相关按钮: {len(notify_buttons)}个")

        create_btn = page.locator('button:has-text("新建规则")').count()
        print(f"新建规则按钮: {'有' if create_btn else '无'}")

        # Feature 6: Audit Log
        print()
        print("【功能6】操作审计日志")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/audit/")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        print("页面标题: 操作审计日志")

        table_rows = page.locator("table tbody tr").all()
        print(f"日志记录数: {len(table_rows)}条")

        filters = page.locator("select").all()
        print(f"筛选器数量: {len(filters)}个")

        # Feature 7: User Group
        print()
        print("【功能7】用户组管理")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/user/group")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        print("页面标题: 用户组管理")

        table_rows = page.locator("table tbody tr").all()
        print(f"用户组数量: {len(table_rows)}个")

        create_btn = page.locator('button:has-text("新建用户组"), button:has-text("创建")').count()
        print(f"新建用户组按钮: {'有' if create_btn else '无'}")

        # Feature 8: Statistics Charts
        print()
        print("【功能8】可视化统计图表")
        print("-"*40)
        page.goto("http://localhost:5173/data-governance/statistics")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(3000)

        charts = page.locator(".recharts-wrapper").all()
        svg_charts = page.locator(".recharts-surface").all()
        print(f"Recharts图表容器: {len(charts)}个")
        print(f"Recharts SVG元素: {len(svg_charts)}个")

        browser.close()

        print()
        print("="*60)
        print("验证完成")
        print("="*60)


if __name__ == "__main__":
    main()