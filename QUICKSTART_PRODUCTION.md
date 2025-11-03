# 🚀 Liilaaa - Quick Start (Production)

**Your AI Assistant is fully configured and running in production!**

---

## ✅ What's Working Right Now

Your daily briefing system is **LIVE** and automatically sends you:

📱 **WhatsApp message at 8:30 AM** every day with:
- 🚨 Overdue tasks (if any)
- 📅 Tasks due today
- ⏰ Tasks coming up (next 3 days)
- 📅 Calendar events
- 📧 Important emails
- 📸 Instagram post ideas

---

## 🎯 3-Second Commands

### Test Your Briefing Now
```bash
cd /Users/dejank/Github/liilaaa && ./send_daily_briefing_whatsapp.sh
```

### Check if Everything is Working
```bash
cd /Users/dejank/Github/liilaaa && ./venv/bin/python -m src.cli health
```

### View Recent Activity
```bash
tail -20 /Users/dejank/Github/liilaaa/logs/whatsapp_briefing.log
```

---

## 📱 Your WhatsApp Briefing

**Delivered to:** +49 163 798 4021  
**Time:** 8:30 AM (Europe/Berlin)  
**Frequency:** Every day

### What's Included:

1. **🚨 OVERDUE TASKS**
   - Shows tasks past their due date
   - Displays "X days overdue"
   - Clickable links to Todoist

2. **📅 DUE TODAY TASKS**
   - Tasks due today
   - Highlighted with 🎯
   - Clickable links

3. **⏰ COMING UP** (next 3 days)
   - Tasks due soon
   - Shows exact dates
   - Clickable links

4. **📅 CALENDAR EVENTS**
   - Times and titles
   - Locations (if available)
   - From your "Familie" calendar

5. **📧 IMPORTANT EMAILS**
   - Sender names
   - Email subjects
   - Top 3-5 most recent

6. **📸 INSTAGRAM IDEAS**
   - 2 content suggestions
   - Best posting times
   - For @haus_momster

---

## 🛠️ Common Tasks

### Stop Receiving Briefings
Send "Stop" to WhatsApp CallMeBot: +34 684 72 39 62

### Resume Briefings
Send "Resume" to WhatsApp CallMeBot: +34 684 72 39 62

### Change Briefing Time
Edit: `/Users/dejank/Github/liilaaa/.env`  
Change: `BRIEFING_TIME=08:30` to your preferred time  
Then: `./setup_automation.sh`

### Add/Remove Calendar
Use Apple Calendar app to manage your "Familie" calendar

### Add/Remove Tasks
Use Todoist app or website: https://todoist.com

---

## 📊 Data Sources

| Source | Status | Purpose |
|--------|--------|---------|
| 📧 UDAG Email | ✅ Active | Read important emails |
| 📅 Apple Calendar | ✅ Active | Sync events from "Familie" |
| ✅ Todoist | ✅ Active | Track tasks with priorities |
| 📱 WhatsApp | ✅ Active | Daily delivery |
| 📸 Instagram | ✅ Active | Content ideas for @haus_momster |

---

## 🆘 Troubleshooting

### No WhatsApp Message?

1. **Check CallMeBot Status:**
   - Send "Status" to +34 684 72 39 62
   - If paused, send "Resume"

2. **Check Logs:**
   ```bash
   tail -50 /Users/dejank/Github/liilaaa/logs/whatsapp_briefing.log
   ```

3. **Run Health Check:**
   ```bash
   cd /Users/dejank/Github/liilaaa
   ./venv/bin/python -m src.cli health
   ```

### Missing Tasks/Events?

- **Todoist:** Check tasks are not completed/filtered
- **Calendar:** Verify "Familie" calendar has events
- **Email:** Check IMAP credentials are valid

---

## 📞 Quick Reference

### Key Locations
- **Configuration:** `/Users/dejank/Github/liilaaa/.env`
- **Logs:** `/Users/dejank/Github/liilaaa/logs/`
- **HTML Briefing:** `/Users/dejank/Github/liilaaa/daily_briefing.html`

### Key Phone Numbers
- **WhatsApp Delivery:** +49 163 798 4021
- **CallMeBot:** +34 684 72 39 62

### Key Commands
```bash
# Test now
./send_daily_briefing_whatsapp.sh

# Health check
./venv/bin/python -m src.cli health

# View logs
tail -f logs/whatsapp_briefing.log

# Check automation
crontab -l
```

---

## 🎉 That's It!

Liilaaa is running and will send your briefing every morning at 8:30 AM.

**Enjoy your organized days!** 📱✨

For detailed information, see: `PRODUCTION_GUIDE.md`


