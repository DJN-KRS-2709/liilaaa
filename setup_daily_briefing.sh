#!/bin/bash

# Liilaaa Daily Briefing Setup Script
# This script sets up a daily briefing at 7:30 AM

LIILAAA_DIR="/Users/dejank/Github/liilaaa"
PYTHON_BIN="$LIILAAA_DIR/venv/bin/python"
CLI_SCRIPT="$LIILAAA_DIR/src/cli.py"

# Create log directory
mkdir -p "$LIILAAA_DIR/logs"

# Create cron job command
CRON_COMMAND="30 7 * * * cd $LIILAAA_DIR && $PYTHON_BIN $CLI_SCRIPT send-briefing >> $LIILAAA_DIR/logs/briefing_cron.log 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "liilaaa"; then
    echo "⚠️  Liilaaa cron job already exists"
    echo "Current cron jobs:"
    crontab -l | grep liilaaa
else
    # Add cron job
    (crontab -l 2>/dev/null; echo "# Liilaaa Daily Briefing"; echo "$CRON_COMMAND") | crontab -
    echo "✅ Daily briefing scheduled for 7:30 AM every day"
    echo "📋 Cron job added:"
    echo "   $CRON_COMMAND"
fi

echo ""
echo "📧 Note: Currently configured to send to: lejla@concept-district.com"
echo "⚠️  SMTP Issue: smtp.udag.de won't relay to external addresses"
echo ""
echo "💡 Solutions:"
echo "   1. Set up Gmail SMTP (recommended)"
echo "   2. Use a different SMTP provider"
echo "   3. Or view briefings in browser: make briefing"
echo ""
echo "To test now: $PYTHON_BIN $CLI_SCRIPT send-briefing"


