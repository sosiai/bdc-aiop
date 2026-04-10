"""
QA Test: Verify admin/user management pages load correctly via Playwright.
Tests: /admin/users, /admin/roles, /data-governance/user/group
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright, ConsoleMessage, Error as PlaywrightError

BASE_URL = "http://localhost:5173"

PAGES = [
    ("User Management", f"{BASE_URL}/admin/users"),
    ("Role Management", f"{BASE_URL}/admin/roles"),
    ("User Group",      f"{BASE_URL}/data-governance/user/group"),
]

SCREENSHOT_DIR = Path("/Users/chris/claudecode/workspace/bdc_aiop/qa_screensshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

ADMIN_EMAIL    = "admin"      # login page uses "用户名" (username), not email
ADMIN_PASSWORD = "admin123"


def sanitize(name: str) -> str:
    return name.lower().replace(" ", "_")


async def login(page) -> bool:
    """Navigate to login, fill credentials, submit, return True if we leave /login."""
    await page.goto(f"{BASE_URL}/login", wait_until="domcontentloaded", timeout=15000)
    await page.screenshot(path=str(SCREENSHOT_DIR / "login_page.png"), full_page=False)

    # The two form inputs are bare <input> elements — select by nth-of-type within the form
    inputs = await page.query_selector_all("form input")
    print(f"  Found {len(inputs)} inputs in form")
    if len(inputs) < 2:
        print(f"  FAIL: expected 2 inputs, got {len(inputs)}")
        return False

    # First input = 用户名 (username), second input = 密码
    await inputs[0].fill(ADMIN_EMAIL)    # "admin" — reused variable, value is username
    await inputs[1].fill(ADMIN_PASSWORD)

    # Click the submit (登录) button
    await page.click("button:has-text('登录')")
    print("  Clicked login button, waiting for redirect...")

    # Wait up to 10 s for URL to leave /login
    try:
        await page.wait_for_url(lambda url: "/login" not in url, timeout=10000)
        print(f"  Login OK — now at: {page.url}")
        return True
    except Exception:
        print(f"  Login did not redirect. Current URL: {page.url}")
        # Save error screenshot
        try:
            await page.screenshot(path=str(SCREENSHOT_DIR / "login_failure.png"), full_page=False)
        except Exception:
            pass
        return False


async def test_page(page, name: str, url: str) -> dict:
    console_errors  = []
    page_errors_msg = []

    def on_console(msg):
        if msg.type == "error":
            console_errors.append(msg.text)

    def on_page_error(err):
        page_errors_msg.append(str(err))

    page.on("console", on_console)
    page.on("pageerror", on_page_error)

    result = {
        "name": name,
        "url": url,
        "status": "unknown",
        "http_status": None,
        "final_url": None,
        "title": None,
        "screenshot": None,
        "body_text": None,
        "sidebar_items": [],
        "console_errors": [],
        "page_errors": [],
    }

    try:
        resp = await page.goto(url, wait_until="networkidle", timeout=15000)
        result["http_status"] = resp.status if resp else None
        result["final_url"] = page.url
        result["title"] = await page.title()

        await page.screenshot(path=str(SCREENSHOT_DIR / f"{sanitize(name)}.png"), full_page=True)
        result["screenshot"] = str(SCREENSHOT_DIR / f"{sanitize(name)}.png")

        result["body_text"] = (await page.inner_text("body"))[:300].replace("\n", " ").strip()

        # Extract sidebar items
        for sel in ['[class*="sidebar"]', '[class*="menu"]', "nav", "aside"]:
            el = await page.query_selector(sel)
            if el:
                txt = (await el.inner_text())[:500]
                result["sidebar_items"] = [
                    l.strip() for l in txt.split("\n")
                    if l.strip() and len(l.strip()) < 60
                ][:20]
                break

        # Status logic
        if result["http_status"] == 404:
            result["status"] = "404_ERROR"
        elif "/login" in (result["final_url"] or ""):
            result["status"] = "REDIRECTED_TO_LOGIN"
        elif "404" in (result["title"] or "") or "404" in (result["body_text"] or ""):
            result["status"] = "PAGE_SHOWS_404"
        elif page_errors_msg:
            result["status"] = "LOADED_WITH_PAGE_ERRORS"
        elif console_errors:
            result["status"] = "LOADED_WITH_CONSOLE_ERRORS"
        else:
            result["status"] = "OK"

        result["console_errors"] = console_errors
        result["page_errors"]    = page_errors_msg

    except PlaywrightError as e:
        result["status"] = "NAVIGATION_ERROR"
        result["page_errors"].append(str(e))
        try:
            await page.screenshot(path=str(SCREENSHOT_DIR / f"{sanitize(name)}_error.png"), full_page=True)
        except Exception:
            pass

    return result


async def main():
    print("=" * 70)
    print("QA Test: Admin & User Management Pages")
    print("=" * 70)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            ignore_https_errors=True,
        )
        page = await context.new_page()

        print("\n=== LOGIN ===")
        if not await login(page):
            print("Login failed — aborting.")
            await browser.close()
            sys.exit(2)

        results = []
        for name, url in PAGES:
            print(f"\n--- Testing: {name} ---")
            p2 = await context.new_page()
            res = await test_page(p2, name, url)
            results.append(res)
            await p2.close()

        await browser.close()

    # ── Report ────────────────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("DETAILED RESULTS")
    print("=" * 70)

    for r in results:
        icon = "PASS" if r["status"] == "OK" else "FAIL"
        print(f"\n[{icon}] {r['name']}")
        print(f"  URL        : {r['url']}")
        print(f"  Final URL  : {r['final_url']}")
        print(f"  HTTP Status: {r['http_status']}")
        print(f"  Title      : {r['title']}")
        print(f"  Status     : {r['status']}")
        if r["screenshot"]:
            print(f"  Screenshot : {r['screenshot']}")
        if r["sidebar_items"]:
            print(f"  Sidebar    : {r['sidebar_items'][:8]}")
        if r["body_text"]:
            print(f"  Body text  : {r['body_text'][:200]}")
        if r["console_errors"]:
            print(f"  Console ERR ({len(r['console_errors'])}): {r['console_errors'][0][:150]}")
        if r["page_errors"]:
            print(f"  Page ERR   : {r['page_errors'][0][:150]}")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    passed = sum(1 for r in results if r["status"] == "OK")
    failed = len(results) - passed

    for r in results:
        icon = "PASS" if r["status"] == "OK" else "FAIL"
        print(f"  [{icon}] {r['name']:<20} | {r['status']} | HTTP {r['http_status']}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")
    print(f"Screenshots: {SCREENSHOT_DIR}")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    asyncio.run(main())
