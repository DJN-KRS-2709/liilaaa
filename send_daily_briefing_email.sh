#!/bin/bash

# Liilaaa Daily Briefing via Email
# Sends professional HTML briefing email every morning at 8:30 AM

LIILAAA_DIR="/Users/dejank/Github/liilaaa"
PYTHON_BIN="$LIILAAA_DIR/venv/bin/python"
LOG_DIR="$LIILAAA_DIR/logs"
LOG_FILE="$LOG_DIR/email_briefing.log"

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Log start time
echo "========================================" >> "$LOG_FILE"
echo "$(date '+%Y-%m-%d %H:%M:%S') - Starting daily email briefing" >> "$LOG_FILE"

cd "$LIILAAA_DIR"

# Run the briefing script
"$PYTHON_BIN" << 'EOFPYTHON' >> "$LOG_FILE" 2>&1
import requests
from datetime import datetime
from src.connectors.calendar import CalendarConnector
from src.connectors.email import EmailConnector
from src.social.content_planner import ContentPlanner
from jinja2 import Template

print(f"\n🔄 Generating briefing for {datetime.now().strftime('%A, %B %d, %Y')}...\n")

# Get all data
token = '4580dd54c3711466d4dcc759af00c41e0203dcd4'
headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
tasks_response = requests.get('https://api.todoist.com/rest/v2/tasks', headers=headers)
todoist_tasks = tasks_response.json()

calendar = CalendarConnector()
events = calendar.fetch_next_events(count=6, calendar_name="Arbeit")

email_conn = EmailConnector()
emails = email_conn.fetch_recent_emails(hours=24, limit=10)

planner = ContentPlanner()
ig_ideas = planner.generate_ideas(theme='Hausumbau & Renovierung', count=2)

print(f"✅ Data collected: {len(events)} events, {len(todoist_tasks)} tasks, {len(emails)} emails, {len(ig_ideas)} ideas\n")

# Professional Business HTML Template
html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily Briefing - Liilaaa</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; 
            line-height: 1.6; 
            color: #2c3e50; 
            background: #ecf0f1; 
            padding: 20px; 
        }
        .email-wrapper { 
            max-width: 700px; 
            margin: 0 auto; 
            background: #ffffff; 
            box-shadow: 0 2px 8px rgba(0,0,0,0.1); 
        }
        .header { 
            background: #34495e; 
            color: #ffffff; 
            padding: 30px 40px; 
            border-bottom: 4px solid #2c3e50; 
        }
        .header h1 { 
            font-size: 28px; 
            font-weight: 300; 
            letter-spacing: 0.5px; 
            margin-bottom: 8px; 
        }
        .header .date { 
            font-size: 14px; 
            color: #bdc3c7; 
            text-transform: uppercase; 
            letter-spacing: 1px; 
        }
        .content { padding: 40px; }
        
        .section { 
            margin-bottom: 40px; 
            border-bottom: 1px solid #ecf0f1; 
            padding-bottom: 30px; 
        }
        .section:last-child { 
            border-bottom: none; 
            margin-bottom: 0; 
            padding-bottom: 0; 
        }
        
        .section-header { 
            background: #34495e; 
            color: #ffffff; 
            padding: 12px 20px; 
            margin: 0 -40px 25px -40px; 
            font-size: 16px; 
            font-weight: 600; 
            text-transform: uppercase; 
            letter-spacing: 1px; 
        }
        
        .item { 
            margin-bottom: 20px; 
            padding: 20px; 
            background: #f8f9fa; 
            border-left: 3px solid #34495e; 
        }
        .item:last-child { margin-bottom: 0; }
        
        .item-header { 
            display: flex; 
            justify-content: space-between; 
            align-items: baseline; 
            margin-bottom: 8px; 
        }
        .item-title { 
            font-size: 16px; 
            font-weight: 600; 
            color: #2c3e50; 
            flex: 1; 
        }
        .item-meta { 
            font-size: 13px; 
            color: #7f8c8d; 
            white-space: nowrap; 
            margin-left: 15px; 
        }
        .item-detail { 
            font-size: 14px; 
            color: #7f8c8d; 
            margin-top: 6px; 
        }
        .item-description { 
            font-size: 14px; 
            color: #34495e; 
            margin-top: 10px; 
            line-height: 1.5; 
        }
        
        /* Event specific */
        .event { border-left-color: #3498db; }
        
        /* Task specific */
        .task { border-left-color: #2ecc71; }
        .task-overdue { border-left-color: #e74c3c; background: #fef5f5; }
        .task-today { border-left-color: #f39c12; background: #fef9f3; }
        .task-link { 
            display: inline-block; 
            margin-top: 8px; 
            font-size: 13px; 
            color: #3498db; 
            text-decoration: none; 
        }
        .task-link:hover { text-decoration: underline; }
        
        /* Email specific */
        .email { border-left-color: #9b59b6; }
        .email-sender { 
            font-weight: 600; 
            color: #2c3e50; 
            margin-bottom: 4px; 
        }
        .email-subject { 
            font-size: 15px; 
            font-weight: 500; 
            color: #34495e; 
            margin-bottom: 8px; 
        }
        .email-preview { 
            font-size: 13px; 
            color: #7f8c8d; 
            line-height: 1.4; 
        }
        
        /* Instagram specific */
        .instagram { border-left-color: #e91e63; }
        .instagram-title { 
            font-size: 16px; 
            font-weight: 600; 
            color: #2c3e50; 
            margin-bottom: 10px; 
        }
        .instagram-caption { 
            background: #ffffff; 
            padding: 15px; 
            border: 1px solid #e0e0e0; 
            border-radius: 4px; 
            margin: 12px 0; 
            font-size: 14px; 
            color: #34495e; 
            white-space: pre-line; 
            line-height: 1.6; 
        }
        .instagram-hashtags { 
            font-size: 13px; 
            color: #e91e63; 
            margin-top: 10px; 
        }
        
        .footer { 
            background: #f8f9fa; 
            padding: 25px 40px; 
            text-align: center; 
            border-top: 1px solid #ecf0f1; 
        }
        .footer-logo { 
            font-size: 20px; 
            font-weight: 300; 
            color: #34495e; 
            margin-bottom: 8px; 
        }
        .footer-text { 
            font-size: 12px; 
            color: #95a5a6; 
        }
        
        .badge { 
            display: inline-block; 
            padding: 3px 10px; 
            font-size: 11px; 
            font-weight: 600; 
            text-transform: uppercase; 
            border-radius: 3px; 
            margin-left: 10px; 
        }
        .badge-overdue { background: #e74c3c; color: white; }
        .badge-today { background: #f39c12; color: white; }
        .badge-soon { background: #3498db; color: white; }
    </style>
</head>
<body>
    <div class="email-wrapper">
        <div class="header">
            <h1>Daily Briefing</h1>
            <div class="date">{{ now.strftime('%A, %B %d, %Y') }}</div>
        </div>
        
        <div class="content">
            <!-- Calendar Events -->
            <div class="section">
                <div class="section-header">Calendar Events ({{ events|length }})</div>
                {% if events %}
                    {% for event in events %}
                    <div class="item event">
                        <div class="item-header">
                            <div class="item-title">{{ event.title }}</div>
                            <div class="item-meta">
                                {% if event.is_all_day %}
                                    All Day
                                {% else %}
                                    {{ event.starts_at.strftime('%H:%M') }}{% if event.ends_at %} - {{ event.ends_at.strftime('%H:%M') }}{% endif %}
                                {% endif %}
                            </div>
                        </div>
                        {% if event.starts_at.date() > now.date() %}
                        <div class="item-detail">{{ event.starts_at.strftime('%A, %B %d') }}</div>
                        {% endif %}
                        {% if event.location %}
                        <div class="item-detail">Location: {{ event.location }}</div>
                        {% endif %}
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item event">
                        <div class="item-title">No events scheduled</div>
                    </div>
                {% endif %}
            </div>
            
            <!-- Todoist Tasks -->
            <div class="section">
                <div class="section-header">Tasks ({{ tasks|length }})</div>
                {% if tasks %}
                    {% set ns = namespace(overdue=[], today=[], soon=[], other=[]) %}
                    {% for task in tasks %}
                        {% if task.get('due') and task['due'].get('date') %}
                            {% set due_date = task['due']['date'] %}
                            {% if due_date < now.strftime('%Y-%m-%d') %}
                                {% set _ = ns.overdue.append(task) %}
                            {% elif due_date == now.strftime('%Y-%m-%d') %}
                                {% set _ = ns.today.append(task) %}
                            {% else %}
                                {% set _ = ns.soon.append(task) %}
                            {% endif %}
                        {% else %}
                            {% set _ = ns.other.append(task) %}
                        {% endif %}
                    {% endfor %}
                    
                    {% for task in ns.overdue %}
                    <div class="item task task-overdue">
                        <div class="item-header">
                            <div class="item-title">{{ task.content }}</div>
                            <span class="badge badge-overdue">Overdue</span>
                        </div>
                        {% if task.get('due') %}
                        <div class="item-detail">Due: {{ task.due.get('string', '') }}</div>
                        {% endif %}
                        <a href="https://todoist.com/app/task/{{ task.id }}" class="task-link">View in Todoist →</a>
                    </div>
                    {% endfor %}
                    
                    {% for task in ns.today %}
                    <div class="item task task-today">
                        <div class="item-header">
                            <div class="item-title">{{ task.content }}</div>
                            <span class="badge badge-today">Today</span>
                        </div>
                        <a href="https://todoist.com/app/task/{{ task.id }}" class="task-link">View in Todoist →</a>
                    </div>
                    {% endfor %}
                    
                    {% for task in ns.soon %}
                    <div class="item task">
                        <div class="item-header">
                            <div class="item-title">{{ task.content }}</div>
                            {% if task.get('due') %}
                            <span class="badge badge-soon">{{ task.due.get('string', '') }}</span>
                            {% endif %}
                        </div>
                        <a href="https://todoist.com/app/task/{{ task.id }}" class="task-link">View in Todoist →</a>
                    </div>
                    {% endfor %}
                    
                    {% for task in ns.other %}
                    <div class="item task">
                        <div class="item-title">{{ task.content }}</div>
                        {% if task.get('due') %}
                        <div class="item-detail">Due: {{ task.due.get('string', '') }}</div>
                        {% endif %}
                        <a href="https://todoist.com/app/task/{{ task.id }}" class="task-link">View in Todoist →</a>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item task">
                        <div class="item-title">No active tasks</div>
                    </div>
                {% endif %}
            </div>
            
            <!-- Important Emails -->
            <div class="section">
                <div class="section-header">Important Emails ({{ emails|length }})</div>
                {% if emails %}
                    {% for email in emails %}
                    <div class="item email">
                        <div class="email-sender">{{ email.sender_name }}</div>
                        <div class="email-subject">{{ email.subject }}</div>
                        <div class="email-preview">{{ email.body_preview[:200] }}...</div>
                        <div class="item-detail">{{ email.received_at.strftime('%H:%M, %B %d') }}</div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item email">
                        <div class="item-title">No new emails</div>
                    </div>
                {% endif %}
            </div>
            
            <!-- Instagram Content Ideas -->
            <div class="section">
                <div class="section-header">Instagram Content Ideas</div>
                {% if ig_ideas %}
                    {% for idea in ig_ideas %}
                    <div class="item instagram">
                        <div class="instagram-title">{{ idea.title }}</div>
                        <div class="item-description">{{ idea.description }}</div>
                        <div class="instagram-caption">{{ idea.caption }}</div>
                        <div class="instagram-hashtags">#{{ " #".join(idea.hashtags) }}</div>
                        <div class="item-detail">Best time to post: {{ idea.best_time }}</div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item instagram">
                        <div class="item-title">No content ideas available</div>
                    </div>
                {% endif %}
            </div>
        </div>
        
        <div class="footer">
            <div class="footer-logo">Liilaaa</div>
            <div class="footer-text">Your Personal AI Assistant</div>
        </div>
    </div>
</body>
</html>
'''

template = Template(html_template)
html_content = template.render(now=datetime.now(), events=events, tasks=todoist_tasks, emails=emails, ig_ideas=ig_ideas)

# Save HTML for backup
with open('/Users/dejank/Github/liilaaa/daily_briefing.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("✅ HTML briefing generated\n")

# Send email
print("📧 Sending email to lejla@concept-district.com...\n")

try:
    email_conn.send_email(
        to="lejla@concept-district.com",
        subject=f"Daily Briefing - {datetime.now().strftime('%A, %B %d')}",
        html_body=html_content
    )
    print("✅ Email sent successfully!")
    print(f"📨 From: liilaaassistant@gmail.com")
    print(f"📬 To: lejla@concept-district.com")
    print(f"📊 Details: {len(events)} events, {len(todoist_tasks)} tasks, {len(emails)} emails, {len(ig_ideas)} ideas")
except Exception as e:
    print(f"❌ Failed to send email: {e}")

EOFPYTHON

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - ✅ Briefing email sent successfully" >> "$LOG_FILE"
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - ❌ Briefing failed with exit code $EXIT_CODE" >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"


