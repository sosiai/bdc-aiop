"""
调试测试 - 检查页面实际内容
"""

from playwright.sync_api import sync_playwright
import time


def debug_pages():
    print("=" * 60)
    print("调试测试 - 检查页面实际内容")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            # 登录
            print("\n1. 登录...")
            page.goto("http://localhost:5173/login")
            page.wait_for_load_state("networkidle")
            page.fill('input[name="username"]', "admin")
            page.fill('input[name="password"]', "admin123")
            page.click('button[type="submit"]')
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            print("   登录成功")

            # 检查业务字段页
            print("\n2. 业务字段页...")
            page.goto("http://localhost:5173/data-governance/field")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 '公开': {'公开' in content}")
            print(f"   页面包含 '私有': {'私有' in content}")
            print(f"   页面包含 '筛选': {'筛选' in content or 'filter' in content.lower()}")

            # 截图
            page.screenshot(path="/tmp/field.png", full_page=True)
            print("   已保存截图到 /tmp/field.png")

            # 检查档案页
            print("\n3. 档案列表页...")
            page.goto("http://localhost:5173/data-governance/archive")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 'checkbox': {'checkbox' in content.lower()}")
            print(f"   页面包含 '批量': {'批量' in content}")

            page.screenshot(path="/tmp/archive.png", full_page=True)
            print("   已保存截图到 /tmp/archive.png")

            # 检查预警页
            print("\n4. 预警规则页...")
            page.goto("http://localhost:5173/data-governance/alert")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 'Bell': {'bell' in content.lower() or '铃' in content}")
            print(f"   页面包含 '预警': {'预警' in content}")

            page.screenshot(path="/tmp/alert.png", full_page=True)
            print("   已保存截图到 /tmp/alert.png")

            # 检查审计日志页
            print("\n5. 审计日志页...")
            page.goto("http://localhost:5173/data-governance/audit")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 '审计': {'审计' in content}")
            print(f"   页面包含 'Audit': {'audit' in content.lower()}")

            page.screenshot(path="/tmp/audit.png", full_page=True)
            print("   已保存截图到 /tmp/audit.png")

            # 检查用户组页
            print("\n6. 用户组页...")
            page.goto("http://localhost:5173/data-governance/user/group")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 '用户组': {'用户组' in content}")
            print(f"   页面包含 'UserGroup': {'usergroup' in content.lower()}")

            page.screenshot(path="/tmp/user-group.png", full_page=True)
            print("   已保存截图到 /tmp/user-group.png")

            # 检查统计页
            print("\n7. 统计页...")
            page.goto("http://localhost:5173/data-governance/statistics")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 'recharts': {'recharts' in content.lower()}")
            print(f"   页面包含 'chart': {'chart' in content.lower()}")

            page.screenshot(path="/tmp/statistics.png", full_page=True)
            print("   已保存截图到 /tmp/statistics.png")

            # 检查模板列表页
            print("\n8. 模板列表页...")
            page.goto("http://localhost:5173/data-governance/template")
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            content = page.content()
            print(f"   页面包含 '版本历史': {'版本历史' in content}")
            print(f"   页面包含 'History': {'history' in content.lower()}")

            page.screenshot(path="/tmp/template.png", full_page=True)
            print("   已保存截图到 /tmp/template.png")

            # 检查任务详情页
            print("\n9. 任务详情页...")
            page.goto("http://localhost:5173/data-governance/ocr/tasks")
            page.wait_for_load_state("networkidle")
            time.sleep(2)

            # 点击第一个任务
            first_task = page.locator('table tbody tr').first
            if first_task.count() > 0:
                first_task.click()
                page.wait_for_load_state("networkidle")
                time.sleep(2)

                content = page.content()
                print(f"   页面包含 '重试': {'重试' in content}")
                print(f"   页面包含 'Retry': {'retry' in content.lower()}")

                page.screenshot(path="/tmp/task-detail.png", full_page=True)
                print("   已保存截图到 /tmp/task-detail.png")

        except Exception as e:
            print(f"\n异常: {e}")
            import traceback
            traceback.print_exc()

        finally:
            browser.close()

    print("\n" + "=" * 60)
    print("调试完成")
    print("=" * 60)


if __name__ == "__main__":
    debug_pages()
