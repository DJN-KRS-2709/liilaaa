"""Health check and system validation for production."""

import os
import logging
from datetime import datetime
from typing import Dict, List, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class HealthChecker:
    """System health checker."""
    
    def __init__(self):
        """Initialize health checker."""
        self.checks = []
        self.results = {}
    
    def check_all(self) -> Tuple[bool, Dict]:
        """Run all health checks.
        
        Returns:
            Tuple of (all_healthy, results_dict)
        """
        print("🏥 Running health checks...\n")
        
        all_healthy = True
        results = {
            "timestamp": datetime.now().isoformat(),
            "checks": {}
        }
        
        # Check configuration
        config_ok = self._check_configuration()
        results["checks"]["configuration"] = config_ok
        all_healthy = all_healthy and config_ok
        
        # Check email connection
        email_ok = self._check_email()
        results["checks"]["email"] = email_ok
        all_healthy = all_healthy and email_ok
        
        # Check calendar connection
        calendar_ok = self._check_calendar()
        results["checks"]["calendar"] = calendar_ok
        all_healthy = all_healthy and calendar_ok
        
        # Check Todoist connection
        todoist_ok = self._check_todoist()
        results["checks"]["todoist"] = todoist_ok
        all_healthy = all_healthy and todoist_ok
        
        # Check WhatsApp connection
        whatsapp_ok = self._check_whatsapp()
        results["checks"]["whatsapp"] = whatsapp_ok
        all_healthy = all_healthy and whatsapp_ok
        
        # Check file system
        filesystem_ok = self._check_filesystem()
        results["checks"]["filesystem"] = filesystem_ok
        all_healthy = all_healthy and filesystem_ok
        
        results["overall_status"] = "healthy" if all_healthy else "unhealthy"
        
        print(f"\n{'='*60}")
        if all_healthy:
            print("✅ ALL SYSTEMS HEALTHY")
        else:
            print("⚠️  SOME SYSTEMS UNHEALTHY - CHECK LOGS")
        print(f"{'='*60}\n")
        
        return all_healthy, results
    
    def _check_configuration(self) -> bool:
        """Check if all required configuration is present."""
        print("📋 Checking configuration...")
        
        required_vars = [
            "IMAP_HOST", "IMAP_USERNAME", "IMAP_PASSWORD",
            "CALDAV_USERNAME", "CALDAV_PASSWORD",
            "TODOIST_API_TOKEN",
            "WHATSAPP_PHONE", "WHATSAPP_API_KEY",
            "USER_EMAIL"
        ]
        
        missing = []
        for var in required_vars:
            if not os.getenv(var):
                missing.append(var)
        
        if missing:
            print(f"   ❌ Missing: {', '.join(missing)}")
            return False
        
        print("   ✅ All required configuration present")
        return True
    
    def _check_email(self) -> bool:
        """Check email connection."""
        print("📧 Checking email connection...")
        try:
            from src.connectors.email import EmailConnector
            conn = EmailConnector()
            conn.connect_imap()
            conn.disconnect_imap()
            print("   ✅ Email connection OK")
            return True
        except Exception as e:
            print(f"   ❌ Email connection failed: {e}")
            return False
    
    def _check_calendar(self) -> bool:
        """Check calendar connection."""
        print("📅 Checking calendar connection...")
        try:
            from src.connectors.calendar import CalendarConnector
            conn = CalendarConnector()
            conn.fetch_today_events()
            print("   ✅ Calendar connection OK")
            return True
        except Exception as e:
            print(f"   ❌ Calendar connection failed: {e}")
            return False
    
    def _check_todoist(self) -> bool:
        """Check Todoist connection."""
        print("✅ Checking Todoist connection...")
        try:
            import requests
            token = os.getenv('TODOIST_API_TOKEN')
            headers = {'Authorization': f'Bearer {token}'}
            response = requests.get('https://api.todoist.com/rest/v2/tasks', headers=headers, timeout=10)
            if response.status_code == 200:
                print("   ✅ Todoist connection OK")
                return True
            else:
                print(f"   ❌ Todoist returned status {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Todoist connection failed: {e}")
            return False
    
    def _check_whatsapp(self) -> bool:
        """Check WhatsApp connection."""
        print("📱 Checking WhatsApp connection...")
        try:
            phone = os.getenv('WHATSAPP_PHONE')
            api_key = os.getenv('WHATSAPP_API_KEY')
            if phone and api_key:
                print("   ✅ WhatsApp configuration OK")
                return True
            else:
                print("   ❌ WhatsApp configuration missing")
                return False
        except Exception as e:
            print(f"   ❌ WhatsApp check failed: {e}")
            return False
    
    def _check_filesystem(self) -> bool:
        """Check filesystem permissions and directories."""
        print("💾 Checking filesystem...")
        try:
            # Check data directory
            os.makedirs('/Users/dejank/Github/liilaaa/data', exist_ok=True)
            os.makedirs('/Users/dejank/Github/liilaaa/logs', exist_ok=True)
            
            # Test write permissions
            test_file = '/Users/dejank/Github/liilaaa/logs/.health_check'
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            
            print("   ✅ Filesystem OK")
            return True
        except Exception as e:
            print(f"   ❌ Filesystem check failed: {e}")
            return False


def run_health_check() -> bool:
    """Run complete health check.
    
    Returns:
        True if all systems healthy, False otherwise
    """
    checker = HealthChecker()
    healthy, results = checker.check_all()
    return healthy

