# Liilaaa Setup Guide

Complete setup instructions for your virtual assistant agent.

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Apple ID with iCloud Calendar enabled
- Email account (any IMAP/SMTP provider)

## Step-by-Step Setup

### 1. Clone and Install

```bash
cd /Users/dejank/Github/liilaaa

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example configuration
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

### 3. Get Apple Calendar Credentials

#### Generate iCloud App-Specific Password

1. Go to [https://appleid.apple.com](https://appleid.apple.com)
2. Sign in with your Apple ID
3. Navigate to **Security** section
4. Under **App-Specific Passwords**, click **Generate Password**
5. Enter label: "Liilaaa Assistant"
6. Copy the generated password (format: `xxxx-xxxx-xxxx-xxxx`)
7. Paste it into your `.env` file as `CALDAV_PASSWORD`

**Important:** Use the app-specific password, NOT your regular iCloud password!

### 4. Get Email Credentials

#### Option A: Generic IMAP/SMTP (Most Email Providers)

**Gmail:**
- IMAP Host: `imap.gmail.com`
- SMTP Host: `smtp.gmail.com`
- Enable "Less secure app access" or use App Password
- App Password: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)

**Outlook/Office365:**
- IMAP Host: `outlook.office365.com`
- SMTP Host: `smtp.office365.com`

**iCloud Mail:**
- IMAP Host: `imap.mail.me.com`
- SMTP Host: `smtp.mail.me.com`
- Use app-specific password

**Other Providers:**
- Check your email provider's documentation for IMAP/SMTP settings

#### Update .env File

```bash
EMAIL_PROVIDER=imap

IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USERNAME=your.email@gmail.com
IMAP_PASSWORD=your_app_password_here
IMAP_USE_SSL=true

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your.email@gmail.com
SMTP_PASSWORD=your_app_password_here
SMTP_USE_TLS=true
```

### 5. Initialize Database

```bash
python src/cli.py init-db
```

### 6. Test Connections

```bash
# Validate configuration
python src/cli.py validate-config

# Test email connection
python src/cli.py test-email

# Test calendar connection
python src/cli.py test-calendar
```

If all tests pass, you're ready to go! ✅

### 7. Send Test Briefing

```bash
python src/cli.py send-briefing
```

Check your inbox for the daily briefing email!

## Running the Scheduler

### Option A: Direct Python (Development)

```bash
# Run scheduler (stays running)
python src/scheduler.py

# Or send briefing once and exit
python src/scheduler.py send-briefing
```

### Option B: Using Makefile

```bash
# Start scheduler
make run

# Send briefing immediately
make send-briefing
```

### Option C: System Cron (Production)

Add to your crontab:

```bash
# Edit crontab
crontab -e

# Add this line (replace paths with your actual paths)
30 7 * * * cd /Users/dejank/Github/liilaaa && /Users/dejank/Github/liilaaa/venv/bin/python /Users/dejank/Github/liilaaa/src/scheduler.py send-briefing >> /Users/dejank/Github/liilaaa/logs/cron.log 2>&1
```

### Option D: macOS LaunchAgent (Recommended for macOS)

Create `~/Library/LaunchAgents/com.liilaaa.briefing.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.liilaaa.briefing</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/dejank/Github/liilaaa/venv/bin/python</string>
        <string>/Users/dejank/Github/liilaaa/src/scheduler.py</string>
        <string>send-briefing</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>7</integer>
        <key>Minute</key>
        <integer>30</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/Users/dejank/Github/liilaaa/logs/briefing.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/dejank/Github/liilaaa/logs/briefing-error.log</string>
</dict>
</plist>
```

Load the agent:

```bash
launchctl load ~/Library/LaunchAgents/com.liilaaa.briefing.plist
```

## Common Tasks

### Add a Task

```bash
# Simple task
python src/cli.py add-task "Buy groceries"

# With due date
python src/cli.py add-task "Submit report" --due "tomorrow 5pm"

# With priority and notes
python src/cli.py add-task "Call client" --due "today 2pm" --priority urgent --notes "Discuss contract terms"
```

### View Tasks

```bash
# Today's tasks
python src/cli.py list-today

# All tasks
python src/cli.py list-tasks

# Including completed tasks
python src/cli.py list-tasks --all
```

### Complete a Task

```bash
python src/cli.py done <task_id>
```

### Get Your Plan

```bash
# Get today's plan with priorities
python src/cli.py plan-today

# Get next recommended action
python src/cli.py next-action
```

### Check Important Emails

```bash
python src/cli.py summarize-emails
```

## Customization

### Change Briefing Time

Edit `.env`:

```bash
BRIEFING_TIME=08:00  # 8:00 AM
```

### Change Briefing Days

```bash
# Weekdays only
BRIEFING_DAYS=MON,TUE,WED,THU,FRI

# Every day
BRIEFING_DAYS=MON,TUE,WED,THU,FRI,SAT,SUN
```

### Add VIP Senders

```bash
VIP_SENDERS=boss@company.com,client@important.com,ceo@startup.com
```

### Adjust Important Keywords

```bash
IMPORTANT_KEYWORDS=urgent,important,asap,deadline,review,action required
```

## Troubleshooting

### CalDAV Connection Issues

**Problem:** "Authorization failed"

**Solution:**
- Ensure you're using an **app-specific password**, not your regular iCloud password
- Verify 2FA is enabled on your Apple ID
- Check that Calendar is enabled in iCloud settings

**Problem:** "Connection timeout"

**Solution:**
- Check internet connection
- Try accessing iCloud Calendar in a browser
- Verify CalDAV URL: `https://caldav.icloud.com`

### Email Connection Issues

**Problem:** "IMAP authentication failed"

**Solution:**
- For Gmail: Enable "App Passwords" or "Less secure app access"
- For Outlook: Enable IMAP in account settings
- Verify username and password are correct
- Check IMAP/SMTP hosts and ports

**Problem:** "SSL/TLS errors"

**Solution:**
- For SMTP port 587, use `SMTP_USE_TLS=true` (not SSL)
- For SMTP port 465, use `SMTP_USE_TLS=false` (SSL)
- For IMAP port 993, use `IMAP_USE_SSL=true`

### Timezone Issues

**Problem:** Briefing arrives at wrong time

**Solution:**
- Set correct timezone in `.env`: `TIMEZONE=America/New_York`
- Restart scheduler after changing timezone
- Verify system timezone is correct

### Database Issues

**Problem:** "Database is locked"

**Solution:**
- Close any other processes using the database
- Delete `data/liilaaa.db` and run `python src/cli.py init-db` again (you'll lose data)

## Logs

Check logs for debugging:

```bash
# View recent logs
tail -f logs/liilaaa.log

# Search for errors
grep ERROR logs/liilaaa.log
```

## Support

For issues or questions:
1. Check this setup guide
2. Review logs in `logs/`
3. Verify configuration with `python src/cli.py validate-config`
4. Test connections individually

---

**Ready to start?** Run `python src/cli.py send-briefing` to get your first daily briefing! 🚀



