from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # Track responses
    responses = []
    page.on("response", lambda r: responses.append(f"{r.status} {r.url}") if "/api/v1/" in r.url else None)

    print("=== Step 1: Login ===")
    page.goto("http://localhost:5173/login")
    page.wait_for_load_state("networkidle")
    page.fill('input[data-testid="email-input"]', "admin")
    page.fill('input[data-testid="password-input"]', "admin123")
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)
    print(f"URL after login: {page.url}")

    # Check token
    token = page.evaluate("localStorage.getItem('access_token')")
    print(f"Token stored: {'Yes' if token else 'No'}")
    if token:
        print(f"Token preview: {token[:50]}...")

    # Check for API calls
    print("\n=== Step 2: API Responses ===")
    for r in responses:
        print(f"  {r}")

    # Try to access admin page
    print("\n=== Step 3: Access /admin ===")
    page.goto("http://localhost:5173/admin")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)
    print(f"URL after accessing /admin: {page.url}")

    # Take screenshot
    page.screenshot(path="/tmp/admin_page.png", full_page=True)
    print("Screenshot saved to /tmp/admin_page.png")

    browser.close()
