"""
Investigate the 404 console error on /data-governance/user/group
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

BASE_URL = "http://localhost:5173"
SCREENSHOT_DIR = Path("/Users/chris/claudecode/workspace/bdc_aiop/qa_screensshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        failed = []

        def on_req(req):
            pass

        def on_resp(resp):
            if resp.status >= 400:
                failed.append(f"{resp.status} {resp.url}")

        page.on("response", on_resp)

        # Login first
        await page.goto(f"{BASE_URL}/login", wait_until="domcontentloaded", timeout=15000)
        inputs = await page.query_selector_all("form input")
        await inputs[0].fill("admin")
        await inputs[1].fill("admin123")
        await page.click("button:has-text('登录')")
        await page.wait_for_url(lambda url: "/login" not in url, timeout=10000)
        print("Login OK")

        # Navigate to user group page
        await page.goto(f"{BASE_URL}/data-governance/user/group", wait_until="networkidle", timeout=15000)
        await page.screenshot(path=str(SCREENSHOT_DIR / "user_group_detail.png"), full_page=True)

        print("\nFailed resources (HTTP >= 400):")
        for f in failed:
            print(f"  {f}")

        # Also print all API responses
        all_resps = failed[:]
        def on_all_resp(resp):
            if "api" in resp.url or resp.status >= 400:
                all_resps.append(f"{resp.status} {resp.url}")

        print("\nAll API responses:")
        for r in all_resps:
            print(f"  {r}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
