from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # Track failed requests
    failed_requests = []
    page.on("response", lambda response: failed_requests.append(response) if response.status >= 400 else None)

    print("Navigating to login page...")
    page.goto("http://localhost:5173/login")
    page.wait_for_load_state("networkidle")

    # Fill in login form
    page.fill('input[data-testid="email-input"]', "admin")
    page.fill('input[data-testid="password-input"]', "admin123")
    page.click('button[type="submit"]')

    # Wait for navigation
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(3000)

    print("\nFailed requests (status >= 400):")
    for r in failed_requests:
        print(f"  {r.status} - {r.url}")

    # Check localStorage for token
    token = page.evaluate("localStorage.getItem('access_token')")
    print(f"\nToken in localStorage: {token[:50]}... if token else 'No token'")

    print(f"\nCurrent URL: {page.url}")

    browser.close()
