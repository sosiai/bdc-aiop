"""
Deep debug: capture login page HTML + network requests + response after submit.
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

BASE_URL = "http://localhost:5173"
SCREENSHOT_DIR = Path("/Users/chris/claudecode/workspace/bdc_aiop/qa_screensshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

# Username is 'admin' (from init_test_data.sql), not the email
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        all_responses = []

        def on_resp(resp):
            all_responses.append(f"{resp.status} {resp.url}")

        page.on("response", on_resp)

        print("=== Login page ===")
        await page.goto(f"{BASE_URL}/login", wait_until="domcontentloaded", timeout=15000)
        await page.screenshot(path=str(SCREENSHOT_DIR / "login_debug.png"), full_page=False)

        # Show labels for each input
        inputs = await page.query_selector_all("form input")
        print(f"  Found {len(inputs)} inputs in form")
        for i, inp in enumerate(inputs):
            inp_id = await inp.get_attribute("id")
            inp_ph = await inp.get_attribute("placeholder")
            label_sel = f"label[for='{inp_id}']"
            label = await page.query_selector(label_sel)
            label_text = await label.inner_text() if label else "(no label)"
            print(f"  Input[{i}]: id={inp_id} placeholder={inp_ph} label='{label_text}'")

        # Fill using username 'admin'
        await inputs[0].fill(ADMIN_USERNAME)
        await inputs[1].fill(ADMIN_PASSWORD)

        print(f"\n--- Submitting login (username={ADMIN_USERNAME}) ---")
        # Collect API responses around submit
        before = len(all_responses)
        await page.click("button:has-text('登录')")
        await page.wait_for_timeout(3000)

        after_responses = all_responses[before:]
        auth_responses = [r for r in after_responses if "auth" in r.lower() or "login" in r.lower()]
        print("Auth-related responses after submit:")
        for r in auth_responses:
            print(f"  {r}")

        print(f"\nCurrent URL after submit: {page.url}")
        await page.screenshot(path=str(SCREENSHOT_DIR / "login_after_submit.png"), full_page=False)

        # Get any visible error messages
        errors = await page.query_selector_all("[class*='error'], [class*='Error'], [class*='invalid']")
        for err in errors:
            txt = await err.inner_text()
            if txt.strip():
                print(f"  Visible error: {txt.strip()}")

        print(f"\n--- All responses after submit ---")
        for r in after_responses:
            print(f"  {r}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
