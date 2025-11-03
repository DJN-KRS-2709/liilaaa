# Liilaaa Daily Briefing - launchd Setup

## ✅ Status: ACTIVE

Your daily email briefing is now running with **launchd** (macOS native scheduler).

---

## 📅 Schedule

**Every Monday-Friday at 8:30 AM**

- ✅ Monday at 8:30 AM
- ✅ Tuesday at 8:30 AM
- ✅ Wednesday at 8:30 AM
- ✅ Thursday at 8:30 AM
- ✅ Friday at 8:30 AM
- ❌ No emails on weekends

---

## 📧 Email Configuration

- **To:** `lejla@concept-district.com`
- **From:** `liilaaassistant@gmail.com`
- **Content:** 
  - Calendar Events (Arbeit calendar)
  - Todoist Tasks (all with clickable links)
  - Important Emails (last 24 hours)
  - Instagram Content Ideas

---

## 🛠️ Management Commands

Use the `manage_briefing.sh` script to control the service:

```bash
cd /Users/dejank/Github/liilaaa

# Check status
./manage_briefing.sh status

# Send test email now
./manage_briefing.sh test

# View recent logs
./manage_briefing.sh logs

# Stop service
./manage_briefing.sh stop

# Start service
./manage_briefing.sh start

# Restart service
./manage_briefing.sh restart
```

---

## 📂 Files

- **launchd plist:** `~/Library/LaunchAgents/com.liilaaa.dailybriefing.plist`
- **Email script:** `/Users/dejank/Github/liilaaa/send_daily_briefing_email.sh`
- **Management script:** `/Users/dejank/Github/liilaaa/manage_briefing.sh`
- **Logs:** `/Users/dejank/Github/liilaaa/logs/email_briefing.log`

---

## 🔧 Troubleshooting

### Check if service is loaded:
```bash
launchctl list | grep liilaaa
```

### View detailed status:
```bash
launchctl print gui/$(id -u)/com.liilaaa.dailybriefing
```

### Manually trigger email:
```bash
/Users/dejank/Github/liilaaa/send_daily_briefing_email.sh
```

### View logs:
```bash
tail -f /Users/dejank/Github/liilaaa/logs/email_briefing.log
```

---

## 🚀 Advantages of launchd vs cron

1. ✅ **No special permissions needed** - works out of the box
2. ✅ **Survives Mac sleep/wake** - will run when Mac wakes up
3. ✅ **Better error handling** - separate stdout/stderr logs
4. ✅ **Native to macOS** - integrated with system
5. ✅ **Auto-restart on failure** - more reliable

---

## 📝 Notes

- The service will **NOT** run if your Mac is shut down
- If your Mac is asleep at 8:30 AM, the email will be sent when it wakes up
- All logs are saved in `/Users/dejank/Github/liilaaa/logs/`
- The service persists across reboots (auto-starts)

---

## 🎯 Next Email

**Tomorrow (Tuesday) at 8:30 AM** if today is Monday, or the next weekday at 8:30 AM.

---

## ✨ Enjoy your automated daily briefings!

