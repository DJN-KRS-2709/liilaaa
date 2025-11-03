# Liilaaa Quick Start ⚡

Get your virtual assistant running in 5 minutes!

## Prerequisites Checklist

- [ ] Python 3.11+ installed
- [ ] Apple ID with iCloud Calendar
- [ ] Email account (Gmail, Outlook, iCloud, etc.)
- [ ] 5 minutes of setup time

## 1. Install (1 minute)

```bash
cd liilaaa
make install
```

## 2. Configure (2 minutes)

```bash
# Create configuration file
make setup

# Edit .env with your credentials
nano .env  # or open in your editor
```

**Minimal Required Settings:**

```bash
USER_EMAIL=your.email@example.com

# For Gmail
IMAP_HOST=imap.gmail.com
IMAP_USERNAME=your.email@gmail.com
IMAP_PASSWORD=your_app_password

SMTP_HOST=smtp.gmail.com
SMTP_USERNAME=your.email@gmail.com
SMTP_PASSWORD=your_app_password

# For iCloud Calendar
CALDAV_USERNAME=your.appleid@icloud.com
CALDAV_PASSWORD=xxxx-xxxx-xxxx-xxxx  # App-specific password
```

**Getting Credentials:**

- **Gmail App Password**: [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
- **iCloud App Password**: [appleid.apple.com](https://appleid.apple.com) → Security → App-Specific Passwords

## 3. Initialize (30 seconds)

```bash
make init-db
make test-email
make test-calendar
```

## 4. Test Briefing (30 seconds)

```bash
make send-briefing
```

Check your inbox! 📬

## 5. Start Scheduler (30 seconds)

```bash
# Option A: Run in terminal (stays running)
make run

# Option B: Add to crontab (runs daily)
crontab -e
# Add: 30 7 * * * cd /path/to/liilaaa && make send-briefing
```

## Done! 🎉

You're all set! Your daily briefing will arrive at 07:30 every morning.

## Common Commands

```bash
# Tasks
make add-task TASK="Buy groceries"
make list-today
make plan-today

# Emails
python src/cli.py summarize-emails

# Testing
make test-email
make test-calendar

# Send briefing now
make send-briefing
```

## Next Steps

1. **Customize your briefing** - Edit `.env` to change time, add VIP senders
2. **Add tasks** - Use CLI to add your to-do items
3. **Explore commands** - Run `python src/cli.py --help`
4. **Read full docs** - See `README.md` and `SETUP.md`

## Troubleshooting

**Can't connect to email?**
- Verify IMAP settings with your provider
- Use app-specific passwords, not your regular password

**Calendar not working?**
- Must use iCloud app-specific password
- Enable 2FA on Apple ID first

**Briefing not arriving?**
- Check `logs/liilaaa.log` for errors
- Test manually: `make send-briefing`

---

**Need help?** See `SETUP.md` for detailed instructions.

**Want more features?** Phase 2 (Instagram) and Phase 3 (Influencer planner) coming soon!



