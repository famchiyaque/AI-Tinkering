# Implementation Plan: Full Event-Driven Project Management System
## Updated Architecture Vision

## What We're Actually Building

A **centralized project management hub** that:
1. **Monitors GitHub** for code events (commits, PRs, issues)
2. **Stores everything** in PostgreSQL database (Supabase)
3. **Syncs to Notion** Kanban boards automatically
4. **Multiple interfaces** for team interaction:
   - OpenClaw CLI (`openclaw tui`)
   - Discord bot (ask questions, get notifications)
   - Audio responses (ElevenLabs skill)

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     GitHub Repository                        │
│  • Commits, PRs, Issues, Comments                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼ (OpenClaw GitHub Skill monitors)
┌─────────────────────────────────────────────────────────────┐
│               PostgreSQL Database (Supabase)                 │
│  • projects, events, blockers, decisions                    │
│  • github_events (new table)                                │
│  • notion_sync_log (new table)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼ (OpenClaw Notion Skill syncs)
┌─────────────────────────────────────────────────────────────┐
│                  Notion Kanban Boards                        │
│  • Automatically updated from DB                            │
│  • Team members view/edit here                              │
└─────────────────────────────────────────────────────────────┘

INTERACTION INTERFACES:
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ OpenClaw CLI │  │ Discord Bot  │  │ Audio (Labs) │
│ (openclaw    │  │ (ask         │  │ (voice msgs) │
│  tui)        │  │  questions)  │  │              │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       └─────────────────┴─────────────────┘
                         │
                         ▼
              Queries/Updates Database
```

## Data Flow Examples

### Example 1: Code Commit Flow
```
Developer pushes commit to GitHub
         ↓
GitHub Skill detects new commit
         ↓
Logs event to PostgreSQL:
  - event_type: 'github_commit'
  - description: "feat: add login page"
  - metadata: {commit_hash, author, files_changed}
         ↓
Notion Skill syncs to Kanban:
  - Creates/updates card in "In Progress" column
  - Links commit to card
         ↓
Discord Bot posts notification:
  - "#engineering: Sarah pushed commit abc1234 - feat: add login page"
         ↓
(Optional) ElevenLabs reads it aloud in voice channel
```

### Example 2: Question via Discord
```
User in Discord: "@ProjectBot what's the project status?"
         ↓
Discord Bot receives message
         ↓
OpenClaw queries PostgreSQL
         ↓
Generates summary:
  - Recent commits (from github_events)
  - Open blockers (from blockers table)
  - Recent decisions (from decisions table)
  - Notion board status
         ↓
Discord Bot replies with formatted message
         ↓
(Optional) If user reacts with 🔊, ElevenLabs generates audio
```

### Example 3: PR Created Flow
```
Developer opens PR on GitHub
         ↓
GitHub Skill detects new PR
         ↓
Logs to database:
  - event_type: 'github_pr_opened'
  - description: "PR #47: Add user authentication"
  - metadata: {pr_number, author, reviewers, status}
         ↓
Notion Skill creates card in "In Review" column
         ↓
Discord Bot posts:
  - "@reviewers: New PR #47 needs review - Add user authentication"
         ↓
When PR merged → updates Notion card → Discord notification
```

## Prerequisites & Setup Checklist

### Phase 1: Infrastructure Setup (30 minutes)

#### A. Supabase Database
- [ ] Create Supabase account: https://supabase.com/
- [ ] Create new project (name: `project-management-hub`)
- [ ] Save database password securely
- [ ] Get connection string (Settings → Database → URI)
- [ ] Open SQL Editor
- [ ] Run updated schema (see `project-state-schema-v2.sql` below)
- [ ] Verify tables created

#### B. GitHub Configuration
- [ ] Ensure repo exists with all team members as collaborators
- [ ] Create GitHub Personal Access Token:
  - Go to: https://github.com/settings/tokens
  - Click "Generate new token (classic)"
  - Select scopes: `repo`, `read:org`, `notifications`
  - Save token securely
- [ ] Note: GitHub Skill will use this to monitor events

#### C. Notion Setup
- [ ] Create Notion workspace (if don't have one)
- [ ] Create project page with Kanban database
- [ ] Columns: `Backlog`, `To Do`, `In Progress`, `In Review`, `Done`, `Blocked`
- [ ] Add properties to database:
  - Status (select)
  - Priority (select)
  - Assigned (person)
  - GitHub Link (URL)
  - Created Date (date)
- [ ] Get Notion Integration Token:
  - Go to: https://www.notion.so/my-integrations
  - Click "New integration"
  - Name: `ProjectManagementBot`
  - Select workspace
  - Copy "Internal Integration Token"
- [ ] Share your Kanban database with the integration:
  - Open Kanban page → Click "..." → Add connections → Select your integration
- [ ] Get Database ID:
  - Open Kanban page
  - URL looks like: `notion.so/workspace/DATABASE_ID?v=...`
  - Copy the `DATABASE_ID` part (32 character hex string)

#### D. Discord Setup
- [ ] Create Discord server (if don't have one)
- [ ] Create channels:
  - `#project-updates` (bot notifications)
  - `#engineering` (team chat)
  - `#standups` (daily summaries)
  - `#ask-bot` (query the database)
- [ ] Create Discord Bot:
  - Go to: https://discord.com/developers/applications
  - Click "New Application"
  - Name: `ProjectManagementBot`
  - Go to "Bot" tab → "Add Bot"
  - Copy bot token
  - Enable these intents:
    - ✅ Presence Intent
    - ✅ Server Members Intent
    - ✅ Message Content Intent
- [ ] Invite bot to server:
  - Go to "OAuth2" → "URL Generator"
  - Scopes: `bot`
  - Permissions: `Send Messages`, `Read Message History`, `Embed Links`, `Add Reactions`, `Use Slash Commands`
  - Copy generated URL → Open in browser → Select server → Authorize

#### E. OpenRouter API Key
- [ ] Sign up: https://openrouter.ai/
- [ ] Create API key (Settings → Keys)
- [ ] Note: Each team member needs their own

#### F. ElevenLabs API Key (Optional - for audio)
- [ ] Sign up: https://elevenlabs.io/
- [ ] Get API key from dashboard
- [ ] Note: Free tier has limited characters/month

### Phase 2: OpenClaw Installation & Configuration (45 minutes per person)

#### A. Install OpenClaw (if not already)
```powershell
npm install -g openclaw@latest
openclaw --version  # verify
```

#### B. Run Onboarding
```powershell
openclaw onboard --install-daemon
# Select: QuickStart
# Provider: OpenRouter
# Paste your OpenRouter API key
# Model: anthropic/claude-3.5-sonnet (recommended)
```

#### C. Configure Database Connection
```powershell
cd ~/.openclaw
notepad .env
```

Add to `.env`:
```bash
# Database
DATABASE_URL=postgresql://postgres.xxxxx:password@aws-0-us-east-1.pooler.supabase.com:6543/postgres

# GitHub
GITHUB_TOKEN=ghp_yourPersonalAccessToken
GITHUB_REPO=yourorg/yourrepo

# Notion
NOTION_TOKEN=secret_yourNotionIntegrationToken
NOTION_DATABASE_ID=your32characterDatabaseId

# Discord
DISCORD_BOT_TOKEN=your.discord.bot.token
DISCORD_GUILD_ID=your_server_id
DISCORD_UPDATES_CHANNEL_ID=channel_id_for_project_updates
DISCORD_STANDUP_CHANNEL_ID=channel_id_for_standups

# ElevenLabs (optional)
ELEVENLABS_API_KEY=your_elevenlabs_key
ELEVENLABS_VOICE_ID=your_preferred_voice_id
```

Save and close.

#### D. Install Required OpenClaw Skills

**Option 1: Via CLI (if available)**
```powershell
# GitHub monitoring skill
openclaw skills install github

# Notion integration skill
openclaw skills install notion

# Discord bot skill
openclaw skills install discord

# ElevenLabs audio skill (optional)
openclaw skills install elevenlabs
```

**Option 2: Manual Installation**
If skills aren't in the registry, you'll need to create custom skills (I'll help with this).

#### E. Start OpenClaw Gateway
```powershell
openclaw gateway start
```

Or run in foreground:
```powershell
openclaw gateway
```

### Phase 3: Testing & Verification (15 minutes)

#### Test Database Connection
```powershell
openclaw tui
```
In TUI:
```
Connect to database and show all projects
```
Expected: Should see "Software Class Project"

#### Test GitHub Monitoring
```
Check recent commits from GitHub repo
```
Expected: Should list recent commits

#### Test Notion Sync
```
Sync current project status to Notion kanban board
```
Expected: Should create/update cards in Notion

#### Test Discord Bot
In Discord `#ask-bot` channel:
```
@ProjectManagementBot what's the project status?
```
Expected: Bot replies with status summary

#### Test Audio (Optional)
In Discord:
```
@ProjectManagementBot explain project status with audio
```
Expected: Bot replies with text + audio message

## Updated Database Schema

We need to add tables for GitHub events and Notion sync tracking:

**New file: `project-state-schema-v2.sql`**
```sql
-- Existing tables from v1...
-- (projects, events, blockers, decisions, team_members)

-- NEW: GitHub events tracking
CREATE TABLE IF NOT EXISTS github_events (
  id SERIAL PRIMARY KEY,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  event_type TEXT NOT NULL, -- 'commit', 'pr_opened', 'pr_merged', 'issue_created', etc.
  github_id TEXT, -- GitHub's ID for the event
  author TEXT,
  title TEXT,
  description TEXT,
  url TEXT, -- Link to GitHub
  metadata JSONB, -- Full GitHub webhook payload
  timestamp TIMESTAMPTZ DEFAULT NOW(),
  synced_to_notion BOOLEAN DEFAULT FALSE,
  notion_page_id TEXT -- Notion page ID after sync
);

-- NEW: Notion sync log
CREATE TABLE IF NOT EXISTS notion_sync_log (
  id SERIAL PRIMARY KEY,
  event_id INTEGER, -- Can reference events or github_events
  event_source TEXT, -- 'events', 'github_events', 'blockers', 'decisions'
  notion_page_id TEXT,
  notion_database_id TEXT,
  sync_action TEXT, -- 'created', 'updated', 'deleted'
  sync_timestamp TIMESTAMPTZ DEFAULT NOW(),
  sync_status TEXT DEFAULT 'success', -- 'success', 'failed', 'pending'
  error_message TEXT
);

-- NEW: Discord notifications log (optional, for tracking)
CREATE TABLE IF NOT EXISTS discord_notifications (
  id SERIAL PRIMARY KEY,
  event_id INTEGER,
  event_source TEXT,
  channel_id TEXT,
  message_id TEXT,
  notification_type TEXT, -- 'status_update', 'blocker_alert', 'pr_review', etc.
  sent_at TIMESTAMPTZ DEFAULT NOW(),
  status TEXT DEFAULT 'sent' -- 'sent', 'failed'
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_github_events_project_id ON github_events(project_id);
CREATE INDEX IF NOT EXISTS idx_github_events_timestamp ON github_events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_github_events_type ON github_events(event_type);
CREATE INDEX IF NOT EXISTS idx_notion_sync_event_id ON notion_sync_log(event_id);
CREATE INDEX IF NOT EXISTS idx_notion_sync_status ON notion_sync_log(sync_status);
```

## Implementation Workflow

### Automated Event Flow

**1. GitHub Monitoring (Continuous)**
OpenClaw GitHub Skill runs as background process:
```python
# Pseudocode - the skill handles this
while True:
    new_events = github_api.get_events_since(last_check)
    for event in new_events:
        db.insert('github_events', event)
        notion.sync_to_board(event)
        discord.notify(event)
    sleep(60)  # Check every minute
```

**2. Notion Sync (Triggered by new events)**
When new event added to database:
```python
# Pseudocode
def on_new_event(event):
    if event.type == 'github_commit':
        notion_page = notion.create_or_update_card(
            database_id=NOTION_DATABASE_ID,
            title=event.title,
            status="In Progress",
            github_link=event.url,
            properties={...}
        )
        db.log_sync(event.id, notion_page.id)
```

**3. Discord Notifications (Triggered by new events)**
```python
# Pseudocode
def on_new_event(event):
    if event.type == 'blocker':
        discord.send_message(
            channel=DISCORD_UPDATES_CHANNEL_ID,
            message=f"🚫 New blocker: {event.description}",
            mention_roles=["@team"]
        )
    elif event.type == 'pr_opened':
        discord.send_message(
            channel=DISCORD_UPDATES_CHANNEL_ID,
            message=f"👀 New PR needs review: {event.title}",
            mention_users=event.reviewers
        )
```

**4. Discord Bot Commands**
Team members can query via Discord:
```
Commands:
  @ProjectBot status           → Current project status
  @ProjectBot blockers         → List all open blockers
  @ProjectBot commits today    → Today's commits
  @ProjectBot standup          → Generate standup summary
  @ProjectBot why [decision]   → Search decision history
  @ProjectBot sync notion      → Force sync to Notion
  @ProjectBot audio [message]  → Reply with voice message
```

## Daily Operations

### Morning Routine
1. OpenClaw gateway auto-starts (or manual: `openclaw gateway start`)
2. GitHub Skill automatically monitoring (background process)
3. Check Discord `#project-updates` for overnight activity

### During Development
- Developers work normally - commit, create PRs, etc.
- GitHub Skill automatically:
  - Logs commits to database
  - Updates Notion cards
  - Posts Discord notifications
- Team can query anytime:
  - Via CLI: `openclaw tui` → "What's the status?"
  - Via Discord: `@ProjectBot status`

### Before Standup
Ask in Discord:
```
@ProjectBot standup
```
Bot generates summary and posts to `#standups`

### Handling Blockers
When someone is blocked:
```
# Via CLI:
openclaw tui
"Blocked on API key from Sarah"

# Via Discord:
@ProjectBot blocker: Waiting for API key from Sarah
```
→ Logs to database
→ Creates blocker card in Notion
→ Posts alert to Discord with mentions

## Technical Details for Implementation

### Python Scripts Needed

**1. `github_monitor.py`** (new)
- Polls GitHub API for events
- Logs to `github_events` table
- Triggers Notion sync

**2. `notion_sync.py`** (new)
- Syncs database events to Notion
- Creates/updates Kanban cards
- Handles bidirectional sync (if Notion updated manually)

**3. `discord_bot.py`** (new)
- Discord bot logic
- Slash commands
- Natural language query parsing
- Notification sending

**4. `elevenlabs_audio.py`** (new, optional)
- Text-to-speech conversion
- Discord voice message posting

**5. `project_state_manager.py`** (existing, update)
- Add GitHub event logging functions
- Add Notion sync functions
- Add Discord notification functions

### OpenClaw Skills Configuration

Each skill needs configuration in OpenClaw. If skills don't exist, we can create custom skills or use OpenClaw's tool-calling to invoke Python scripts directly.

**Skill configuration location:**
```
~/.openclaw/skills/
  ├── github/
  │   ├── config.yaml
  │   └── monitor.py
  ├── notion/
  │   ├── config.yaml
  │   └── sync.py
  ├── discord/
  │   ├── config.yaml
  │   └── bot.py
  └── elevenlabs/
      ├── config.yaml
      └── audio.py
```

## What You Need to Do NOW

### Immediate Action Items

1. **Create Supabase database**
   - Sign up, create project, get DATABASE_URL
   - I can generate the updated schema file for you

2. **Set up Notion**
   - Create Kanban board
   - Get integration token
   - Get database ID

3. **Set up Discord**
   - Create server/channels
   - Create bot
   - Get bot token, server ID, channel IDs

4. **Gather API keys**
   - GitHub personal access token
   - OpenRouter API key (you probably have this)
   - ElevenLabs API key (if want audio)

5. **Tell me what skills exist**
   - Try: `openclaw skills list`
   - Or check: `~/.openclaw/skills/` directory
   - This determines if we use existing skills or create custom ones

## Next Steps After Setup

Once infrastructure is ready, I will:
1. Update `project_state_manager.py` with GitHub/Notion/Discord functions
2. Create/configure skills for GitHub monitoring, Notion sync, Discord bot
3. Create automation scripts for background processes
4. Write configuration files
5. Create testing checklist to verify everything works

## Questions for You

1. Do you already have OpenClaw installed and working?
2. Have you used OpenClaw skills before, or is this your first time?
3. Do you want me to start creating the updated Python scripts now, or wait until you have the API keys ready?
4. For the hackathon timeline, what's your priority order? (e.g., GitHub monitoring first, then Discord, then Notion, then audio?)

Let me know what you want me to tackle first!
