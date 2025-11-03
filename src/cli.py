"""Command-line interface for Liilaaa."""

import sys
import click
from src.utils.health_check import run_health_check


@click.group()
def cli():
    """Liilaaa - Your AI Assistant"""
    pass


@cli.command()
def health():
    """Run system health check"""
    healthy = run_health_check()
    sys.exit(0 if healthy else 1)


@cli.command()
def test():
    """Send a test briefing now"""
    click.echo("🧪 Sending test briefing...")
    import subprocess
    result = subprocess.run([
        '/Users/dejank/Github/liilaaa/send_daily_briefing_whatsapp.sh'
    ])
    sys.exit(result.returncode)


@cli.command()
@click.option('--show-logs', is_flag=True, help='Show recent logs')
def status(show_logs):
    """Show Liilaaa status"""
    import subprocess
    import os
    
    click.echo("\n" + "="*60)
    click.echo("📊 LIILAAA STATUS")
    click.echo("="*60 + "\n")
    
    # Check if cron job is running
    result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
    if 'liilaaa' in result.stdout.lower() or 'send_daily_briefing' in result.stdout:
        click.echo("✅ Automation: ACTIVE (8:30 AM daily)")
    else:
        click.echo("⚠️  Automation: NOT CONFIGURED")
    
    # Check last run
    log_file = '/Users/dejank/Github/liilaaa/logs/whatsapp_briefing.log'
    if os.path.exists(log_file):
        with open(log_file, 'r') as f:
            lines = f.readlines()
            if lines:
                last_line = [l for l in lines if 'Briefing sent' in l or 'Briefing failed' in l]
                if last_line:
                    click.echo(f"📅 Last run: {last_line[-1].strip()}")
    
    click.echo("\n📱 Delivery: WhatsApp (+49 163 798 4021)")
    click.echo("⏰ Schedule: 8:30 AM Europe/Berlin")
    click.echo("📊 Includes: Calendar, Tasks, Emails, Instagram")
    
    if show_logs:
        click.echo("\n" + "="*60)
        click.echo("📋 RECENT LOGS")
        click.echo("="*60 + "\n")
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                lines = f.readlines()
                click.echo(''.join(lines[-20:]))  # Last 20 lines
    
    click.echo()


@cli.command()
def setup():
    """Run initial setup and configuration check"""
    click.echo("🔧 Running Liilaaa setup...\n")
    
    # Run health check
    healthy = run_health_check()
    
    if healthy:
        click.echo("\n✅ Setup complete! Liilaaa is ready to use.")
        click.echo("\n📋 Next steps:")
        click.echo("   1. Automation is already configured (8:30 AM daily)")
        click.echo("   2. Test now: liilaaa test")
        click.echo("   3. Check status: liilaaa status")
    else:
        click.echo("\n⚠️  Setup incomplete. Please check the errors above.")
        sys.exit(1)


if __name__ == '__main__':
    cli()
