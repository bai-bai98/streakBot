#!/usr/bin/env python3
"""
Simple Cookie Extraction Helper
Opens browser, waits for you to login, then auto-extracts cookies
"""

import json
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

print("=" * 60)
print("TikTok Cookie Extraction Tool (Auto Mode)")
print("=" * 60)
print("\nSteps:")
print("1. Browser will open to TikTok login page")
print("2. Log into your TikTok account manually")
print("3. After logging in, navigate to TikTok Messages")
print("4. Script will wait 60 seconds, then auto-extract cookies")
print("5. Browser will close automatically")
print("=" * 60)

# Set up Chrome driver (NOT headless - you need to see it)
options = uc.ChromeOptions()
options.add_argument('--window-size=1920,1080')
options.add_argument('--disable-blink-features=AutomationControlled')

print("\n[1/5] Initializing browser...")
driver = uc.Chrome(options=options)

try:
    print("[2/5] Opening TikTok login page...")
    driver.get('https://www.tiktok.com/login')

    print("\n" + "=" * 60)
    print("PLEASE LOG IN TO TIKTOK NOW")
    print("=" * 60)
    print("\nThe browser window is now open.")
    print("You have 60 seconds to:")
    print("  1. Log into TikTok")
    print("  2. Complete any captcha")
    print("  3. Navigate to TikTok Messages page")
    print("\nCookies will be extracted automatically after 60 seconds.")
    print("=" * 60)

    print("\n[3/5] Waiting 60 seconds for you to log in...")

    # Show countdown
    for remaining in range(60, 0, -10):
        print(f"  {remaining} seconds remaining...")
        time.sleep(10)

    print("  Time's up! Extracting cookies now...")

    print("\n[4/5] Extracting cookies...")

    # Navigate to messages to verify login
    try:
        driver.get('https://www.tiktok.com/messages')
        time.sleep(3)
    except:
        pass  # May fail if already there

    # Check if we're logged in
    if 'login' in driver.current_url.lower():
        print("\n❌ ERROR: Still on login page. Please run the script again and complete login faster.")
        driver.quit()
        exit(1)

    # Get all cookies
    cookies = driver.get_cookies()

    if not cookies:
        print("\n❌ ERROR: No cookies found. Please try again.")
        driver.quit()
        exit(1)

    # Save to file
    cookies_file = 'cookies.json'
    with open(cookies_file, 'w') as f:
        json.dump(cookies, f, indent=2)

    print(f"\n[5/5] ✓ Cookies saved to {cookies_file}")

    # Also print formatted for GitHub Secrets
    cookies_json = json.dumps(cookies)

    print("\n" + "=" * 60)
    print("GITHUB SECRETS SETUP")
    print("=" * 60)
    print("\nTo use with GitHub Actions, add this to your repository secrets:")
    print("\nSecret Name: TIKTOK_COOKIES")
    print("\nSecret Value (copy the line below):")
    print("-" * 60)
    print(cookies_json)
    print("-" * 60)

    print("\n✓ Cookie extraction complete!")
    print("\nYou can now run the automation script with --dry-run flag to test.")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

finally:
    print("\nClosing browser in 5 seconds...")
    time.sleep(5)
    driver.quit()
    print("Done!")
