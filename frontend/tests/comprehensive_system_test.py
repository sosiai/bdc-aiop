"""
BDC-AIOP 系统功能全面测试 (最终版)
测试范围: OCR模板、OCR任务、档案文件、业务字段、档案类型

测试凭证: admin / admin123
"""

import time
from datetime import datetime
from playwright.sync_api import sync_playwright, expect

# 测试配置
BASE_URL = "http://localhost:5173"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

# 测试结果收集
test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "errors": [],
    "tests": []
}


def log_test(name, status, message=""):
    """记录测试结果"""
    test_results["total"] += 1
    test_results["tests"].append({
        "name": name,
        "status": status,
        "message": message,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    if status == "PASS":
        test_results["passed"] += 1
        print(f"   ✅ {name}: {message}")
    else:
        test_results["failed"] += 1
        test_results["errors"].append({"test": name, "message": message})
        print(f"   ❌ {name}: {message}")


def login(page):
    """登录函数"""
    print("   执行登录...")
    page.goto(f"{BASE_URL}/login")
    page.wait_for_load_state("networkidle")

    # 填写登录表单
    page.fill('input[data-testid="email-input"]', TEST_USERNAME)
    page.fill('input[data-testid="password-input"]', TEST_PASSWORD)
    page.click('button[type="submit"]')

    # 等待登录完成
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)

    # 验证登录成功
    current_url = page.url
    if "/login" not in current_url:
        print("   ✅ 登录成功")
        return True
    else:
        print("   ❌ 登录失败")
        return False


def test_01_login():
    """测试登录功能"""
    print("\n[测试 01] 登录功能")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            page.goto(f"{BASE_URL}/login")
            page.wait_for_load_state("networkidle")

            # 检查登录表单元素
            email_input = page.locator('input[data-testid="email-input"]')
            password_input = page.locator('input[data-testid="password-input"]')
            submit_button = page.locator('button[type="submit"]')

            if email_input.is_visible() and password_input.is_visible() and submit_button.is_visible():
                log_test("登录页面元素检查", "PASS", "所有表单元素可见")
            else:
                log_test("登录页面元素检查", "FAIL", "部分表单元素不可见")

            # 执行登录
            if login(page):
                log_test("用户登录", "PASS", "登录成功，跳转到首页")
            else:
                log_test("用户登录", "FAIL", "登录失败")

        except Exception as e:
            log_test("用户登录", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_02_business_field():
    """测试业务字段管理"""
    print("\n[测试 02] 业务字段管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            # 登录
            login(page)

            # 访问业务字段页面
            print("   访问业务字段页面...")
            page.goto(f"{BASE_URL}/data-governance/business-field")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面标题
            if page.locator("text=业务字段").first.is_visible():
                log_test("业务字段页面访问", "PASS", "页面正常加载")
            else:
                log_test("业务字段页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("业务字段表格", "PASS", "表格可见")
            else:
                log_test("业务字段表格", "FAIL", "表格不可见")

            # 检查新建字段按钮
            new_button = page.get_by_role("button", name="新建字段")
            if new_button.is_visible():
                log_test("新建字段按钮", "PASS", "按钮可见")

                # 点击新建
                new_button.click()
                page.wait_for_timeout(1500)

                # 检查弹窗标题
                dialog_title = page.locator('role=dialog >> text=新建字段')
                if dialog_title.is_visible():
                    log_test("新建字段弹窗", "PASS", "弹窗正常打开")
                else:
                    log_test("新建字段弹窗", "FAIL", "弹窗未打开")

                # 关闭弹窗
                close_btn = page.locator('button[aria-label="Close"]')
                if close_btn.is_visible():
                    close_btn.click()
                    page.wait_for_timeout(500)
            else:
                log_test("新建字段按钮", "FAIL", "按钮不可见")

        except Exception as e:
            log_test("业务字段管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_03_archive_type():
    """测试档案类型管理"""
    print("\n[测试 03] 档案类型管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问档案类型页面
            print("   访问档案类型页面...")
            page.goto(f"{BASE_URL}/data-governance/archive-type")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面标题
            if page.locator("text=档案类型").first.is_visible():
                log_test("档案类型页面访问", "PASS", "页面正常加载")
            else:
                log_test("档案类型页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("档案类型表格", "PASS", "表格可见")

                # 获取行数
                rows = page.locator("table tbody tr")
                row_count = rows.count()
                log_test("档案类型数据", "PASS", f"共 {row_count} 条记录")
            else:
                log_test("档案类型表格", "FAIL", "表格不可见")

        except Exception as e:
            log_test("档案类型管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_04_ocr_template():
    """测试OCR模板管理"""
    print("\n[测试 04] OCR模板管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问OCR模板页面
            print("   访问OCR模板页面...")
            page.goto(f"{BASE_URL}/data-governance/template")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面标题
            if page.locator("text=OCR模板").first.is_visible():
                log_test("OCR模板页面访问", "PASS", "页面正常加载")
            else:
                log_test("OCR模板页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("OCR模板表格", "PASS", "表格可见")

                # 获取行数
                rows = page.locator("table tbody tr")
                row_count = rows.count()
                log_test("OCR模板数据", "PASS", f"共 {row_count} 条记录")
            else:
                log_test("OCR模板表格", "FAIL", "表格不可见")

            # 检查新建模板按钮
            new_button = page.locator('button:has-text("新建模板")')
            if new_button.is_visible():
                log_test("新建模板按钮", "PASS", "按钮可见")
            else:
                log_test("新建模板按钮", "FAIL", "按钮不可见")

        except Exception as e:
            log_test("OCR模板管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_05_ocr_task():
    """测试OCR任务管理"""
    print("\n[测试 05] OCR任务管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问OCR任务页面
            print("   访问OCR任务页面...")
            page.goto(f"{BASE_URL}/data-governance/ocr/tasks")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            if page.locator("text=OCR任务").first.is_visible():
                log_test("OCR任务页面访问", "PASS", "页面正常加载")
            else:
                log_test("OCR任务页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("OCR任务表格", "PASS", "表格可见")

                # 获取行数
                rows = page.locator("table tbody tr")
                row_count = rows.count()
                log_test("OCR任务数据", "PASS", f"共 {row_count} 条记录")
            else:
                log_test("OCR任务表格", "FAIL", "表格不可见")

            # 检查新建任务按钮
            new_button = page.locator('a:has-text("新建任务")')
            if new_button.is_visible():
                log_test("新建任务按钮", "PASS", "按钮可见")
            else:
                log_test("新建任务按钮", "FAIL", "按钮不可见")

        except Exception as e:
            log_test("OCR任务管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_06_archive_file():
    """测试档案文件管理"""
    print("\n[测试 06] 档案文件管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问档案文件页面
            print("   访问档案文件页面...")
            page.goto(f"{BASE_URL}/data-governance/archive")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            if page.locator("text=档案文件").first.is_visible():
                log_test("档案文件页面访问", "PASS", "页面正常加载")
            else:
                log_test("档案文件页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("档案文件表格", "PASS", "表格可见")
            else:
                log_test("档案文件表格", "FAIL", "表格不可见")

        except Exception as e:
            log_test("档案文件管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_07_data_source():
    """测试数据源配置"""
    print("\n[测试 07] 数据源配置")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问数据源页面
            print("   访问数据源页面...")
            page.goto(f"{BASE_URL}/data-governance/data-source")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            if page.locator("text=数据源").first.is_visible():
                log_test("数据源页面访问", "PASS", "页面正常加载")
            else:
                log_test("数据源页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("数据源表格", "PASS", "表格可见")

                # 获取行数
                rows = page.locator("table tbody tr")
                row_count = rows.count()
                log_test("数据源数据", "PASS", f"共 {row_count} 条记录")
            else:
                log_test("数据源表格", "FAIL", "表格不可见")

            # 检查新建按钮
            new_button = page.get_by_role("button", name="新建数据源")
            if new_button.is_visible():
                log_test("新建数据源按钮", "PASS", "按钮可见")

                # 点击新建
                new_button.click()
                page.wait_for_timeout(1500)

                # 检查弹窗
                dialog = page.locator('role=dialog')
                if dialog.is_visible():
                    log_test("新建数据源弹窗", "PASS", "弹窗正常打开")

                    # 关闭弹窗
                    close_btn = page.locator('button[aria-label="Close"]')
                    if close_btn.is_visible():
                        close_btn.click()
                        page.wait_for_timeout(500)
                else:
                    log_test("新建数据源弹窗", "FAIL", "弹窗未打开")
            else:
                log_test("新建数据源按钮", "FAIL", "按钮不可见")

        except Exception as e:
            log_test("数据源配置", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_08_interface_config():
    """测试接口配置"""
    print("\n[测试 08] 接口配置")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问接口配置页面
            print("   访问接口配置页面...")
            page.goto(f"{BASE_URL}/data-governance/interface-config")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            if page.locator("text=接口配置").first.is_visible():
                log_test("接口配置页面访问", "PASS", "页面正常加载")
            else:
                log_test("接口配置页面访问", "FAIL", "页面加载异常")

            # 检查表格
            table = page.locator("table")
            if table.is_visible():
                log_test("接口配置表格", "PASS", "表格可见")

                # 获取行数
                rows = page.locator("table tbody tr")
                row_count = rows.count()
                log_test("接口配置数据", "PASS", f"共 {row_count} 条记录")
            else:
                log_test("接口配置表格", "FAIL", "表格不可见")

            # 检查新建按钮
            new_button = page.get_by_role("button", name="新建接口")
            if new_button.is_visible():
                log_test("新建接口按钮", "PASS", "按钮可见")

                # 点击新建
                new_button.click()
                page.wait_for_timeout(1500)

                # 检查弹窗
                dialog = page.locator('role=dialog')
                if dialog.is_visible():
                    log_test("新建接口弹窗", "PASS", "弹窗正常打开")

                    # 关闭弹窗
                    close_btn = page.locator('button[aria-label="Close"]')
                    if close_btn.is_visible():
                        close_btn.click()
                        page.wait_for_timeout(500)
                else:
                    log_test("新建接口弹窗", "FAIL", "弹窗未打开")
            else:
                log_test("新建接口按钮", "FAIL", "按钮不可见")

        except Exception as e:
            log_test("接口配置", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_09_template_validation():
    """测试模板验证页面"""
    print("\n[测试 09] 模板验证页面")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问模板验证页面 - 使用正确的路由
            print("   访问模板验证页面...")
            page.goto(f"{BASE_URL}/data-governance/template-validation")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(3000)

            # 获取页面内容
            page_content = page.content()

            # 检查页面是否包含模板验证相关内容
            if "OCR" in page_content or "模板" in page_content:
                log_test("模板验证页面访问", "PASS", "页面正常加载")
            else:
                log_test("模板验证页面访问", "FAIL", "页面加载异常")

        except Exception as e:
            log_test("模板验证页面", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_10_conflict_management():
    """测试冲突管理页面"""
    print("\n[测试 10] 冲突管理")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问冲突管理页面
            print("   访问冲突管理页面...")
            page.goto(f"{BASE_URL}/data-governance/conflict")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            page_content = page.content()
            if "冲突" in page_content or "conflict" in page_content.lower():
                log_test("冲突管理页面访问", "PASS", "页面正常加载")
            else:
                log_test("冲突管理页面访问", "FAIL", "页面加载异常")

        except Exception as e:
            log_test("冲突管理", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_11_statistics():
    """测试统计看板"""
    print("\n[测试 11] 统计看板")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问统计页面
            print("   访问统计页面...")
            page.goto(f"{BASE_URL}/data-governance/statistics")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            page_content = page.content()
            if "统计" in page_content or "statistics" in page_content.lower():
                log_test("统计页面访问", "PASS", "页面正常加载")
            else:
                # 可能路由不存在
                log_test("统计页面访问", "FAIL", "页面加载异常或路由不存在")

        except Exception as e:
            log_test("统计看板", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def test_12_homepage():
    """测试首页"""
    print("\n[测试 12] 首页")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            login(page)

            # 访问首页
            print("   访问首页...")
            page.goto(BASE_URL)
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # 检查页面
            page_content = page.content()
            if "Welcome" in page_content or "首页" in page_content or "主页" in page_content:
                log_test("首页访问", "PASS", "首页正常加载")
            else:
                log_test("首页访问", "FAIL", "首页加载异常")

        except Exception as e:
            log_test("首页", "FAIL", f"异常: {str(e)}")
        finally:
            context.close()
            browser.close()


def generate_report():
    """生成测试报告"""
    print("\n" + "=" * 70)
    print("BDC-AIOP 系统功能测试报告")
    print("=" * 70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试地址: {BASE_URL}")
    print("-" * 70)
    print(f"总测试数: {test_results['total']}")
    print(f"通过: {test_results['passed']} ✅")
    print(f"失败: {test_results['failed']} ❌")
    if test_results['total'] > 0:
        print(f"通过率: {test_results['passed'] / test_results['total'] * 100:.1f}%")
    print("-" * 70)

    if test_results["errors"]:
        print("\n失败详情:")
        for i, error in enumerate(test_results["errors"], 1):
            print(f"  {i}. {error['test']}: {error['message']}")

    print("\n详细结果:")
    print("-" * 70)
    for test in test_results["tests"]:
        status_icon = "✅" if test["status"] == "PASS" else "❌"
        print(f"  {status_icon} [{test['timestamp']}] {test['name']}: {test['message']}")

    print("\n" + "=" * 70)

    # 保存报告到文件
    report_path = f"/tmp/bdc_aiop_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("BDC-AIOP 系统功能测试报告\n")
        f.write("=" * 70 + "\n")
        f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"测试地址: {BASE_URL}\n")
        f.write("-" * 70 + "\n")
        f.write(f"总测试数: {test_results['total']}\n")
        f.write(f"通过: {test_results['passed']} ✅\n")
        f.write(f"失败: {test_results['failed']} ❌\n")
        if test_results['total'] > 0:
            f.write(f"通过率: {test_results['passed'] / test_results['total'] * 100:.1f}%\n")
        f.write("-" * 70 + "\n")
        if test_results["errors"]:
            f.write("\n失败详情:\n")
            for i, error in enumerate(test_results["errors"], 1):
                f.write(f"  {i}. {error['test']}: {error['message']}\n")
        f.write("\n详细结果:\n")
        f.write("-" * 70 + "\n")
        for test in test_results["tests"]:
            status_icon = "✅" if test["status"] == "PASS" else "❌"
            f.write(f"  {status_icon} [{test['timestamp']}] {test['name']}: {test['message']}\n")

    print(f"\n报告已保存到: {report_path}")
    print("=" * 70)

    return test_results["failed"] == 0


def main():
    print("=" * 70)
    print("BDC-AIOP 系统功能全面测试")
    print("=" * 70)
    print(f"测试目标: {BASE_URL}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 执行所有测试
    test_01_login()
    test_02_business_field()
    test_03_archive_type()
    test_04_ocr_template()
    test_05_ocr_task()
    test_06_archive_file()
    test_07_data_source()
    test_08_interface_config()
    test_09_template_validation()
    test_10_conflict_management()
    test_11_statistics()
    test_12_homepage()

    # 生成报告
    success = generate_report()

    if success:
        print("\n🎉 所有测试通过!")
    else:
        print("\n⚠️ 部分测试失败，请查看上述报告")

    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
