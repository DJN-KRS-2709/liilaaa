#!/bin/bash

# Liilaaa Daily Briefing via WhatsApp
# Sends daily briefing summary to WhatsApp and generates HTML version

LIILAAA_DIR="/Users/dejank/Github/liilaaa"
PYTHON_BIN="$LIILAAA_DIR/venv/bin/python"
LOG_DIR="$LIILAAA_DIR/logs"
LOG_FILE="$LOG_DIR/whatsapp_briefing.log"

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Log start time
echo "========================================" >> "$LOG_FILE"
echo "$(date '+%Y-%m-%d %H:%M:%S') - Starting daily briefing" >> "$LOG_FILE"

cd "$LIILAAA_DIR"

# Run the briefing script
"$PYTHON_BIN" << 'EOFPYTHON' >> "$LOG_FILE" 2>&1
import requests
from datetime import datetime
from src.connectors.calendar import CalendarConnector
from src.connectors.email import EmailConnector
from src.connectors.whatsapp import WhatsAppConnector
from src.social.content_planner import ContentPlanner
from jinja2 import Template

print(f"\n🔄 Generating briefing for {datetime.now().strftime('%A, %B %d, %Y')}...\n")

# Get all data
token = '4580dd54c3711466d4dcc759af00c41e0203dcd4'
headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
tasks_response = requests.get('https://api.todoist.com/rest/v2/tasks', headers=headers)
todoist_tasks = tasks_response.json()[:10]

calendar = CalendarConnector()
# Fetch 6 events from "Arbeit" calendar (today + upcoming if needed)
events = calendar.fetch_next_events(count=6, calendar_name="Arbeit")

email_conn = EmailConnector()
emails = email_conn.fetch_recent_emails(hours=24, limit=5)

planner = ContentPlanner()
ig_ideas = planner.generate_ideas(theme='Hausumbau & Renovierung', count=2)

print(f"✅ Data collected: {len(events)} events, {len(todoist_tasks)} tasks, {len(emails)} emails, {len(ig_ideas)} ideas\n")

# Generate HTML briefing
html_template = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Your Daily Plan - Liilaaa</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; background: #f5f5f7; margin: 0; padding: 20px; }
        .container { max-width: 800px; margin: 0 auto; background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.15); }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px 30px; text-align: center; }
        .header h1 { margin: 0 0 10px 0; font-size: 32px; font-weight: 700; }
        .header .date { font-size: 18px; opacity: 0.9; }
        .section { padding: 30px; border-bottom: 1px solid #e5e5e7; }
        .section:last-child { border-bottom: none; }
        .section-title { font-size: 24px; font-weight: 700; color: #1d1d1f; margin-bottom: 20px; display: flex; align-items: center; }
        .section-icon { font-size: 28px; margin-right: 12px; }
        .task, .event, .email, .ig-idea { margin-bottom: 18px; padding: 16px; background: #f9f9fb; border-radius: 8px; transition: transform 0.2s; }
        .task:hover, .event:hover, .email:hover, .ig-idea:hover { transform: translateX(4px); }
        .task { border-left: 5px solid #667eea; }
        .event { border-left: 5px solid #764ba2; }
        .email { border-left: 5px solid #007aff; }
        .ig-idea { border-left: 5px solid #ff3b30; background: #fff5f5; }
        .footer { background: linear-gradient(135deg, #f9f9fb 0%, #e5e5e7 100%); padding: 30px; text-align: center; }
        .footer .logo { font-size: 28px; font-weight: 700; color: #667eea; margin-bottom: 10px; }
        .footer .tagline { color: #86868b; font-size: 14px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>✨ Your Daily Plan</h1>
            <div class="date">{{ now.strftime('%A, %B %d, %Y') }}</div>
        </div>
        <div class="section">
            <div class="section-title"><span class="section-icon">📅</span>Today's Events ({{ events|length }})</div>
            {% for event in events %}
            <div class="event">
                <div style="font-weight: 700; font-size: 16px; color: #764ba2; margin-bottom: 6px;">
                    {% if event.is_all_day %}All Day{% else %}{{ event.starts_at.strftime('%H:%M') }} - {{ event.ends_at.strftime('%H:%M') }}{% endif %}
                </div>
                <div style="font-size: 18px; font-weight: 600; margin-bottom: 4px;">{{ event.title }}</div>
                {% if event.location %}<div style="font-size: 15px; color: #86868b;">📍 {{ event.location }}</div>{% endif %}
            </div>
            {% endfor %}
        </div>
        <div class="section">
            <div class="section-title"><span class="section-icon">✅</span>Your Todoist Tasks ({{ tasks|length }})</div>
            {% for task in tasks %}
            <div class="task">
                <div style="font-size: 16px; font-weight: 600;">{{ task.content }}</div>
                {% if task.get('due') %}<div style="font-size: 14px; color: #86868b; margin-top: 6px;">📅 Due: {{ task.due.get('string', 'No date') }}</div>{% endif %}
            </div>
            {% endfor %}
        </div>
        <div class="section">
            <div class="section-title"><span class="section-icon">📧</span>Important Emails ({{ emails|length }})</div>
            {% for email in emails %}
            <div class="email">
                <div style="font-weight: 700; font-size: 15px; color: #1d1d1f; margin-bottom: 4px;">{{ email.sender_name }}</div>
                <div style="font-size: 17px; color: #007aff; font-weight: 600; margin-bottom: 6px;">{{ email.subject }}</div>
                <div style="font-size: 14px; color: #666; line-height: 1.4;">{{ email.body_preview[:150] }}...</div>
            </div>
            {% endfor %}
        </div>
        <div class="section">
            <div class="section-title"><span class="section-icon">📸</span>Instagram Post Ideas for @haus_momster</div>
            {% for idea in ig_ideas %}
            <div class="ig-idea">
                <div style="font-weight: 700; color: #ff3b30; font-size: 18px; margin-bottom: 10px;">💡 {{ idea.title }}</div>
                <div style="font-size: 15px; margin-bottom: 12px; color: #666;">{{ idea.description }}</div>
                <div style="background: white; padding: 14px; border-radius: 6px; font-size: 15px; white-space: pre-line; line-height: 1.5; border: 1px solid #ffe5e5;">{{ idea.caption }}</div>
                <div style="margin-top: 10px; font-size: 13px; color: #666; font-weight: 600;">#{{ " #".join(idea.hashtags[:5]) }}</div>
                <div style="margin-top: 8px; font-size: 13px; color: #86868b;">⏰ Best time to post: {{ idea.best_time }}</div>
            </div>
            {% endfor %}
        </div>
        <div class="footer">
            <div class="logo">Liilaaa</div>
            <div class="tagline">Your AI Assistant • Calendar · Tasks · Email · Instagram</div>
        </div>
    </div>
</body>
</html>
'''

template = Template(html_template)
html_content = template.render(now=datetime.now(), events=events, tasks=todoist_tasks, emails=emails, ig_ideas=ig_ideas)

# Save HTML
with open('/Users/dejank/Github/liilaaa/daily_briefing.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("✅ HTML briefing saved\n")

# Send WhatsApp notifications as 4 separate messages
import time

whatsapp = WhatsAppConnector(
    phone_number="491637984021",
    api_key="6553003"
)

print("📱 Sending WhatsApp briefing in 4 messages...\n")

# Message 1: Events
success1 = whatsapp.send_events_message(events)
print(f"{'✅' if success1 else '❌'} Events message")
time.sleep(2)  # Wait 2 seconds between messages

# Message 2: Tasks
success2 = whatsapp.send_tasks_message(todoist_tasks)
print(f"{'✅' if success2 else '❌'} Tasks message")
time.sleep(2)

# Message 3: Emails
success3 = whatsapp.send_emails_message(emails)
print(f"{'✅' if success3 else '❌'} Emails message")
time.sleep(2)

# Message 4: Instagram Ideas
success4 = whatsapp.send_instagram_message(ig_ideas)
print(f"{'✅' if success4 else '❌'} Instagram message")

# Summary
if all([success1, success2, success3, success4]):
    print("\n✅ All 4 WhatsApp messages sent successfully!")
    print(f"📱 Delivered to: +49 163 798 4021")
    print(f"📊 Details: {len(events)} events, {len(todoist_tasks)} tasks, {len(emails)} emails, {len(ig_ideas)} ideas")
else:
    failed_count = [success1, success2, success3, success4].count(False)
    print(f"\n⚠️  {failed_count} message(s) failed to send")

EOFPYTHON

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - ✅ Briefing sent successfully" >> "$LOG_FILE"
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - ❌ Briefing failed with exit code $EXIT_CODE" >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"

