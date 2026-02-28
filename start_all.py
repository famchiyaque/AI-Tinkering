"""
Startup Script for OpenClaw Project Management System
Starts all services (GitHub monitor, Notion sync, Discord bot)

Usage:
    python start_all.py [options]
    
Options:
    --github-only    Start only GitHub monitor
    --notion-only    Start only Notion sync
    --discord-only   Start only Discord bot
    --no-github      Start all except GitHub monitor
    --no-notion      Start all except Notion sync
    --no-discord     Start all except Discord bot
"""

import os
import sys
import time
import subprocess
import signal
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.expanduser('~/.openclaw/.env'))

# Track running processes
processes: List[subprocess.Popen] = []


def check_dependencies():
    """Check if all required packages are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'psycopg2',
        'github',
        'notion_client',
        'discord',
        'elevenlabs'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package if package != 'github' else 'github.Github')
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("✅ All dependencies installed\n")
    return True


def check_env_vars():
    """Check if required environment variables are set"""
    print("🔍 Checking environment variables...")
    
    required_vars = {
        'DATABASE_URL': 'PostgreSQL connection string',
        'GITHUB_TOKEN': 'GitHub personal access token',
        'GITHUB_REPO_OWNER': 'GitHub repository owner',
        'GITHUB_REPO_NAME': 'GitHub repository name',
        'NOTION_TOKEN': 'Notion integration token',
        'NOTION_DATABASE_ID': 'Notion database ID',
        'DISCORD_BOT_TOKEN': 'Discord bot token',
        'DISCORD_GUILD_ID': 'Discord server ID'
    }
    
    missing = []
    for var, description in required_vars.items():
        if not os.getenv(var):
            missing.append(f"  - {var}: {description}")
    
    if missing:
        print(f"\n❌ Missing environment variables:\n")
        print('\n'.join(missing))
        print("\nAdd these to ~/.openclaw/.env")
        return False
    
    print("✅ All required environment variables set\n")
    return True


def start_service(name: str, script: str, color: str = '\033[0m'):
    """Start a service script"""
    global processes
    
    print(f"{color}🚀 Starting {name}...\033[0m")
    
    try:
        # Start process
        process = subprocess.Popen(
            [sys.executable, script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        processes.append({
            'name': name,
            'process': process,
            'script': script,
            'color': color
        })
        
        print(f"{color}✅ {name} started (PID: {process.pid})\033[0m\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Failed to start {name}: {e}\n")
        return False


def stop_all_services():
    """Stop all running services"""
    print("\n\n🛑 Stopping all services...")
    
    for proc_info in processes:
        try:
            proc_info['process'].terminate()
            proc_info['process'].wait(timeout=5)
            print(f"  ✅ Stopped {proc_info['name']}")
        except subprocess.TimeoutExpired:
            proc_info['process'].kill()
            print(f"  ⚠️  Force killed {proc_info['name']}")
        except Exception as e:
            print(f"  ❌ Error stopping {proc_info['name']}: {e}")
    
    print("\n👋 All services stopped\n")


def signal_handler(sig, frame):
    """Handle Ctrl+C"""
    stop_all_services()
    sys.exit(0)


def monitor_services():
    """Monitor running services and display status"""
    print("\n" + "="*60)
    print("🎯 OpenClaw Project Management System")
    print("="*60)
    print("\nRunning services:")
    for proc_info in processes:
        print(f"  {proc_info['color']}● {proc_info['name']}\033[0m (PID: {proc_info['process'].pid})")
    
    print("\n" + "-"*60)
    print("📊 Live logs (Ctrl+C to stop):")
    print("-"*60 + "\n")
    
    # Monitor output from all processes
    import select
    
    while True:
        # Check if any process has died
        for proc_info in processes:
            if proc_info['process'].poll() is not None:
                print(f"\n❌ {proc_info['name']} has stopped unexpectedly!")
                print(f"   Restarting in 5 seconds...")
                time.sleep(5)
                start_service(proc_info['name'], proc_info['script'], proc_info['color'])
        
        # Read output from processes
        for proc_info in processes:
            try:
                # Non-blocking read
                line = proc_info['process'].stdout.readline()
                if line:
                    print(f"{proc_info['color']}[{proc_info['name']}]\033[0m {line.rstrip()}")
            except:
                pass
        
        time.sleep(0.1)


def main():
    """Main entry point"""
    # Parse arguments
    start_github = True
    start_notion = True
    start_discord = True
    
    if '--github-only' in sys.argv:
        start_notion = start_discord = False
    elif '--notion-only' in sys.argv:
        start_github = start_discord = False
    elif '--discord-only' in sys.argv:
        start_github = start_notion = False
    elif '--no-github' in sys.argv:
        start_github = False
    elif '--no-notion' in sys.argv:
        start_notion = False
    elif '--no-discord' in sys.argv:
        start_discord = False
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check environment variables
    if not check_env_vars():
        sys.exit(1)
    
    # Set up signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    # Start services
    print("="*60)
    print("🎯 Starting OpenClaw Project Management System")
    print("="*60 + "\n")
    
    if start_github:
        start_service("GitHub Monitor", "github_monitor.py", '\033[94m')  # Blue
        time.sleep(2)
    
    if start_notion:
        start_service("Notion Sync", "notion_sync.py", '\033[92m')  # Green
        time.sleep(2)
    
    if start_discord:
        start_service("Discord Bot", "discord_bot.py", '\033[95m')  # Magenta
        time.sleep(2)
    
    if not processes:
        print("❌ No services to start")
        sys.exit(1)
    
    # Monitor services
    try:
        monitor_services()
    except KeyboardInterrupt:
        stop_all_services()


if __name__ == "__main__":
    main()
