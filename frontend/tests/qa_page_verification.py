#!/usr/bin/env python3
"""Playwright QA page verification for BDC-AIOP frontend."""

import sys
import time
from playwright.sync_api import sync_playwright

BASE = "http://localhost:5173"
results = []


def test_page(page, url: str, name: str, checks: list) -> dict:
    print(f"\n=== Testing: {name} ===")
    print(f"URL: {url}")
    try:
        response = page.goto(url, wait_until="networkidle", timeout=15000)
        status = response.status if response else None
        print(f"HTTP Status: {status}")

        body_text = page.evaluate("() => document.body?.innerText?.substring(0, 500) || '(empty)'")
        print(f"Body preview: {repr(body_text[:200])}")

        title = page.title()
        print(f"Title: {title}")

        check_results = []
        for selector, label in checks:
            el = page.query_selector(selector)
            found = el is not None
            print(f"  [{'FOUND' if found else 'MISSING'}] {label} (selector: {selector})")
            if found:
                try:
                    text = el.inner_text()
                    print(f"           -> text: {repr(text[:100])}")
                except Exception:
                    pass
            check_results.append({"label": label, "found": found})

        passed = (status == 200) and all(r["found"] for r in check_results)
        return {"name": name, "url": url, "status": status, "title": title,
                "body_preview": body_text[:200], "checks": check_results, "passed": passed}
    except Exception as exc:
        print(f"ERROR: {exc}")
        return {"name": name, "url": url, "status": "ERROR", "error": str(exc), "passed": False}


def test_sidebar(page, base_url: str) -> dict:
    print(f"\n=== Testing: Sidebar Navigation ===")
    try:
        page.goto(base_url, wait_until="networkidle", timeout=15000)
        # Look for sidebar in various common locations
        sidebar_text = page.evaluate("""
            () => {
                const el = document.querySelector('aside')
                    || document.querySelector('[class*="sidebar"]')
                    || document.querySelector('[class*="Sidebar"]')
                    || document.querySelector('nav');
                return el ? el.innerText.substring(0, 800) : '(no sidebar found)';
            }
        """)
        print(f"Sidebar text preview: {repr(sidebar_text[:400])}")

        # Also check for menu link presence
        menu_links = page.query_selector_all('a[href*="admin"], a[href*="data-governance"], nav a')
        print(f"Nav/menu links found: {len(menu_links)}")
        for link in menu_links[:10]:
            try:
                href = link.get_attribute("href") or ""
                text = link.inner_text() or ""
                if text.strip():
                    print(f"  Link: {href} -> {repr(text.strip()[:50])}")
            except Exception:
                pass

        has_content = len(sidebar_text) > 20
        has_nav = (
            sidebar_text and (
                ("用户" in sidebar_text) or ("管理" in sidebar_text) or
                ("系统" in sidebar_text) or ("数据" in sidebar_text) or
                ("角色" in sidebar_text) or (" governance" in sidebar_text.lower())
            )
        )
        passed = has_content and has_nav

        return {
            "name": "Sidebar Navigation",
            "url": base_url,
            "status": 200,
            "body_preview": sidebar_text[:200],
            "checks": [
                {"label": "Sidebar has content", "found": has_content},
                {"label": "Sidebar has menu items", "found": has_nav},
            ],
            "passed": passed
        }
    except Exception as exc:
        print(f"ERROR: {exc}")
        return {"name": "Sidebar Navigation", "url": base_url, "status": "ERROR",
                "error": str(exc), "passed": False}


def get_token():
    """Fetch a fresh access token from the API."""
    import urllib.request, json
    req = urllib.request.Request(
        "http://localhost:8000/api/v1/auth/login",
        data=json.dumps({"username": "admin", "password": "admin123"}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())["access_token"]


def main():
    token = get_token()
    print(f"Obtained access token: {token[:20]}...")

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(
                executable_path="/usr/bin/chromium" if sys.platform == "darwin" else None,
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
            )
        except Exception:
            print("System chromium not found, using default playwright browser")
            browser = p.chromium.launch(
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
            )

        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(f"PAGE ERROR: {err}"))

        # Inject auth token into localStorage so the app considers us logged in
        page.goto(f"{BASE}/login", wait_until="domcontentloaded", timeout=15000)
        page.evaluate(f"""
            () => {{
                localStorage.setItem('access_token', '{token}');
            }}
        """)
        # Also set a dummy user to avoid redirects on /me calls
        page.evaluate("""
            () => {
                localStorage.setItem('current_user', JSON.stringify({
                    id: 1, username: 'admin', nickname: 'Administrator',
                    is_superuser: true, is_active: true
                }));
            }
        """)
        print("Auth token injected into localStorage")

        # TC1: User Management (route is /admin/ with trailing slash)
        results.append(test_page(page, f"{BASE}/admin/", "User Management", [
            ("table", "User data table"),
            ("th", "Table header"),
            ("tbody tr", "Table rows (tbody tr)"),
        ]))

        # TC2: Role Management
        results.append(test_page(page, f"{BASE}/admin/roles", "Role Management", [
            ("table", "Role data table"),
            ("th", "Table header"),
            ("tbody tr", "Table rows (tbody tr)"),
        ]))

        # TC3: User Group
        results.append(test_page(page, f"{BASE}/data-governance/user/group", "User Group", [
            ("table", "Group data table"),
            ("th", "Table header"),
            ("tbody tr", "Table rows (tbody tr)"),
        ]))

        # TC4: Sidebar
        results.append(test_sidebar(page, f"{BASE}/admin/users"))

        browser.close()

    # Print summary
    print("\n\n========== SUMMARY ==========")
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    failed = total - passed

    for r in results:
        icon = "[PASS]" if r["passed"] else "[FAIL]"
        print(f"{icon} {r['name']} ({r['url']})")
        if not r["passed"]:
            if "error" in r:
                print(f"     ERROR: {r['error']}")
            elif "checks" in r:
                for c in r["checks"]:
                    if not c["found"]:
                        print(f"     MISSING: {c['label']}")

    print(f"\nTotal: {total} | Passed: {passed} | Failed: {failed}")

    if console_errors:
        print(f"\n--- Console Errors ({len(console_errors)}) ---")
        for e in console_errors[:10]:
            print(f"  {e}")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
