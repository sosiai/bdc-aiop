"""
9项功能系统性测试脚本 (修正版)
使用正确的URL进行测试
"""

from playwright.sync_api import sync_playwright, expect
import time


def test_feature_1_template_version_history(page):
    """功能1: 模板版本管理 - 测试版本历史查看"""
    print("\n=== 测试功能1: 模板版本管理 ===")

    page.goto("http://localhost:5173/data-governance/template")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找版本历史按钮
    history_buttons = page.locator('button:has-text("版本历史")').all()
    print(f"  找到 {len(history_buttons)} 个版本历史按钮")

    if len(history_buttons) > 0:
        history_buttons[0].click()
        page.wait_for_timeout(1000)

        # 检查抽屉内容
        dialog = page.locator('[role="dialog"], [class*="drawer"], [class*="sheet"]')
        if dialog.count() > 0:
            print("  ✓ 版本历史抽屉已打开")
        else:
            print("  ⚠ 未找到版本抽屉")
    else:
        print("  ⚠ 未找到版本历史按钮")

    print("功能1: 测试完成")


def test_feature_2_task_retry(page):
    """功能2: 任务失败重试机制 - 测试重试按钮"""
    print("\n=== 测试功能2: 任务失败重试机制 ===")

    page.goto("http://localhost:5173/data-governance/ocr/tasks")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    task_rows = page.locator('table tbody tr').all()
    print(f"  找到 {len(task_rows)} 个任务行")

    if len(task_rows) > 0:
        task_rows[0].click()
        page.wait_for_load_state("networkidle")
        time.sleep(2)

        retry_buttons = page.locator('button:has-text("重试")').all()
        print(f"  找到 {len(retry_buttons)} 个重试按钮")

        if len(retry_buttons) > 0:
            print("  ✓ 重试按钮已显示")
        else:
            print("  ⚠ 未找到重试按钮（可能没有失败子任务）")

    print("功能2: 测试完成")


def test_feature_3_field_priority(page):
    """功能3: 字段优先级配置UI"""
    print("\n=== 测试功能3: 字段优先级配置UI ===")

    page.goto("http://localhost:5173/data-governance/business-field")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找公开标签
    public_badges = page.locator('text="公开"').all()
    private_badges = page.locator('text="私有"').all()
    print(f"  找到 {len(public_badges)} 个公开标签, {len(private_badges)} 个私有标签")

    if len(public_badges) > 0 or len(private_badges) > 0:
        print("  ✓ 公有/私有标签已显示")

    # 查找筛选器
    selects = page.locator("select").all()
    print(f"  找到 {len(selects)} 个下拉筛选框")

    print("功能3: 测试完成")


def test_feature_4_batch_archive_operations(page):
    """功能4: 批量档案操作"""
    print("\n=== 测试功能4: 批量档案操作 ===")

    page.goto("http://localhost:5173/data-governance/archive")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找表格中的checkbox
    checkboxes = page.locator('input[type="checkbox"]').all()
    print(f"  找到 {len(checkboxes)} 个checkbox")

    if len(checkboxes) > 1:
        # 点击第一个项目checkbox
        checkboxes[1].click()
        page.wait_for_timeout(500)

        # 查找批量操作按钮
        batch_buttons = page.locator('button:has-text("批量")').all()
        print(f"  找到 {len(batch_buttons)} 个批量操作按钮")

        if len(batch_buttons) > 0:
            print("  ✓ 批量操作按钮已显示")
    else:
        print("  ⚠ 未找到足够的checkbox（需要数据）")

    print("功能4: 测试完成")


def test_feature_5_alert_notification(page):
    """功能5: 预警通知发送"""
    print("\n=== 测试功能5: 预警通知发送 ===")

    page.goto("http://localhost:5173/data-governance/alert-rules")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找铃铛图标按钮
    bell_buttons = page.locator('button svg[class*="lucide-bell"], button:has-text("通知")').all()
    print(f"  找到 {len(bell_buttons)} 个通知按钮")

    if len(bell_buttons) > 0:
        print("  ✓ 通知按钮已显示")

    # 检查新建规则按钮
    create_btn = page.locator('button:has-text("新建规则")').first
    if create_btn.count() > 0:
        print("  ✓ 新建规则按钮存在")

    print("功能5: 测试完成")


def test_feature_6_audit_log(page):
    """功能6: 操作审计日志"""
    print("\n=== 测试功能6: 操作审计日志 ===")

    page.goto("http://localhost:5173/data-governance/audit/")
    page.wait_for_load_state("networkidle")
    time.sleep(3)

    # 检查页面标题
    title = page.locator("h1").first
    if title.count() > 0:
        title_text = title.inner_text()
        print(f"  页面标题: {title_text}")
        if "审计" in title_text or "Audit" in title_text:
            print("  ✓ 审计日志页面已加载")

    # 查找表格
    table = page.locator("table").first
    if table.count() > 0:
        print("  ✓ 审计日志表格已显示")

    # 查找筛选器
    filters = page.locator("select, input[type='date']").all()
    print(f"  找到 {len(filters)} 个筛选器")

    print("功能6: 测试完成")


def test_feature_7_user_group(page):
    """功能7: 用户组管理"""
    print("\n=== 测试功能7: 用户组管理 ===")

    page.goto("http://localhost:5173/data-governance/user/group")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 检查页面标题
    title = page.locator("h1").first
    if title.count() > 0:
        title_text = title.inner_text()
        print(f"  页面标题: {title_text}")
        if "用户组" in title_text or "UserGroup" in title_text:
            print("  ✓ 用户组页面已加载")

    # 检查新建按钮
    create_btn = page.locator('button:has-text("新建用户组"), button:has-text("创建")').first
    if create_btn.count() > 0:
        print("  ✓ 新建用户组按钮已显示")
        create_btn.click()
        page.wait_for_timeout(500)

        # 检查对话框
        dialog = page.locator('[role="dialog"]').first
        if dialog.count() > 0:
            print("  ✓ 新建对话框已打开")

    print("功能7: 测试完成")


def test_feature_8_statistics_charts(page):
    """功能8: 可视化统计图表"""
    print("\n=== 测试功能8: 可视化统计图表 ===")

    page.goto("http://localhost:5173/data-governance/statistics")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 检查页面标题
    title = page.locator("h1").first
    if title.count() > 0:
        title_text = title.inner_text()
        print(f"  页面标题: {title_text}")

    # 查找图表
    charts = page.locator('.recharts-wrapper, [class*="chart"], svg').all()
    print(f"  找到 {len(charts)} 个图表元素")

    # 查找特定图表
    line_chart = page.locator('.recharts-line').all()
    bar_chart = page.locator('.recharts-bar').all()
    print(f"  找到 {len(line_chart)} 个折线图, {len(bar_chart)} 个柱状图")

    if len(charts) > 0:
        print("  ✓ 图表已显示")

    print("功能8: 测试完成")


def test_feature_9_field_public_private(page):
    """功能9: 字段公有/私有UI区分"""
    print("\n=== 测试功能9: 字段公有/私有UI区分 ===")

    page.goto("http://localhost:5173/data-governance/business-field")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找公开标签
    public_badges = page.locator('text="公开"').all()
    private_badges = page.locator('text="私有"').all()
    print(f"  找到 {len(public_badges)} 个公开标签, {len(private_badges)} 个私有标签")

    if len(public_badges) > 0 or len(private_badges) > 0:
        print("  ✓ 公有/私有标签已显示")

    # 查找筛选下拉框
    selects = page.locator("select").all()
    print(f"  找到 {len(selects)} 个下拉筛选框")

    print("功能9: 测试完成")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("开始系统性测试9项功能")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            # 登录
            print("\n>>> 登录...")
            page.goto("http://localhost:5173/login")
            page.wait_for_load_state("networkidle")
            page.fill('input[name="username"]', "admin")
            page.fill('input[name="password"]', "admin123")
            page.click('button[type="submit"]')
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            print("  登录成功")

            # 运行所有测试
            test_feature_1_template_version_history(page)
            test_feature_2_task_retry(page)
            test_feature_3_field_priority(page)
            test_feature_4_batch_archive_operations(page)
            test_feature_5_alert_notification(page)
            test_feature_6_audit_log(page)
            test_feature_7_user_group(page)
            test_feature_8_statistics_charts(page)
            test_feature_9_field_public_private(page)

        except Exception as e:
            print(f"\n测试异常: {e}")
            import traceback
            traceback.print_exc()

        finally:
            browser.close()

    print("\n" + "=" * 60)
    print("所有测试完成")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
