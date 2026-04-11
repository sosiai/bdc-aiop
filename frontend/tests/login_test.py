from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # Capture console messages
    console_messages = []
    page.on("console", lambda msg: console_messages.append(f"[{msg.type}] {msg.text}"))

    print("Navigating to login page...")
    page.goto("http://localhost:5173/login")
    page.wait_for_load_state("networkidle")

    print("Current URL:", page.url)
    print("Page title:", page.title())

    # Take screenshot of login page
    page.screenshot(path="/tmp/login_page.png", full_page=True)
    print("Screenshot saved to /tmp/login_page.png")

    # Fill in login form
    print("Filling in username...")
    page.fill('input[data-testid="email-input"]', "admin")

    print("Filling in password...")
    page.fill('input[data-testid="password-input"]', "admin123")

    # Submit form
    print("Submitting form...")
    page.click('button[type="submit"]')

    # Wait for navigation or response
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(3000)

    print("URL after login:", page.url)

    # Check console for errors
    errors = [m for m in console_messages if m.startswith("[error]")]
    if errors:
        print("Console errors:")
        for e in errors:
            print(f"  {e}")
    else:
        print("No console errors detected")

    # Take screenshot after login
    page.screenshot(path="/tmp/after_login.png", full_page=True)
    print("Screenshot saved to /tmp/after_login.png")

    browser.close()
    print("Test complete!")
