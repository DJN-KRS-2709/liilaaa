# 🌟 Liilaaa - Your AI Personal Assistant

> An intelligent assistant that plans your day by integrating email, calendar, tasks, and social content.

<div align="center">

**📱 WhatsApp Delivery • 📅 Calendar Sync • ✅ Task Management • 📸 Content Planning**

</div>

---

## ✨ Features

- 🚨 **Smart Task Prioritization** - Overdue, due today, and upcoming tasks automatically sorted
- 📅 **Calendar Integration** - Syncs with Apple iCloud calendars
- 📧 **Email Monitoring** - Reads and summarizes important emails
- 📱 **WhatsApp Delivery** - Daily briefings sent directly to your phone
- 📸 **Instagram Ideas** - AI-generated content suggestions
- 🔗 **Clickable Links** - Direct links to Todoist tasks for quick action
- ⏰ **Automated Schedule** - Runs automatically every morning
- 🏥 **Health Monitoring** - Built-in system health checks

---

## 🚀 Quick Start

Your Liilaaa is already set up and running! 

### Test It Now
```bash
cd /Users/dejank/Github/liilaaa
./send_daily_briefing_whatsapp.sh
```

### Check Status
```bash
./venv/bin/python -m src.cli health
```

See [QUICKSTART_PRODUCTION.md](QUICKSTART_PRODUCTION.md) for detailed usage.

---

## 📊 What You Get Every Morning

At **8:30 AM**, receive a WhatsApp message with:

### 🚨 Overdue Tasks
```
🚨 OVERDUE (2)
• ⚠️ Submit project proposal
  📅 3 days overdue
  🔗 https://todoist.com/app/task/...
```

### 📅 Today's Schedule
```
📅 Today's Events (4)
• 14:00 - Team Meeting
  📍 Conference Room A
• 16:30 - Dentist Appointment
```

### ✅ Task List
```
📅 DUE TODAY (1)
• 🎯 Call the contractor
  🔗 https://todoist.com/app/task/...

⏰ COMING UP (3)
• Review facade quote
  📅 Tomorrow
  🔗 https://todoist.com/app/task/...
```

### 📧 Important Emails
```
📧 Important Emails (5)
• John Doe
  Project Update Required
• Jane Smith
  Meeting Reschedule Request
```

### 📸 Instagram Ideas
```
📸 Instagram Ideas (2)
• Renovierungsupdate
  ⏰ Best time: 18:00-20:00
• Material-Tipp
  ⏰ Best time: 18:00-20:00
```

---

## 🛠️ Management

### Commands
```bash
# Health check
./venv/bin/python -m src.cli health

# Send test briefing
./send_daily_briefing_whatsapp.sh

# View logs
tail -f logs/whatsapp_briefing.log

# Check automation
crontab -l
```

### Configuration
Edit `.env` file to customize:
- Briefing time
- Data sources
- API credentials

---

## 📱 Integrations

| Service | Purpose | Status |
|---------|---------|--------|
| 📧 UDAG Email | Read emails | ✅ Active |
| 📅 Apple iCloud | Calendar sync | ✅ Active |
| ✅ Todoist | Task management | ✅ Active |
| 📱 WhatsApp | Delivery | ✅ Active |
| 📸 Instagram | Content ideas | ✅ Active |

---

## 📖 Documentation

- [QUICKSTART_PRODUCTION.md](QUICKSTART_PRODUCTION.md) - Quick reference guide
- [PRODUCTION_GUIDE.md](PRODUCTION_GUIDE.md) - Complete production guide
- [SETUP.md](SETUP.md) - Initial setup instructions

---

## 🎯 Use Cases

Perfect for:
- 📅 **Busy Professionals** - Never miss a meeting or deadline
- 🏗️ **Project Managers** - Track tasks across multiple projects
- 📱 **Content Creators** - Get daily post ideas
- 👨‍👩‍👧‍👦 **Families** - Coordinate shared calendars
- 🚀 **Entrepreneurs** - Stay organized and productive

---

## 🔐 Security

- ✅ All credentials stored locally in `.env`
- ✅ Not committed to git (.gitignore)
- ✅ App-specific passwords used
- ✅ API-only access (no full account access)

---

## 🎉 You're All Set!

Liilaaa is running in production and will send your briefing every morning at 8:30 AM.

**Questions?** Check the docs or run `./venv/bin/python -m src.cli health`

---

<div align="center">

**Made with ❤️ for productive mornings**

📱 WhatsApp • 📅 Calendar • ✅ Tasks • 📸 Content

</div>

