"""
QA Test: Debug login page structure first, then run full page tests.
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
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            ignore_https_errors=True,
        )
        page = await context.new_page()

        print("=== Navigating to login page ===")
        await page.goto(f"{BASE_URL}/login", wait_until="domcontentloaded", timeout=15000)
        await page.screenshot(path=str(SCREENSHOT_DIR / "login_page_raw.png"), full_page=False)
        print(f"Screenshot saved: {SCREENSHOT_DIR / 'login_page_raw.png'}")
        print(f"URL: {page.url}")
        print(f"Title: {page.title()}")

        # Dump all input elements
        inputs = await page.query_selector_all("input")
        print(f"\n--- Found {len(inputs)} input elements ---")
        for i, inp in enumerate(inputs):
            tag = await inp.evaluate("el => el.outerHTML")
            print(f"  [{i}] {tag[:200]}")

        # Dump all button elements
        buttons = await page.query_selector_all("button")
        print(f"\n--- Found {len(buttons)} button elements ---")
        for i, btn in enumerate(buttons):
            txt = await btn.inner_text()
            tag = await btn.evaluate("el => el.outerHTML")
            print(f"  [{i}] text='{txt}' | {tag[:150]}")

        # Dump main form
        forms = await page.query_selector_all("form")
        print(f"\n--- Found {len(forms)} form elements ---")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
