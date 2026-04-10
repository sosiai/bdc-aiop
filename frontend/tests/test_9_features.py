"""
9项功能系统性测试脚本
测试所有实现的功能：模板版本管理、任务失败重试、字段优先级、批量档案操作、预警通知、审计日志、用户组管理、统计图表、字段公有私有
"""

from playwright.sync_api import sync_playwright, expect
import time


def test_feature_1_template_version_history(page):
    """功能1: 模板版本管理 - 测试版本历史查看"""
    print("\n=== 测试功能1: 模板版本管理 ===")

    # 登录
    page.goto("http://localhost:5173/login")
    page.wait_for_load_state("networkidle")
    page.fill('input[name="username"]', "admin")
    page.fill('input[name="password"]', "admin123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")
    time.sleep(1)

    # 进入模板列表页
    page.goto("http://localhost:5173/data-governance/template")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找版本历史按钮
    history_buttons = page.locator('button:has-text("版本历史")').all()
    print(f"  找到 {len(history_buttons)} 个版本历史按钮")

    if len(history_buttons) > 0:
        # 点击第一个版本历史按钮
        history_buttons[0].click()
        page.wait_for_timeout(1000)

        # 检查是否打开版本历史抽屉/对话框
        sheet = page.locator('[role="dialog"], .sheet, [class*="sheet"]')
        if sheet.count() > 0:
            print("  ✓ 版本历史抽屉已打开")
        else:
            print("  ⚠ 未找到版本历史抽屉")

    print("功能1: 模板版本管理 - 测试完成")


def test_feature_2_task_retry(page):
    """功能2: 任务失败重试机制 - 测试重试按钮"""
    print("\n=== 测试功能2: 任务失败重试机制 ===")

    # 进入任务列表页
    page.goto("http://localhost:5173/data-governance/ocr/tasks")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找任务详情入口
    task_rows = page.locator('table tbody tr').all()
    print(f"  找到 {len(task_rows)} 个任务行")

    if len(task_rows) > 0:
        # 点击第一个任务进入详情
        task_rows[0].click()
        page.wait_for_load_state("networkidle")
        time.sleep(2)

        # 查找重试按钮
        retry_buttons = page.locator('button:has-text("重试")').all()
        print(f"  找到 {len(retry_buttons)} 个重试按钮")

        if len(retry_buttons) > 0:
            print("  ✓ 重试按钮已显示")
        else:
            print("  ⚠ 未找到重试按钮（可能没有失败子任务）")

    print("功能2: 任务失败重试机制 - 测试完成")


def test_feature_3_field_priority(page):
    """功能3: 字段优先级配置UI"""
    print("\n=== 测试功能3: 字段优先级配置UI ===")

    # 进入业务字段页
    page.goto("http://localhost:5173/data-governance/field")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找优先级相关按钮（上下箭头）
    priority_buttons = page.locator('button[aria-label*="priority"], button[aria-label*="优先级"], button svg.lucide-arrow-up, button svg.lucide-arrow-down').all()
    print(f"  找到 {len(priority_buttons)} 个优先级按钮")

    # 查找公开/私有筛选
    public_filter = page.locator('select:has-text("公开"), select:has-text("私有"), [class*="Select"]').all()
    print(f"  找到 {len(public_filter)} 个筛选器")

    # 查找公开/私有标签
    public_badges = page.locator('text="公开"').all()
    private_badges = page.locator('text="私有"').all()
    print(f"  找到 {len(public_badges)} 个公开标签, {len(private_badges)} 个私有标签")

    if len(public_badges) > 0 or len(private_badges) > 0:
        print("  ✓ 公有/私有标签已显示")

    print("功能3: 字段优先级配置UI - 测试完成")


def test_feature_4_batch_archive_operations(page):
    """功能4: 批量档案操作"""
    print("\n=== 测试功能4: 批量档案操作 ===")

    # 进入档案列表页
    page.goto("http://localhost:5173/data-governance/archive")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找复选框
    checkboxes = page.locator('input[type="checkbox"]').all()
    print(f"  找到 {len(checkboxes)} 个复选框")

    if len(checkboxes) > 1:  # 全选 + 至少一个项目
        # 点击第一个项目复选框
        checkboxes[1].click()
        page.wait_for_timeout(500)

        # 查找批量操作按钮
        batch_delete = page.locator('button:has-text("批量删除")').first
        batch_download = page.locator('button:has-text("批量下载")').first

        if batch_delete.count() > 0 or batch_download.count() > 0:
            print("  ✓ 批量操作按钮已显示")
        else:
            print("  ⚠ 未找到批量操作按钮")

    print("功能4: 批量档案操作 - 测试完成")


def test_feature_5_alert_notification(page):
    """功能5: 预警通知发送"""
    print("\n=== 测试功能5: 预警通知发送 ===")

    # 进入预警规则页
    page.goto("http://localhost:5173/data-governance/alert")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找测试通知按钮（铃铛图标）
    notify_buttons = page.locator('button svg.lucide-bell, button:has-text("测试通知")').all()
    print(f"  找到 {len(notify_buttons)} 个测试通知按钮")

    if len(notify_buttons) > 0:
        print("  ✓ 测试通知按钮已显示")

    print("功能5: 预警通知发送 - 测试完成")


def test_feature_6_audit_log(page):
    """功能6: 操作审计日志"""
    print("\n=== 测试功能6: 操作审计日志 ===")

    # 进入审计日志页
    page.goto("http://localhost:5173/data-governance/audit")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 检查页面标题
    title = page.locator("h1:has-text('审计'), h1:has-text('Audit')").first
    if title.count() > 0:
        print("  ✓ 审计日志页面已加载")

    # 查找表格
    table = page.locator("table").first
    if table.count() > 0:
        print("  ✓ 审计日志表格已显示")

    # 查找筛选器
    filters = page.locator('select, input[type="date"]').all()
    print(f"  找到 {len(filters)} 个筛选器")

    print("功能6: 操作审计日志 - 测试完成")


def test_feature_7_user_group(page):
    """功能7: 用户组管理"""
    print("\n=== 测试功能7: 用户组管理 ===")

    # 进入用户组页
    page.goto("http://localhost:5173/data-governance/user/group")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 检查页面标题
    title = page.locator("h1:has-text('用户组'), h1:has-text('UserGroup')").first
    if title.count() > 0:
        print("  ✓ 用户组页面已加载")

    # 查找新建按钮
    create_btn = page.locator('button:has-text("新建用户组"), button:has-text("创建")').first
    if create_btn.count() > 0:
        print("  ✓ 新建用户组按钮已显示")
        create_btn.click()
        page.wait_for_timeout(500)

        # 检查对话框
        dialog = page.locator('[role="dialog"]').first
        if dialog.count() > 0:
            print("  ✓ 新建对话框已打开")

    # 查找表格
    table = page.locator("table").first
    if table.count() > 0:
        print("  ✓ 用户组表格已显示")

    print("功能7: 用户组管理 - 测试完成")


def test_feature_8_statistics_charts(page):
    """功能8: 可视化统计图表"""
    print("\n=== 测试功能8: 可视化统计图表 ===")

    # 进入统计页
    page.goto("http://localhost:5173/data-governance/statistics")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找图表容器
    charts = page.locator('.recharts-wrapper, [class*="chart"], svg.recharts-surface').all()
    print(f"  找到 {len(charts)} 个图表")

    # 查找任务趋势折线图
    line_chart = page.locator('.recharts-linechart, [class*="LineChart"]').first
    if line_chart.count() > 0:
        print("  ✓ 任务趋势折线图已显示")

    # 查找档案类型柱状图
    bar_chart = page.locator('.recharts-barchart, [class*="BarChart"]').first
    if bar_chart.count() > 0:
        print("  ✓ 档案类型柱状图已显示")

    print("功能8: 可视化统计图表 - 测试完成")


def test_feature_9_field_public_private(page):
    """功能9: 字段公有/私有UI区分"""
    print("\n=== 测试功能9: 字段公有/私有UI区分 ===")

    # 进入业务字段页
    page.goto("http://localhost:5173/data-governance/field")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 查找公开/私有标签
    public_badges = page.locator('text="公开"').all()
    private_badges = page.locator('text="私有"').all()
    print(f"  找到 {len(public_badges)} 个公开标签, {len(private_badges)} 个私有标签")

    if len(public_badges) > 0 or len(private_badges) > 0:
        print("  ✓ 公有/私有标签已显示")

    # 查找筛选下拉框
    selects = page.locator("select").all()
    print(f"  找到 {len(selects)} 个下拉筛选框")

    print("功能9: 字段公有/私有UI区分 - 测试完成")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("开始系统性测试9项功能")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            # 1. 模板版本管理
            test_feature_1_template_version_history(page)

            # 2. 任务失败重试
            test_feature_2_task_retry(page)

            # 3. 字段优先级配置UI
            test_feature_3_field_priority(page)

            # 4. 批量档案操作
            test_feature_4_batch_archive_operations(page)

            # 5. 预警通知发送
            test_feature_5_alert_notification(page)

            # 6. 操作审计日志
            test_feature_6_audit_log(page)

            # 7. 用户组管理
            test_feature_7_user_group(page)

            # 8. 可视化统计图表
            test_feature_8_statistics_charts(page)

            # 9. 字段公有/私有UI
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
