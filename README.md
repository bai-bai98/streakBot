# TikTok Streak Automation

Automatically send daily messages to your TikTok friends to maintain streaks. This bot uses browser automation and can run locally or via GitHub Actions on a schedule.

## Features

- Browser automation with anti-bot detection bypassing
- Cookie-based authentication (no repeated logins/captchas)
- Scheduled execution via GitHub Actions (daily automation)
- Manual trigger support (run anytime via CLI or GitHub UI)
- Headless mode for CI environments
- Comprehensive error handling and logging
- Screenshot capture on failures for debugging

## Prerequisites

- Python 3.11+ installed
- Google Chrome browser
- TikTok account
- GitHub account (for automated scheduling)

## Installation

### 1. Clone or Download This Repository

```bash
git clone <your-repo-url>
cd tiktok-automation
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Setup Instructions

### Part 1: Extract TikTok Cookies (One-Time Setup)

Since cookie-based authentication is more reliable and avoids captchas, you'll need to extract your session cookies:

1. **Run the cookie extraction script:**
   ```bash
   python extract_cookies.py
   ```

2. **Log into TikTok:**
   - A Chrome window will open
   - Log into your TikTok account
   - Complete any captcha if prompted
   - Wait until you see your TikTok feed

3. **Complete extraction:**
   - Return to the terminal
   - Press Enter when prompted
   - Your cookies will be saved to `cookies.json`
   - The script will also print a JSON string for GitHub Secrets

4. **Keep cookies secure:**
   - `cookies.json` is automatically gitignored
   - Never commit this file to GitHub
   - Treat cookies like passwords

### Part 2: Local Testing (Optional but Recommended)

Test the automation locally before deploying to GitHub Actions:

```bash
# Test with default settings (sends to Clara with 🔥 message)
python tiktok_messenger.py

# Test with custom message
python tiktok_messenger.py --message "Hey!" --recipient "clara"

# Test in headless mode (like GitHub Actions)
python tiktok_messenger.py --headless --message "Test" --recipient "clara"
```

**What to expect:**
- Browser will open (or run headless)
- Script will navigate to TikTok Messages
- Find Clara's conversation
- Send the message
- Close automatically

### Part 3: GitHub Actions Setup (for Automation)

#### Step 1: Create GitHub Repository

1. Create a new repository on GitHub (can be private)
2. Push your code to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: TikTok streak automation"
   git branch -M main
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

#### Step 2: Configure GitHub Secrets

1. Go to your repository on GitHub
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret** and add the following:

| Secret Name | Value | Required |
|-------------|-------|----------|
| `TIKTOK_COOKIES` | The JSON cookies from `extract_cookies.py` output | Yes |
| `RECIPIENT_USERNAME` | `clara` (or your friend's username) | Optional |
| `DEFAULT_MESSAGE` | `🔥` (or your preferred streak message) | Optional |

**To add TIKTOK_COOKIES:**
- Name: `TIKTOK_COOKIES`
- Value: Copy the entire JSON string from the extraction script output
  ```json
  [{"name":"sessionid","value":"...","domain":".tiktok.com",...}]
  ```

#### Step 3: Configure Schedule (Optional)

Edit `.github/workflows/tiktok-streak.yml` and change the schedule:

```yaml
schedule:
  - cron: '0 9 * * *'  # Daily at 9:00 AM UTC
```

**Cron format:** `minute hour day month weekday`

Examples:
- `0 9 * * *` - Daily at 9:00 AM UTC
- `0 21 * * *` - Daily at 9:00 PM UTC
- `0 9 * * 1-5` - Weekdays only at 9:00 AM UTC
- `0 0,12 * * *` - Twice daily at midnight and noon UTC

**Note:** Convert to UTC from your timezone. For example:
- EST (UTC-5): 9 AM EST = 2 PM UTC → use `0 14 * * *`
- PST (UTC-8): 9 AM PST = 5 PM UTC → use `0 17 * * *`

#### Step 4: Enable GitHub Actions

1. Go to **Actions** tab in your repository
2. You should see the "TikTok Streak Automation" workflow
3. It will run automatically on schedule
4. You can also click **Run workflow** to trigger manually

## Usage

### Running Manually (Command Line)

```bash
# Basic usage (uses defaults from .env)
python tiktok_messenger.py

# Custom message and recipient
python tiktok_messenger.py --message "Good morning!" --recipient "username123"

# Headless mode (no visible browser)
python tiktok_messenger.py --headless

# Use cookies from custom file
python tiktok_messenger.py --cookies-file /path/to/cookies.json
```

### Running via GitHub Actions

**Automatic (Scheduled):**
- Runs daily at the time specified in the cron schedule
- Uses secrets from repository settings
- Sends default message to default recipient

**Manual Trigger:**
1. Go to **Actions** tab in your GitHub repository
2. Click on "TikTok Streak Automation" workflow
3. Click **Run workflow** button
4. (Optional) Enter custom message/recipient
5. Click green **Run workflow** button

**Via GitHub CLI:**
```bash
# Install GitHub CLI: https://cli.github.com/

# Trigger with defaults
gh workflow run tiktok-streak.yml

# Trigger with custom message
gh workflow run tiktok-streak.yml -f message="Keep the streak alive!" -f recipient="clara"
```

## Troubleshooting

### Cookies Not Working / Not Logged In

**Symptoms:** Script says "Not logged in" or redirects to login page

**Solutions:**
1. Cookies may have expired - re-run `extract_cookies.py`
2. Make sure cookies were copied correctly to GitHub Secrets
3. Try logging out and back into TikTok, then extract cookies again

### Can't Find Conversation

**Symptoms:** "Could not find conversation with recipient"

**Solutions:**
1. Verify the username is spelled correctly
2. Make sure you have an existing conversation with this person
3. Try sending a manual message first to create the conversation
4. Check `error_*.png` screenshots to see what the script sees

### Message Not Sending

**Symptoms:** Script finds conversation but doesn't send message

**Solutions:**
1. TikTok may have changed their UI - selectors might need updating
2. Check error screenshots to see the current state
3. Try running in non-headless mode locally to debug
4. Update the selectors in `tiktok_messenger.py` if needed

### GitHub Actions Failing

**Symptoms:** Workflow runs show failures

**Solutions:**
1. Check the workflow logs in the Actions tab
2. Download error screenshots from Artifacts
3. Verify secrets are set correctly
4. Make sure cookies haven't expired
5. Test locally with `--headless` flag first

### Rate Limiting / Account Restricted

**Symptoms:** TikTok shows warnings or restricts account

**Solutions:**
1. Reduce frequency (schedule less often)
2. Add longer delays between actions
3. Don't run multiple instances simultaneously
4. Use a secondary account for testing

## Files Overview

| File | Purpose |
|------|---------|
| `tiktok_messenger.py` | Main automation script |
| `extract_cookies.py` | Helper to extract TikTok session cookies |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for local environment variables |
| `.gitignore` | Prevents committing sensitive files |
| `.github/workflows/tiktok-streak.yml` | GitHub Actions workflow configuration |

## Security Notes

- **Never commit** `cookies.json` or `.env` to Git
- Cookies are equivalent to passwords - keep them secure
- Use GitHub Secrets for all sensitive data
- Consider using a secondary TikTok account
- This automation may violate TikTok's Terms of Service - use at your own risk

## Limitations

- GitHub Actions scheduling can be delayed (3-60+ minutes)
- Cookies expire eventually (need periodic refresh)
- TikTok UI changes may break selectors
- Excessive automation may trigger account restrictions
- Headless mode may be detected by sophisticated anti-bot systems

## Customization

### Change Message Content

Edit `.env` or GitHub Secret `DEFAULT_MESSAGE`:
```env
DEFAULT_MESSAGE=🔥 Streak!
```

### Add Multiple Recipients

Create multiple workflow files or modify the script to loop through recipients:
```python
recipients = ['clara', 'friend2', 'friend3']
for recipient in recipients:
    bot.run(recipient, message, cookies)
```

### Adjust Human-like Delays

Edit `tiktok_messenger.py`:
```python
def human_delay(self, min_sec: float = 2.0, max_sec: float = 5.0):
    # Increase for more cautious operation
```

## Disclaimer

This project is for educational purposes only. Automating TikTok interactions may violate their Terms of Service. Use at your own risk. The authors are not responsible for any account restrictions, bans, or other consequences resulting from using this automation.

## License

MIT License - Feel free to modify and use as you wish!

## Contributing

Found a bug or want to improve the script? Feel free to open an issue or pull request!

---

**Happy streaking!** 🔥
