"""
Discord Bot for OpenClaw Project Management
Allows team to query project status, ask questions, and receive notifications
via Discord

Usage:
    python discord_bot.py

Environment variables required:
    DATABASE_URL - PostgreSQL connection string
    DISCORD_BOT_TOKEN - Discord bot token
    DISCORD_GUILD_ID - Discord server ID
    DISCORD_CHANNEL_UPDATES - Channel for project updates
    DISCORD_CHANNEL_STANDUPS - Channel for standup summaries
    DISCORD_CHANNEL_BLOCKERS - Channel for blocker alerts
    DISCORD_CHANNEL_ASK_BOT - Channel for bot queries
"""

import os
import sys
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.expanduser('~/.openclaw/.env'))

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL')
DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')
DISCORD_GUILD_ID = int(os.getenv('DISCORD_GUILD_ID', '0'))
DISCORD_CHANNEL_UPDATES = int(os.getenv('DISCORD_CHANNEL_UPDATES', '0'))
DISCORD_CHANNEL_STANDUPS = int(os.getenv('DISCORD_CHANNEL_STANDUPS', '0'))
DISCORD_CHANNEL_BLOCKERS = int(os.getenv('DISCORD_CHANNEL_BLOCKERS', '0'))
DISCORD_CHANNEL_ASK_BOT = int(os.getenv('DISCORD_CHANNEL_ASK_BOT', '0'))
PROJECT_NAME = os.getenv('PROJECT_NAME', 'Software Class Project')

# Validate configuration
if not all([DATABASE_URL, DISCORD_BOT_TOKEN, DISCORD_GUILD_ID]):
    print("❌ Error: Missing required environment variables")
    print("Required: DATABASE_URL, DISCORD_BOT_TOKEN, DISCORD_GUILD_ID")
    sys.exit(1)

# Setup Discord bot
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)


class DatabaseHelper:
    """Database query helper"""
    
    @staticmethod
    def get_db_connection():
        """Get database connection"""
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    
    @staticmethod
    def get_project_id():
        """Get project ID"""
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM projects WHERE name = %s", (PROJECT_NAME,))
        result = cur.fetchone()
        cur.close()
        conn.close()
        return result['id'] if result else None
    
    @staticmethod
    def get_project_status() -> Dict:
        """Get comprehensive project status"""
        project_id = DatabaseHelper.get_project_id()
        if not project_id:
            return {"error": "Project not found"}
        
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        # Get project summary using database function
        cur.execute("SELECT get_project_summary(%s)", (project_id,))
        summary = cur.fetchone()['get_project_summary']
        
        cur.close()
        conn.close()
        return summary
    
    @staticmethod
    def get_recent_activity(hours: int = 24) -> List[Dict]:
        """Get recent activity across all sources"""
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """SELECT * FROM recent_activity
               WHERE timestamp >= NOW() - INTERVAL '%s hours'
               ORDER BY timestamp DESC
               LIMIT 20""",
            (hours,)
        )
        activity = cur.fetchall()
        
        cur.close()
        conn.close()
        return [dict(a) for a in activity]
    
    @staticmethod
    def get_open_blockers() -> List[Dict]:
        """Get all open blockers"""
        project_id = DatabaseHelper.get_project_id()
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """SELECT * FROM blockers
               WHERE project_id = %s AND status = 'open'
               ORDER BY 
                   CASE severity
                       WHEN 'critical' THEN 1
                       WHEN 'high' THEN 2
                       WHEN 'medium' THEN 3
                       WHEN 'low' THEN 4
                   END,
                   created_at ASC""",
            (project_id,)
        )
        blockers = cur.fetchall()
        
        cur.close()
        conn.close()
        return [dict(b) for b in blockers]
    
    @staticmethod
    def search_decisions(query: str) -> List[Dict]:
        """Search decisions"""
        project_id = DatabaseHelper.get_project_id()
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """SELECT * FROM decisions
               WHERE project_id = %s
               AND (decision_text ILIKE %s OR reasoning ILIKE %s OR alternatives_considered ILIKE %s)
               ORDER BY timestamp DESC
               LIMIT 5""",
            (project_id, f'%{query}%', f'%{query}%', f'%{query}%')
        )
        decisions = cur.fetchall()
        
        cur.close()
        conn.close()
        return [dict(d) for d in decisions]
    
    @staticmethod
    def generate_standup_summary() -> str:
        """Generate daily standup summary"""
        project_id = DatabaseHelper.get_project_id()
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        summary_parts = []
        summary_parts.append("# 📊 Daily Standup Summary\n")
        summary_parts.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        
        # Recent activity (last 24 hours)
        cur.execute(
            """SELECT * FROM recent_activity
               WHERE timestamp >= NOW() - INTERVAL '24 hours'
               ORDER BY timestamp DESC"""
        )
        activities = cur.fetchall()
        
        if activities:
            summary_parts.append("\n## 📅 Last 24 Hours:")
            for activity in activities[:10]:  # Limit to 10 most recent
                ts = activity['timestamp'].strftime('%H:%M')
                summary_parts.append(f"- [{ts}] **{activity['source'].upper()}**: {activity['description']}")
        else:
            summary_parts.append("\n## 📅 Last 24 Hours:\n- No activity recorded")
        
        # Open blockers
        cur.execute(
            """SELECT * FROM blockers
               WHERE project_id = %s AND status = 'open'
               ORDER BY severity DESC""",
            (project_id,)
        )
        blockers = cur.fetchall()
        
        summary_parts.append("\n## 🚫 Open Blockers:")
        if blockers:
            for blocker in blockers:
                age_days = (datetime.now() - blocker['created_at'].replace(tzinfo=None)).days
                summary_parts.append(
                    f"- **[{blocker['severity'].upper()}]** {blocker['blocker_text']} (blocked for {age_days} days)"
                )
        else:
            summary_parts.append("- ✅ No open blockers!")
        
        # Recent decisions
        cur.execute(
            """SELECT * FROM decisions
               WHERE project_id = %s
               AND timestamp >= NOW() - INTERVAL '7 days'
               ORDER BY timestamp DESC""",
            (project_id,)
        )
        decisions = cur.fetchall()
        
        if decisions:
            summary_parts.append("\n## 🎯 Recent Decisions (Last 7 Days):")
            for decision in decisions[:5]:
                summary_parts.append(f"- **{decision['decision_text']}**")
                if decision['reasoning']:
                    summary_parts.append(f"  ➜ {decision['reasoning'][:200]}")
        
        cur.close()
        conn.close()
        
        return "\n".join(summary_parts)
    
    @staticmethod
    def log_discord_notification(event_id: Optional[int], event_source: str,
                                 channel_id: int, message_id: int, notification_type: str,
                                 message_content: str, status: str = 'sent'):
        """Log Discord notification"""
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """INSERT INTO discord_notifications
               (event_id, event_source, channel_id, message_id, notification_type, message_content, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (event_id, event_source, str(channel_id), str(message_id), notification_type, message_content, status)
        )
        conn.commit()
        cur.close()
        conn.close()


# Bot event handlers
@bot.event
async def on_ready():
    """Bot startup"""
    print(f'\n✅ Discord Bot logged in as {bot.user}')
    print(f'   Guild ID: {DISCORD_GUILD_ID}')
    print(f'   Connected to {len(bot.guilds)} server(s)')
    print(f'   Monitoring channels:')
    print(f'     - Updates: {DISCORD_CHANNEL_UPDATES}')
    print(f'     - Standups: {DISCORD_CHANNEL_STANDUPS}')
    print(f'     - Blockers: {DISCORD_CHANNEL_BLOCKERS}')
    print(f'     - Ask Bot: {DISCORD_CHANNEL_ASK_BOT}')
    print(f'\n🤖 Bot is ready!\n')
    
    # Start background tasks
    if not check_new_events.is_running():
        check_new_events.start()


@bot.event
async def on_message(message):
    """Handle incoming messages"""
    # Ignore own messages
    if message.author == bot.user:
        return
    
    # Process commands
    await bot.process_commands(message)
    
    # Handle @mentions in ask-bot channel
    if message.channel.id == DISCORD_CHANNEL_ASK_BOT and bot.user.mentioned_in(message):
        query = message.content.replace(f'<@{bot.user.id}>', '').strip()
        await handle_natural_language_query(message, query)


async def handle_natural_language_query(message, query: str):
    """Handle natural language queries"""
    query_lower = query.lower()
    
    # Status queries
    if any(word in query_lower for word in ['status', 'progress', 'update', 'how are we', 'what\'s happening']):
        await cmd_status(message)
    
    # Blocker queries
    elif any(word in query_lower for word in ['blocker', 'blocked', 'stuck', 'issue']):
        await cmd_blockers(message)
    
    # Decision queries
    elif any(word in query_lower for word in ['why', 'decision', 'decided', 'chose', 'choose']):
        # Extract search term
        search_term = query_lower.replace('why did we', '').replace('decide', '').replace('chose', '').replace('choose', '').strip()
        if search_term:
            await cmd_decisions(message, search_term)
        else:
            await message.channel.send("🤔 What decision are you looking for? Try: `@bot why did we choose PostgreSQL`")
    
    # Activity queries
    elif any(word in query_lower for word in ['activity', 'recent', 'latest', 'commits', 'what happened']):
        await cmd_activity(message)
    
    # Standup
    elif any(word in query_lower for word in ['standup', 'summary', 'report']):
        await cmd_standup(message)
    
    # Help
    else:
        await cmd_help(message)


# Bot commands
@bot.command(name='status')
async def cmd_status(ctx):
    """Get project status"""
    async with ctx.typing():
        status = DatabaseHelper.get_project_status()
        
        if 'error' in status:
            await ctx.send(f"❌ Error: {status['error']}")
            return
        
        project = status['project']
        
        embed = discord.Embed(
            title=f"📊 {project['name']}",
            description=project.get('description', 'No description'),
            color=discord.Color.blue(),
            timestamp=datetime.now()
        )
        
        # Project info
        embed.add_field(
            name="Status",
            value=f"🔵 {project['status'].upper()}",
            inline=True
        )
        embed.add_field(
            name="Phase",
            value=project.get('current_phase', 'N/A'),
            inline=True
        )
        
        # Recent commits
        recent_commits = status.get('recent_commits', [])
        if recent_commits:
            commits_text = "\n".join([
                f"• [{c['author_github_username']}] {c['title'][:50]}"
                for c in recent_commits[:5]
            ])
            embed.add_field(
                name="📝 Recent Commits",
                value=commits_text or "None",
                inline=False
            )
        
        # Open PRs
        open_prs = status.get('open_prs', [])
        if open_prs:
            prs_text = "\n".join([
                f"• PR #{pr['pr_number']}: {pr['title'][:50]}"
                for pr in open_prs[:3]
            ])
            embed.add_field(
                name="🔍 Open PRs",
                value=prs_text,
                inline=False
            )
        
        # Open blockers
        blockers = status.get('open_blockers', [])
        if blockers:
            blockers_text = "\n".join([
                f"• [{b['severity'].upper()}] {b['blocker_text'][:50]}"
                for b in blockers[:3]
            ])
            embed.add_field(
                name="🚫 Open Blockers",
                value=blockers_text,
                inline=False
            )
        else:
            embed.add_field(
                name="✅ Blockers",
                value="No open blockers!",
                inline=False
            )
        
        await ctx.send(embed=embed)


@bot.command(name='blockers')
async def cmd_blockers(ctx):
    """List all open blockers"""
    async with ctx.typing():
        blockers = DatabaseHelper.get_open_blockers()
        
        if not blockers:
            await ctx.send("✅ No open blockers! Everything is flowing smoothly.")
            return
        
        embed = discord.Embed(
            title="🚫 Open Blockers",
            color=discord.Color.red(),
            timestamp=datetime.now()
        )
        
        for blocker in blockers[:10]:  # Limit to 10
            age_days = (datetime.now() - blocker['created_at'].replace(tzinfo=None)).days
            severity_emoji = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🟢'
            }.get(blocker['severity'], '⚪')
            
            embed.add_field(
                name=f"{severity_emoji} [{blocker['severity'].upper()}] Blocker #{blocker['id']}",
                value=f"{blocker['blocker_text']}\n*Blocked for {age_days} days*",
                inline=False
            )
        
        await ctx.send(embed=embed)


@bot.command(name='decisions')
async def cmd_decisions(ctx, *, query: str):
    """Search decisions"""
    async with ctx.typing():
        decisions = DatabaseHelper.search_decisions(query)
        
        if not decisions:
            await ctx.send(f"🤔 No decisions found matching '{query}'")
            return
        
        embed = discord.Embed(
            title=f"🎯 Decisions matching '{query}'",
            color=discord.Color.green(),
            timestamp=datetime.now()
        )
        
        for decision in decisions[:5]:
            value_parts = []
            if decision['reasoning']:
                value_parts.append(f"**Why:** {decision['reasoning'][:200]}")
            if decision['alternatives_considered']:
                value_parts.append(f"**Alternatives:** {decision['alternatives_considered'][:200]}")
            
            embed.add_field(
                name=f"📌 {decision['decision_text']}",
                value="\n".join(value_parts) if value_parts else "No details provided",
                inline=False
            )
        
        await ctx.send(embed=embed)


@bot.command(name='activity')
async def cmd_activity(ctx, hours: int = 24):
    """Show recent activity"""
    async with ctx.typing():
        activities = DatabaseHelper.get_recent_activity(hours)
        
        if not activities:
            await ctx.send(f"📭 No activity in the last {hours} hours")
            return
        
        embed = discord.Embed(
            title=f"📅 Activity (Last {hours} hours)",
            color=discord.Color.purple(),
            timestamp=datetime.now()
        )
        
        for activity in activities[:15]:
            source_emoji = {
                'github': '💻',
                'event': '📝',
                'blocker': '🚫',
                'decision': '🎯'
            }.get(activity['source'], '📌')
            
            ts = activity['timestamp'].strftime('%m/%d %H:%M')
            embed.add_field(
                name=f"{source_emoji} [{ts}] {activity['source'].upper()}",
                value=activity['description'][:200],
                inline=False
            )
        
        await ctx.send(embed=embed)


@bot.command(name='standup')
async def cmd_standup(ctx):
    """Generate standup summary"""
    async with ctx.typing():
        summary = DatabaseHelper.generate_standup_summary()
        
        # Split into chunks if too long (Discord limit: 2000 chars)
        if len(summary) > 2000:
            chunks = [summary[i:i+1900] for i in range(0, len(summary), 1900)]
            for chunk in chunks:
                await ctx.send(chunk)
        else:
            await ctx.send(summary)


@bot.command(name='help')
async def cmd_help(ctx):
    """Show help message"""
    embed = discord.Embed(
        title="🤖 ProjectManagementBot Commands",
        description="I can help you track your project!",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="!status",
        value="Get current project status",
        inline=False
    )
    embed.add_field(
        name="!blockers",
        value="List all open blockers",
        inline=False
    )
    embed.add_field(
        name="!decisions <query>",
        value="Search for decisions (e.g., `!decisions PostgreSQL`)",
        inline=False
    )
    embed.add_field(
        name="!activity [hours]",
        value="Show recent activity (default: 24 hours)",
        inline=False
    )
    embed.add_field(
        name="!standup",
        value="Generate daily standup summary",
        inline=False
    )
    
    embed.add_field(
        name="Natural Language",
        value=f"You can also @mention me in <#{DISCORD_CHANNEL_ASK_BOT}>:\n"
              "• `@bot what's the status?`\n"
              "• `@bot what are we blocked on?`\n"
              "• `@bot why did we choose X?`",
        inline=False
    )
    
    await ctx.send(embed=embed)


# Background tasks
@tasks.loop(minutes=5)
async def check_new_events():
    """Check for new events and post notifications"""
    try:
        # Get events from last 5 minutes that haven't been notified
        conn = DatabaseHelper.get_db_connection()
        cur = conn.cursor()
        
        # Check for new GitHub events
        cur.execute(
            """SELECT ge.* FROM github_events ge
               WHERE ge.timestamp >= NOW() - INTERVAL '5 minutes'
               AND NOT EXISTS (
                   SELECT 1 FROM discord_notifications dn
                   WHERE dn.event_id = ge.id AND dn.event_source = 'github_events'
               )
               ORDER BY ge.timestamp DESC"""
        )
        new_events = cur.fetchall()
        
        # Post to updates channel
        if new_events and DISCORD_CHANNEL_UPDATES:
            channel = bot.get_channel(DISCORD_CHANNEL_UPDATES)
            if channel:
                for event in new_events[:5]:  # Limit to 5 per cycle
                    event_emoji = {
                        'push': '💻',
                        'pull_request': '🔍',
                        'issue': '📋',
                        'release': '🚀'
                    }.get(event['event_type'], '📌')
                    
                    message = f"{event_emoji} **{event['event_type'].replace('_', ' ').title()}**: {event['title']}"
                    if event['url']:
                        message += f"\n🔗 {event['url']}"
                    
                    sent_message = await channel.send(message)
                    
                    # Log notification
                    DatabaseHelper.log_discord_notification(
                        event['id'], 'github_events', channel.id, sent_message.id,
                        'project_update', message
                    )
        
        # Check for new critical blockers
        cur.execute(
            """SELECT b.* FROM blockers b
               WHERE b.severity IN ('critical', 'high')
               AND b.status = 'open'
               AND b.created_at >= NOW() - INTERVAL '5 minutes'
               AND NOT EXISTS (
                   SELECT 1 FROM discord_notifications dn
                   WHERE dn.event_id = b.id AND dn.event_source = 'blockers'
               )"""
        )
        new_blockers = cur.fetchall()
        
        # Post to blockers channel
        if new_blockers and DISCORD_CHANNEL_BLOCKERS:
            channel = bot.get_channel(DISCORD_CHANNEL_BLOCKERS)
            if channel:
                for blocker in new_blockers:
                    message = f"🚫 **NEW {blocker['severity'].upper()} BLOCKER**: {blocker['blocker_text']}\n@here"
                    sent_message = await channel.send(message)
                    
                    # Log notification
                    DatabaseHelper.log_discord_notification(
                        blocker['id'], 'blockers', channel.id, sent_message.id,
                        'blocker_alert', message
                    )
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error in check_new_events: {e}")


def main():
    """Main entry point"""
    print("\n🎯 Starting Discord Bot")
    print(f"   Project: {PROJECT_NAME}")
    print(f"   Guild ID: {DISCORD_GUILD_ID}\n")
    
    try:
        bot.run(DISCORD_BOT_TOKEN)
    except Exception as e:
        print(f"\n❌ Failed to start bot: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
