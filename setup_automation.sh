#!/bin/bash

# Liilaaa Automation Setup
# Sets up daily WhatsApp briefing at 8:30 AM

LIILAAA_DIR="/Users/dejank/Github/liilaaa"
BRIEFING_SCRIPT="$LIILAAA_DIR/send_daily_briefing_whatsapp.sh"

echo "🔧 Setting up Liilaaa daily briefing automation..."
echo ""

# Create log directory
mkdir -p "$LIILAAA_DIR/logs"

# Cron job command (8:30 AM every day)
CRON_COMMAND="30 8 * * * $BRIEFING_SCRIPT"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -F "$BRIEFING_SCRIPT" > /dev/null; then
    echo "⚠️  Cron job already exists. Removing old one..."
    crontab -l 2>/dev/null | grep -vF "$BRIEFING_SCRIPT" | crontab -
fi

# Add new cron job
echo "📅 Adding cron job for 8:30 AM daily..."
(crontab -l 2>/dev/null; echo "# Liilaaa Daily Briefing via WhatsApp"; echo "$CRON_COMMAND") | crontab -

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "✅ AUTOMATION CONFIGURED SUCCESSFULLY!"
    echo "============================================================"
    echo ""
    echo "📱 WhatsApp Briefing Schedule:"
    echo "   • Time: 8:30 AM (Europe/Berlin)"
    echo "   • Frequency: Every day"
    echo "   • Delivery: WhatsApp +49 163 798 4021"
    echo ""
    echo "📊 Your briefing includes:"
    echo "   ✓ Calendar Events (Apple iCloud Familie)"
    echo "   ✓ Todoist Tasks"
    echo "   ✓ Important Emails (UDAG)"
    echo "   ✓ Instagram Content Ideas (@haus_momster)"
    echo ""
    echo "📝 Logs saved to: $LIILAAA_DIR/logs/whatsapp_briefing.log"
    echo ""
    echo "🧪 To test now:"
    echo "   $BRIEFING_SCRIPT"
    echo ""
    echo "📋 View cron jobs:"
    echo "   crontab -l"
    echo ""
    echo "🛑 To stop automation:"
    echo "   crontab -e (then delete the Liilaaa line)"
    echo ""
    echo "============================================================"
    echo "🎉 Liilaaa will send your briefing tomorrow at 8:30 AM!"
    echo "============================================================"
else
    echo "❌ Failed to set up cron job"
    echo "You may need to grant Terminal cron access in System Preferences > Privacy & Security"
fi


