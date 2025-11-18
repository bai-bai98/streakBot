@echo off
REM TikTok Streak Bot - Daily Runner
cd /d "C:\Users\BaileyHassall\PycharmProjects\PythonProject"

REM Run the bot
py tiktok_messenger.py --headless --message "message from the streak bot 🔥" --recipient "Clara"

REM Log the result
if %ERRORLEVEL% EQU 0 (
    echo [%date% %time%] SUCCESS: Message sent >> streak_bot.log
) else (
    echo [%date% %time%] FAILED: Check tiktok_automation.log >> streak_bot.log
)
