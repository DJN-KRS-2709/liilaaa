#!/bin/bash

# Liilaaa Daily Briefing Management Script
# Manage the launchd service for automated email delivery

PLIST_PATH="$HOME/Library/LaunchAgents/com.liilaaa.dailybriefing.plist"
SERVICE_NAME="com.liilaaa.dailybriefing"

case "$1" in
    start)
        echo "🚀 Starting Liilaaa Daily Briefing service..."
        launchctl load "$PLIST_PATH" 2>/dev/null || launchctl start "$SERVICE_NAME"
        echo "✅ Service started"
        ;;
    
    stop)
        echo "⏸️  Stopping Liilaaa Daily Briefing service..."
        launchctl unload "$PLIST_PATH" 2>/dev/null
        echo "✅ Service stopped"
        ;;
    
    restart)
        echo "🔄 Restarting Liilaaa Daily Briefing service..."
        launchctl unload "$PLIST_PATH" 2>/dev/null
        sleep 1
        launchctl load "$PLIST_PATH"
        echo "✅ Service restarted"
        ;;
    
    status)
        echo "📊 Liilaaa Daily Briefing Status:"
        echo "-----------------------------------"
        if launchctl list | grep -q "$SERVICE_NAME"; then
            echo "✅ Service is LOADED"
            launchctl print gui/$(id -u)/$SERVICE_NAME 2>&1 | grep -A 5 "state ="
        else
            echo "❌ Service is NOT loaded"
        fi
        echo ""
        echo "📅 Schedule: Monday-Friday at 8:30 AM"
        echo "📧 Recipient: lejla@concept-district.com"
        echo "📨 Sender: liilaaassistant@gmail.com"
        ;;
    
    test)
        echo "🧪 Testing email delivery..."
        /Users/dejank/Github/liilaaa/send_daily_briefing_email.sh
        ;;
    
    logs)
        echo "📜 Recent logs:"
        echo "-----------------------------------"
        if [ -f "/Users/dejank/Github/liilaaa/logs/email_briefing.log" ]; then
            tail -30 /Users/dejank/Github/liilaaa/logs/email_briefing.log
        else
            echo "No logs found"
        fi
        ;;
    
    *)
        echo "Liilaaa Daily Briefing Management"
        echo "=================================="
        echo ""
        echo "Usage: $0 {start|stop|restart|status|test|logs}"
        echo ""
        echo "Commands:"
        echo "  start    - Start the automated email service"
        echo "  stop     - Stop the automated email service"
        echo "  restart  - Restart the service"
        echo "  status   - Check service status and schedule"
        echo "  test     - Send a test email immediately"
        echo "  logs     - View recent email delivery logs"
        echo ""
        exit 1
        ;;
esac

