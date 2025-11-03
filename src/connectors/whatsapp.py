"""WhatsApp connector using CallMeBot API."""

import requests
from urllib.parse import quote
from datetime import datetime


class WhatsAppConnector:
    """Connector for WhatsApp via CallMeBot API."""

    def __init__(self, phone_number: str, api_key: str):
        """Initialize WhatsApp connector.
        
        Args:
            phone_number: Phone number with country code (no + sign)
            api_key: CallMeBot API key
        """
        self.phone_number = phone_number
        self.api_key = api_key
        self.base_url = "https://api.callmebot.com/whatsapp.php"

    def send_message(self, message: str) -> bool:
        """Send a WhatsApp message.
        
        Args:
            message: Message text to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # URL encode the message
            encoded_message = quote(message)
            
            # Build request URL
            url = f"{self.base_url}?phone={self.phone_number}&text={encoded_message}&apikey={self.api_key}"
            
            # Send request
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                print(f"✅ WhatsApp message sent to +{self.phone_number}")
                return True
            else:
                print(f"❌ Failed to send WhatsApp message: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending WhatsApp message: {e}")
            return False

    def send_briefing_detailed(self, events: list, tasks: list, 
                                 emails: list, ideas: list) -> bool:
        """Send a detailed daily briefing via WhatsApp.
        
        Args:
            events: List of calendar event objects
            tasks: List of Todoist task objects
            emails: List of email objects
            ideas: List of Instagram idea objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        message = "✨ *Your Daily Briefing*\n"
        message += f"_{datetime.now().strftime('%A, %b %d')}_\n\n"
        
        # Calendar Events (show 4 max to save space)
        if events:
            message += f"📅 *Events ({len(events)})*\n"
            for event in events[:4]:  # Show 4 events
                # Check if event is today or upcoming
                from datetime import datetime as dt
                today = dt.now().date()
                event_date = event.starts_at.date()
                
                if event_date > today:
                    # Show date for future events
                    date_str = event.starts_at.strftime('%a %d.%m')
                    time_str = "All Day" if event.is_all_day else event.starts_at.strftime('%H:%M')
                    message += f"• {date_str} {time_str} - {event.title}\n"
                else:
                    # Today's events - just show time
                    time_str = "All Day" if event.is_all_day else event.starts_at.strftime('%H:%M')
                    message += f"• {time_str} - {event.title}\n"
            
            if len(events) > 4:
                message += f"_...+{len(events) - 4} more_\n"
            message += "\n"
        
        # Todoist Tasks - Prioritized (show 5 max)
        if tasks:
            from datetime import datetime as dt, timedelta
            
            # Categorize tasks by urgency
            overdue_tasks = []
            due_today = []
            due_soon = []
            other_tasks = []
            
            today = dt.now().date()
            
            for task in tasks:
                if task.get('due') and task['due'].get('date'):
                    try:
                        due_date_str = task['due']['date']
                        due_date = dt.strptime(due_date_str, '%Y-%m-%d').date()
                        
                        if due_date < today:
                            overdue_tasks.append(task)
                        elif due_date == today:
                            due_today.append(task)
                        elif due_date <= today + timedelta(days=3):
                            due_soon.append(task)
                        else:
                            other_tasks.append(task)
                    except:
                        other_tasks.append(task)
                else:
                    other_tasks.append(task)
            
            # Build message with prioritized tasks (max 5)
            total_shown = 0
            max_tasks = 5
            
            # Show overdue tasks first
            if overdue_tasks and total_shown < max_tasks:
                message += f"🚨 *OVERDUE ({len(overdue_tasks)})*\n"
                for task in overdue_tasks[:max_tasks - total_shown]:
                    days_overdue = (today - dt.strptime(task['due']['date'], '%Y-%m-%d').date()).days
                    message += f"• {task['content']}\n"
                    message += f"  ⚠️ {days_overdue}d overdue → todoist.com/app/task/{task['id']}\n"
                    total_shown += 1
                message += "\n"
            
            # Show tasks due today
            if due_today and total_shown < max_tasks:
                message += f"📅 *TODAY ({len(due_today)})*\n"
                for task in due_today[:max_tasks - total_shown]:
                    message += f"• {task['content']}\n"
                    message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                    total_shown += 1
                message += "\n"
            
            # Show tasks due soon
            if due_soon and total_shown < max_tasks:
                message += f"⏰ *SOON ({len(due_soon)})*\n"
                for task in due_soon[:max_tasks - total_shown]:
                    due_str = task['due'].get('string', '')
                    message += f"• {task['content']} ({due_str})\n"
                    message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                    total_shown += 1
                message += "\n"
            
            # Show count if there are more tasks
            total_tasks = len(overdue_tasks) + len(due_today) + len(due_soon) + len(other_tasks)
            if total_tasks > total_shown:
                message += f"_...+{total_tasks - total_shown} more tasks_\n\n"
        
        # Important Emails (2 max)
        if emails:
            message += f"📧 *Emails ({len(emails)})*\n"
            for email in emails[:2]:  # Limit to 2 emails
                message += f"• {email.sender_name}: {email.subject[:40]}\n"
            if len(emails) > 2:
                message += f"_...+{len(emails) - 2} more_\n"
            message += "\n"
        
        # Instagram Ideas (1 max to save space)
        if ideas:
            message += f"📸 *Instagram Ideas ({len(ideas)})*\n"
            idea = ideas[0]
            message += f"• {idea.title}\n"
            message += f"  {idea.description[:60]}...\n"
            message += f"  ⏰ {idea.best_time}\n"
            if idea.hashtags:
                message += f"  🏷️ #{idea.hashtags[0]} #{idea.hashtags[1]}\n"
            if len(ideas) > 1:
                message += f"_...+{len(ideas) - 1} more ideas_\n"
            message += "\n"
        
        # Footer
        message += "🚀 _Liilaaa Assistant_"
        
        return self.send_message(message)
    
    def send_events_message(self, events: list) -> bool:
        """Send calendar events as a separate WhatsApp message.
        
        Args:
            events: List of calendar event objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        from datetime import datetime as dt
        
        message = f"📅 *EVENTS ({len(events)})*\n"
        message += f"_{dt.now().strftime('%A, %b %d')}_\n\n"
        
        if events:
            for event in events[:6]:  # Show up to 6 events
                today = dt.now().date()
                event_date = event.starts_at.date()
                
                if event_date > today:
                    # Future events - show date
                    date_str = event.starts_at.strftime('%a %d.%m')
                    time_str = "All Day" if event.is_all_day else event.starts_at.strftime('%H:%M')
                    message += f"• {date_str} {time_str}\n  {event.title}\n"
                else:
                    # Today's events
                    time_str = "All Day" if event.is_all_day else event.starts_at.strftime('%H:%M')
                    message += f"• {time_str}\n  {event.title}\n"
                
                if event.location:
                    message += f"  📍 {event.location}\n"
            
            if len(events) > 6:
                message += f"\n_+{len(events) - 6} more events_"
        else:
            message += "No events scheduled"
        
        return self.send_message(message)
    
    def send_tasks_message(self, tasks: list) -> bool:
        """Send Todoist tasks as a separate WhatsApp message.
        
        Args:
            tasks: List of Todoist task objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        from datetime import datetime as dt, timedelta
        
        message = f"✅ *TASKS ({len(tasks)})*\n\n"
        
        if not tasks:
            message += "No active tasks"
            return self.send_message(message)
        
        # Categorize tasks
        overdue_tasks = []
        due_today = []
        due_soon = []
        other_tasks = []
        
        today = dt.now().date()
        
        for task in tasks:
            if task.get('due') and task['due'].get('date'):
                try:
                    due_date = dt.strptime(task['due']['date'], '%Y-%m-%d').date()
                    
                    if due_date < today:
                        overdue_tasks.append(task)
                    elif due_date == today:
                        due_today.append(task)
                    elif due_date <= today + timedelta(days=3):
                        due_soon.append(task)
                    else:
                        other_tasks.append(task)
                except:
                    other_tasks.append(task)
            else:
                other_tasks.append(task)
        
        # Build message (show all tasks)
        total_shown = 0
        max_tasks = 100  # Show all tasks
        
        # Overdue tasks
        if overdue_tasks and total_shown < max_tasks:
            message += f"🚨 *OVERDUE ({len(overdue_tasks)})*\n"
            for task in overdue_tasks[:max_tasks - total_shown]:
                days = (today - dt.strptime(task['due']['date'], '%Y-%m-%d').date()).days
                message += f"• {task['content']}\n"
                message += f"  ⚠️ {days}d overdue\n"
                message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                total_shown += 1
            message += "\n"
        
        # Due today
        if due_today and total_shown < max_tasks:
            message += f"📅 *TODAY ({len(due_today)})*\n"
            for task in due_today[:max_tasks - total_shown]:
                message += f"• {task['content']}\n"
                message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                total_shown += 1
            message += "\n"
        
        # Due soon
        if due_soon and total_shown < max_tasks:
            message += f"⏰ *NEXT 3 DAYS ({len(due_soon)})*\n"
            for task in due_soon[:max_tasks - total_shown]:
                message += f"• {task['content']}\n"
                message += f"  📅 {task['due'].get('string', '')}\n"
                message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                total_shown += 1
            message += "\n"
        
        # Other tasks (if space left)
        if other_tasks and total_shown < max_tasks:
            remaining = max_tasks - total_shown
            message += f"📝 *OTHER ({len(other_tasks)})*\n"
            for task in other_tasks[:remaining]:
                message += f"• {task['content']}\n"
                if task.get('due'):
                    message += f"  📅 {task['due'].get('string', '')}\n"
                message += f"  🔗 todoist.com/app/task/{task['id']}\n"
                total_shown += 1
            message += "\n"
        
        return self.send_message(message)
    
    def send_emails_message(self, emails: list) -> bool:
        """Send important emails as a separate WhatsApp message.
        
        Args:
            emails: List of email objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        message = f"📧 *EMAILS ({len(emails)})*\n\n"
        
        if emails:
            for email in emails:  # Show all emails
                message += f"• *{email.sender_name}*\n"
                message += f"  {email.subject}\n\n"
        else:
            message += "No new emails"
        
        return self.send_message(message)
    
    def send_instagram_message(self, ideas: list) -> bool:
        """Send Instagram ideas as a separate WhatsApp message.
        
        Args:
            ideas: List of Instagram idea objects
            
        Returns:
            True if sent successfully, False otherwise
        """
        message = f"📸 *INSTAGRAM IDEAS ({len(ideas)})*\n"
        message += "_for @haus_momster_\n\n"
        
        if ideas:
            for i, idea in enumerate(ideas[:2], 1):  # Show top 2
                message += f"*{i}. {idea.title}*\n"
                message += f"{idea.description}\n\n"
                message += f"⏰ Best time: {idea.best_time}\n"
                
                if idea.hashtags:
                    hashtags = " ".join([f"#{tag}" for tag in idea.hashtags[:5]])
                    message += f"🏷️ {hashtags}\n\n"
            
            if len(ideas) > 2:
                message += f"_+{len(ideas) - 2} more ideas_"
        else:
            message += "No ideas generated yet"
        
        return self.send_message(message)
        
    def send_briefing_summary(self, events_count: int, tasks_count: int, 
                             emails_count: int, ideas_count: int, 
                             briefing_url: str = None) -> bool:
        """Send a daily briefing summary via WhatsApp (legacy method).
        
        Args:
            events_count: Number of calendar events
            tasks_count: Number of tasks
            emails_count: Number of important emails
            ideas_count: Number of Instagram ideas
            briefing_url: Optional URL to full briefing
            
        Returns:
            True if sent successfully, False otherwise
        """
        message = f"""✨ *Your Daily Briefing*

📅 *{events_count}* Calendar Events
✅ *{tasks_count}* Todoist Tasks  
📧 *{emails_count}* Important Emails
📸 *{ideas_count}* Instagram Ideas

🎯 Your day is planned and ready!"""

        if briefing_url:
            message += f"\n\n🔗 View full briefing:\n{briefing_url}"

        return self.send_message(message)

