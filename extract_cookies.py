#!/usr/bin/env python3
"""
Cookie Extraction Helper
Run this script once to log into TikTok and extract session cookies
"""

import json
import os
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

print("=" * 60)
print("TikTok Cookie Extraction Tool")
print("=" * 60)
print("\nThis tool will open a browser window where you can log into TikTok.")
print("After logging in successfully, the cookies will be saved automatically.")
print("\nIMPORTANT: Do NOT close the browser until you see 'Cookies saved!' message")
print("=" * 60)

input("\nPress Enter to continue...")

# Set up Chrome driver (NOT headless - you need to see it)
options = uc.ChromeOptions()
options.add_argument('--window-size=1920,1080')
options.add_argument('--disable-blink-features=AutomationControlled')

print("\n[1/4] Initializing browser...")
driver = uc.Chrome(options=options)

try:
    print("[2/4] Opening TikTok login page...")
    driver.get('https://www.tiktok.com/login')

    print("\n" + "=" * 60)
    print("PLEASE LOG IN TO TIKTOK IN THE BROWSER WINDOW")
    print("=" * 60)
    print("\nSteps:")
    print("1. Complete the login process (enter username/password)")
    print("2. Complete any captcha if prompted")
    print("3. Wait until you see your TikTok feed/homepage")
    print("4. Return to this terminal and press Enter")
    print("\nDo NOT close the browser window!")
    print("=" * 60)

    input("\nPress Enter AFTER you've successfully logged in...")

    print("\n[3/4] Extracting cookies...")

    # Navigate to messages to verify login
    driver.get('https://www.tiktok.com/messages')
    time.sleep(3)

    # Check if we're logged in
    if 'login' in driver.current_url.lower():
        print("\n❌ ERROR: Still on login page. Please run the script again and complete login.")
        driver.quit()
        exit(1)

    # Get all cookies
    cookies = driver.get_cookies()

    # Save to file
    cookies_file = 'cookies.json'
    with open(cookies_file, 'w') as f:
        json.dump(cookies, f, indent=2)

    print(f"\n[4/4] ✓ Cookies saved to {cookies_file}")

    # Also print formatted for GitHub Secrets
    cookies_json = json.dumps(cookies)

    print("\n" + "=" * 60)
    print("GITHUB SECRETS SETUP")
    print("=" * 60)
    print("\nTo use with GitHub Actions, add this to your repository secrets:")
    print("\nSecret Name: TIKTOK_COOKIES")
    print("Secret Value (copy everything below):")
    print("-" * 60)
    print(cookies_json)
    print("-" * 60)

    print("\n✓ Cookie extraction complete!")
    print("\nYou can now close the browser and run the automation script.")

except Exception as e:
    print(f"\n❌ Error: {e}")

finally:
    print("\nClosing browser in 5 seconds...")
    time.sleep(5)
    driver.quit()
    print("Done!")
