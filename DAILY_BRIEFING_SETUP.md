# Daily Briefing Setup for Liilaaa

## Current Status

✅ **Everything is working:**
- Email Reading (UDAG IMAP)
- Apple Calendar (iCloud Family Calendar)
- Todoist Tasks
- Instagram Content Ideas

⚠️ **SMTP Issue:** `smtp.udag.de` won't relay emails to `lejla@concept-district.com`

## Solutions

### Option 1: Use Gmail SMTP (Recommended)

Gmail allows you to send up to 500 emails per day for free.

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Create an App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Mac"
   - Copy the 16-character password

3. **Update your `.env` file:**
   ```bash
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your.email@gmail.com
   SMTP_PASSWORD=your-app-password-here
   SMTP_USE_TLS=true
   SMTP_FROM_NAME=Liilaaa Assistant
   SMTP_FROM_EMAIL=your.email@gmail.com
   ```

### Option 2: Use concept-district.com Mail Server

If `concept-district.com` has its own mail server that allows relaying:

1. Find the correct SMTP server (e.g., `mail.concept-district.com`)
2. Test the connection
3. Update `.env` with those settings

### Option 3: View in Browser (Current Working Solution)

Generate HTML briefings and open them in your browser:

```bash
cd /Users/dejank/Github/liilaaa
./venv/bin/python src/cli.py send-briefing
open daily_briefing.html
```

## Automated Daily Briefing

### Setup Cron Job (Mac/Linux)

Run the setup script:

```bash
./setup_daily_briefing.sh
```

This will schedule the briefing to run every day at 7:30 AM.

### Manual Test

Test your briefing anytime:

```bash
cd /Users/dejank/Github/liilaaa
make briefing
```

Or:

```bash
./venv/bin/python src/cli.py send-briefing
```

## What's Included in Your Briefing

📅 **Calendar Events** - Today's events from your Apple Family Calendar
✅ **Todoist Tasks** - Your active tasks with due dates
📧 **Important Emails** - Recent emails from UDAG inbox
📸 **Instagram Ideas** - 2 content suggestions for @haus_momster

## Current Configuration

- **Recipient:** lejla@concept-district.com
- **Send Time:** 7:30 AM (Europe/Berlin)
- **Send Days:** Every day (MON-SUN)
- **Calendar:** Apple iCloud (lejla.durdevic@hotmail.de)
- **Tasks:** Todoist
- **Email:** UDAG (concept-district-com-0001)

## Next Steps

1. **Choose an SMTP solution** (Gmail recommended)
2. **Update your `.env` file** with SMTP credentials
3. **Test:** `make briefing`
4. **Automate:** Run `./setup_daily_briefing.sh`

🎉 **Your AI Assistant is ready!**


