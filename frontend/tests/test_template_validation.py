"""
OCR 模板验证页面测试
测试模板列表、新建模板功能
"""
from playwright.sync_api import sync_playwright, expect


# 测试凭据
TEST_EMAIL = "admin@bdc-aiop.local"
TEST_PASSWORD = "admin123"


def login(page):
    """登录函数"""
    print("   执行登录...")
    page.goto("http://localhost:5173/login")
    page.wait_for_load_state("networkidle")
    page.fill('input[name="username"]', TEST_EMAIL)
    page.fill('input[name="password"]', TEST_PASSWORD)
    page.click('button:has-text("登录")')
    page.wait_for_timeout(3000)
    print("   ✅ 登录完成")


def test_template_list_page():
    """测试模板列表页面"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        print("1. 测试模板列表页面...")
        login(page)

        page.goto("http://localhost:5173/data-governance/template")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 检查新建按钮
        print("   检查新建按钮...")
        expect(page.get_by_role("button", name="新建模板")).to_be_visible()

        # 检查表格存在
        print("   检查模板表格...")
        expect(page.get_by_role("table")).to_be_visible()

        # 检查模板数据
        print("   检查模板数据...")
        body_text = page.locator('body').inner_text()
        if "买卖合同" in body_text:
            print("   ✅ 模板列表显示正常")
        else:
            print("   ⚠️ 模板列表为空")

        context.close()
        browser.close()
        print("✅ 模板列表页面测试完成\n")


def test_new_template_page():
    """测试新建模板页面"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        print("2. 测试新建模板页面...")
        login(page)

        page.goto("http://localhost:5173/data-governance/template/new")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 检查页面标题
        print("   检查页面标题...")
        expect(page.locator("text=OCR 模板验证").first).to_be_visible()

        # 检查主要模块
        print("   检查主要模块...")
        expect(page.locator("text=档案选择").first).to_be_visible()
        expect(page.locator("text=字段设置").first).to_be_visible()
        expect(page.locator("text=模型设置").first).to_be_visible()
        expect(page.locator("text=处理结果").first).to_be_visible()
        expect(page.locator("text=保存模板").first).to_be_visible()

        # 检查字段配置存在
        print("   检查字段配置...")
        expect(page.locator("text=登记时间").first).to_be_visible()
        expect(page.locator("text=交易价格").first).to_be_visible()
        expect(page.locator("text=房屋性质").first).to_be_visible()

        # 检查模型名称
        print("   检查模型配置...")
        expect(page.locator("text=本地多模态模型").first).to_be_visible()

        # 检查保存区域
        print("   检查保存区域...")
        expect(page.locator("text=保存模板").first).to_be_visible()

        context.close()
        browser.close()
        print("✅ 新建模板页面测试完成\n")


def run_all_tests():
    print("=" * 60)
    print("OCR 模板验证页面测试套件")
    print("=" * 60)
    print()

    try:
        test_template_list_page()
        test_new_template_page()

        print("=" * 60)
        print("🎉 所有测试通过!")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()
