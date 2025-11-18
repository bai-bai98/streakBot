#!/usr/bin/env python3
"""
TikTok Streak Automation Script
Sends automated messages to maintain streaks on TikTok
"""

import argparse
import json
import logging
import os
import random
import sys
import time
from datetime import datetime
from typing import List, Dict, Optional

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('tiktok_automation.log')
    ]
)
logger = logging.getLogger(__name__)


class TikTokMessenger:
    """Automated TikTok messaging bot"""

    def __init__(self, headless: bool = False, proxy: str = None):
        """Initialize the messenger with browser options"""
        self.headless = headless
        self.proxy = proxy
        self.driver = None

    def setup_driver(self) -> uc.Chrome:
        """Set up and configure the Chrome driver"""
        logger.info("Setting up Chrome driver...")

        options = uc.ChromeOptions()

        # Headless configuration for GitHub Actions
        if self.headless:
            logger.info("Running in headless mode")
            options.add_argument('--headless=new')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-setuid-sandbox')
            options.add_argument('--remote-debugging-port=9222')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')

        # Additional stability options
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-notifications')
        options.add_argument('--disable-popup-blocking')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')

        # Proxy configuration
        if self.proxy:
            logger.info(f"Using proxy: {self.proxy.split('@')[0] if '@' in self.proxy else self.proxy.split(':')[0]}")
            options.add_argument(f'--proxy-server={self.proxy}')

        # Note: undetected_chromedriver handles anti-detection automatically
        # No need for excludeSwitches or other experimental options

        try:
            # Use undetected_chromedriver with minimal options
            self.driver = uc.Chrome(
                options=options,
                version_main=None,  # Auto-detect Chrome version
                use_subprocess=True,  # Changed to True for better CI compatibility
                headless=self.headless  # Explicitly set headless mode
            )
            logger.info("Chrome driver initialized successfully")
            return self.driver
        except Exception as e:
            logger.error(f"Failed to initialize driver: {e}")
            raise

    def human_delay(self, min_sec: float = 1.0, max_sec: float = 3.0):
        """Add random delay to mimic human behavior"""
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)

    def human_type(self, element, text: str, min_delay: float = 0.05, max_delay: float = 0.15):
        """Type text with human-like delays"""
        # Check if text contains emojis or non-BMP characters
        try:
            text.encode('ascii')
            has_special_chars = False
        except UnicodeEncodeError:
            has_special_chars = True

        if has_special_chars:
            # Send entire string at once if it contains emojis/special chars
            # ChromeDriver doesn't support char-by-char for non-BMP characters
            element.send_keys(text)
        else:
            # Type character by character for regular text
            for char in text:
                element.send_keys(char)
                time.sleep(random.uniform(min_delay, max_delay))

    def load_cookies(self, cookies: List[Dict]) -> bool:
        """Load cookies into the browser session"""
        try:
            logger.info("Loading cookies...")
            # Navigate to TikTok first
            self.driver.get('https://www.tiktok.com')
            self.human_delay(2, 3)

            # Add each cookie
            for cookie in cookies:
                try:
                    # Remove expiry if it's in the past
                    if 'expiry' in cookie:
                        cookie['expiry'] = int(cookie['expiry'])
                    self.driver.add_cookie(cookie)
                except Exception as e:
                    logger.warning(f"Failed to add cookie {cookie.get('name', 'unknown')}: {e}")

            # Refresh to apply cookies
            self.driver.refresh()
            self.human_delay(3, 5)
            logger.info("Cookies loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to load cookies: {e}")
            return False

    def is_logged_in(self) -> bool:
        """Check if successfully logged into TikTok"""
        try:
            # Check for presence of profile/avatar elements
            self.driver.get('https://www.tiktok.com/messages')
            self.human_delay(3, 5)

            # If redirected to login page, not logged in
            if 'login' in self.driver.current_url.lower():
                logger.warning("Redirected to login page - not authenticated")
                return False

            logger.info("Successfully authenticated")
            return True
        except Exception as e:
            logger.error(f"Failed to verify login status: {e}")
            return False

    def find_conversation(self, recipient: str) -> bool:
        """Find and open conversation with recipient"""
        try:
            logger.info(f"Searching for conversation with {recipient}...")
            wait = WebDriverWait(self.driver, 15)

            # Wait for conversations to load
            self.human_delay(2, 3)

            # Try multiple selector strategies for TikTok's message list
            selectors = [
                # TikTok-specific: Look for PInfoNickname class containing the recipient name
                f"//*[contains(@class, 'PInfoNickname') and contains(text(), '{recipient}')]",
                f"//*[contains(@class, 'PInfoNickname') and contains(., '{recipient}')]",
                # Click the parent element (the conversation row)
                f"//*[contains(@class, 'PInfoNickname') and contains(text(), '{recipient}')]/ancestor::*[@role='button']",
                f"//*[contains(@class, 'PInfoNickname') and contains(text(), '{recipient}')]/ancestor::a",
                f"//*[contains(@class, 'PInfoNickname') and contains(text(), '{recipient}')]/ancestor::div[contains(@class, 'conversation')]",
                # Generic fallbacks
                f"//a[contains(., '{recipient}')]",
                f"//div[contains(@role, 'button') and contains(., '{recipient}')]",
            ]

            for selector in selectors:
                try:
                    conversation = wait.until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    logger.info(f"Found conversation element with selector: {selector[:50]}...")
                    conversation.click()
                    self.human_delay(2, 3)
                    logger.info(f"Opened conversation with {recipient}")
                    return True
                except (TimeoutException, Exception) as e:
                    continue

            # Fallback: try to find PInfoNickname with the text and click it or its parent
            try:
                logger.info("Trying fallback method with PInfoNickname...")
                text_element = self.driver.find_element(By.XPATH, f"//*[contains(@class, 'PInfoNickname') and contains(text(), '{recipient}')]")
                # Try clicking parent elements
                try:
                    parent = text_element.find_element(By.XPATH, "..")
                    parent.click()
                except:
                    text_element.click()
                self.human_delay(2, 3)
                logger.info(f"Opened conversation with {recipient} (fallback)")
                return True
            except:
                pass

            logger.warning(f"Could not find conversation with {recipient}")
            return False

        except Exception as e:
            logger.error(f"Error finding conversation: {e}")
            return False

    def send_message(self, message: str, dry_run: bool = False) -> bool:
        """Send a message in the current conversation"""
        try:
            if dry_run:
                logger.info(f"[DRY RUN] Typing message: {message}")
            else:
                logger.info(f"Sending message: {message}")

            wait = WebDriverWait(self.driver, 15)

            # Try multiple input field selectors
            input_selectors = [
                "//div[@contenteditable='true']",
                "//textarea[@placeholder]",
                "//input[@type='text']",
                "//div[contains(@class, 'input')]",
                "//div[contains(@data-e2e, 'message-input')]",
            ]

            message_input = None
            for selector in input_selectors:
                try:
                    message_input = wait.until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue

            if not message_input:
                logger.error("Could not find message input field")
                return False

            # Click to focus
            message_input.click()
            self.human_delay(0.5, 1)

            # Type message - use JavaScript for emojis to avoid ChromeDriver BMP limitation
            try:
                # Try using JavaScript to set the value (works with emojis)
                self.driver.execute_script(
                    "arguments[0].innerText = arguments[1]; arguments[0].dispatchEvent(new Event('input', { bubbles: true }));",
                    message_input,
                    message
                )
                logger.info("Message inserted using JavaScript")
            except:
                # Fallback to regular typing
                self.human_type(message_input, message)

            self.human_delay(0.5, 1)

            if dry_run:
                logger.info("[DRY RUN] Message typed but NOT sent (skipping Enter key)")
                logger.info("[DRY RUN] You can see the message in the input field")
                # Wait a bit so you can see it
                self.human_delay(5, 5)
                return True
            else:
                # Send message - try multiple methods
                sent = False

                # Method 1: Look for send button and click it
                try:
                    send_button_selectors = [
                        "//button[contains(@aria-label, 'Send')]",
                        "//button[contains(@type, 'submit')]",
                        "//button[contains(@class, 'send')]",
                        "//*[contains(@data-e2e, 'send-button')]",
                        "//button[.//svg]",  # Button with SVG icon
                    ]

                    for selector in send_button_selectors:
                        try:
                            send_btn = self.driver.find_element(By.XPATH, selector)
                            send_btn.click()
                            logger.info("Clicked send button")
                            sent = True
                            break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"Could not find send button: {e}")

                # Method 2: If no button found, try Enter key
                if not sent:
                    try:
                        message_input.send_keys(Keys.RETURN)
                        logger.info("Sent message with Enter key")
                        sent = True
                    except Exception as e:
                        logger.error(f"Failed to send with Enter key: {e}")

                # Method 3: Try Enter via JavaScript
                if not sent:
                    try:
                        self.driver.execute_script(
                            "arguments[0].dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true}));",
                            message_input
                        )
                        logger.info("Sent message with JavaScript Enter")
                        sent = True
                    except Exception as e:
                        logger.error(f"Failed to send with JS Enter: {e}")

                self.human_delay(2, 3)

                if sent:
                    logger.info("Message sent successfully")
                    return True
                else:
                    logger.error("Failed to send message with any method")
                    return False

        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False

    def take_screenshot(self, filename: str = None):
        """Take a screenshot for debugging"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"error_{timestamp}.png"

            self.driver.save_screenshot(filename)
            logger.info(f"Screenshot saved: {filename}")
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")

    def run(self, recipient: str, message: str, cookies: List[Dict], dry_run: bool = False, proxy: str = None) -> bool:
        """Main execution flow"""
        try:
            # Setup driver
            self.setup_driver()

            # Load cookies for authentication
            if not self.load_cookies(cookies):
                logger.error("Failed to load cookies")
                self.take_screenshot()
                return False

            # Verify login
            if not self.is_logged_in():
                logger.error("Not logged in after loading cookies")
                self.take_screenshot()
                return False

            # Find conversation
            if not self.find_conversation(recipient):
                logger.error(f"Could not find conversation with {recipient}")
                self.take_screenshot()
                return False

            # Send message
            if not self.send_message(message, dry_run=dry_run):
                logger.error("Failed to send message")
                self.take_screenshot()
                return False

            logger.info("Automation completed successfully!")
            return True

        except Exception as e:
            logger.error(f"Automation failed: {e}")
            if self.driver:
                self.take_screenshot()
            return False

        finally:
            if self.driver:
                logger.info("Closing browser...")
                self.driver.quit()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='TikTok Streak Automation - Send automated messages to maintain streaks'
    )

    # Mode flags
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run in headless mode (for GitHub Actions)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Type the message but do not send it (for testing)'
    )

    # Message parameters
    parser.add_argument(
        '--message',
        type=str,
        default=os.getenv('DEFAULT_MESSAGE', '🔥'),
        help='Message to send (default: from .env or 🔥)'
    )

    parser.add_argument(
        '--recipient',
        type=str,
        default=os.getenv('RECIPIENT_USERNAME', 'clara'),
        help='Recipient username (default: from .env or clara)'
    )

    # Cookie source
    parser.add_argument(
        '--cookies-file',
        type=str,
        default='cookies.json',
        help='Path to cookies JSON file (default: cookies.json)'
    )

    # Proxy configuration
    parser.add_argument(
        '--proxy',
        type=str,
        default=os.getenv('PROXY_SERVER'),
        help='Proxy server (format: http://user:pass@host:port or http://host:port)'
    )

    args = parser.parse_args()

    # Load cookies
    cookies = None

    # Try environment variable first (for GitHub Actions)
    cookies_env = os.getenv('TIKTOK_COOKIES')
    if cookies_env:
        try:
            cookies = json.loads(cookies_env)
            logger.info("Loaded cookies from environment variable")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse TIKTOK_COOKIES env var: {e}")

    # Fall back to file
    if not cookies and os.path.exists(args.cookies_file):
        try:
            with open(args.cookies_file, 'r') as f:
                cookies = json.load(f)
            logger.info(f"Loaded cookies from {args.cookies_file}")
        except Exception as e:
            logger.error(f"Failed to load cookies from file: {e}")

    if not cookies:
        logger.error("No cookies found! Please run extract_cookies.py first or set TIKTOK_COOKIES env var")
        sys.exit(1)

    # Run automation
    if args.dry_run:
        logger.info(f"[DRY RUN MODE] Starting TikTok automation: will TYPE '{args.message}' to @{args.recipient} but NOT send")
    else:
        logger.info(f"Starting TikTok automation: sending '{args.message}' to @{args.recipient}")

    bot = TikTokMessenger(headless=args.headless, proxy=args.proxy)
    success = bot.run(
        recipient=args.recipient,
        message=args.message,
        cookies=cookies,
        dry_run=args.dry_run
    )

    if success:
        logger.info("✓ Automation completed successfully!")
        sys.exit(0)
    else:
        logger.error("✗ Automation failed")
        sys.exit(1)


if __name__ == '__main__':
    main()
