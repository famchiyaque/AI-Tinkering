# Pre-Implementation Setup Checklist
## Complete this BEFORE coding begins

This checklist covers all external services, API keys, and infrastructure needed for the project management system.

---

## ✅ PHASE 1: Infrastructure Setup

### 1. Supabase Database Setup
**Time:** 10 minutes | **Person:** One team member

- [ ] **Create Account**
  - Go to: https://supabase.com/
  - Sign up with GitHub (recommended)
  
- [ ] **Create Project**
  - Click "New Project"
  - Organization: Create or select
  - Name: `project-management-hub`
  - Database Password: Click "Generate a password"
  - **SAVE PASSWORD IMMEDIATELY** in password manager
  - Region: Choose closest (e.g., US East, US West, Europe)
  - Click "Create new project" → Wait 2-3 minutes
  
- [ ] **Get Connection String**
  - Settings (gear icon) → Database
  - Scroll to "Connection string" section
  - Select **"URI"** tab
  - Copy the string (looks like: `postgresql://postgres.xxxxx:...`)
  - Replace `[YOUR-PASSWORD]` with your actual password
  - **SAVE THIS** - format: `postgresql://postgres.xxxxx:YourPassword123@aws-0-region.pooler.supabase.com:6543/postgres`
  
- [ ] **Run Database Schema**
  - In Supabase dashboard: Click "SQL Editor" (left sidebar)
  - Click "New query"
  - Open `project-state-schema-v2.sql` from this repo
  - Copy entire contents (Ctrl+A, Ctrl+C)
  - Paste in Supabase SQL editor (Ctrl+V)
  - Click "Run" (or Ctrl+Enter)
  - Verify success: Should see "✅ Database schema v2 created successfully!"
  - Click "Table Editor" → Should see 10+ tables listed
  
- [ ] **Share Connection String**
  - Use Signal/WhatsApp (encrypted) OR password manager
  - **DO NOT share via Discord, Slack, email**

**Result:** `DATABASE_URL` ready to use ✅

---

### 2. GitHub Configuration
**Time:** 5 minutes | **Person:** Each team member

- [ ] **Verify Repo Access**
  - Confirm you have access to: `yourorg/yourrepo`
  - If not, ask team lead to add you as collaborator
  
- [ ] **Create Personal Access Token**
  - Go to: https://github.com/settings/tokens
  - Click "Generate new token" → "Generate new token (classic)"
  - Note: `OpenClaw Project Management`
  - Expiration: 90 days (or "No expiration" for hackathon)
  - Select scopes:
    - ✅ `repo` (all sub-options)
    - ✅ `read:org`
    - ✅ `notifications`
    - ✅ `read:user`
  - Click "Generate token"
  - **COPY IMMEDIATELY** (starts with `ghp_`)
  - **SAVE IN PASSWORD MANAGER** (can't view again)
  
**Result:** `GITHUB_TOKEN=ghp_yourtoken` ✅

---

### 3. Notion Setup
**Time:** 15 minutes | **Person:** One team member, then share

#### A. Create Kanban Board

- [ ] **Create/Open Notion Workspace**
  - If don't have workspace: https://www.notion.so/ → Sign up
  
- [ ] **Create Project Page**
  - Click "New page" in sidebar
  - Title: `📋 Project Management Board`
  - Select template: "Board" or "Kanban"
  
- [ ] **Set Up Columns**
  - Rename/create columns: `Backlog`, `To Do`, `In Progress`, `In Review`, `Done`, `Blocked`
  - To add column: Click "+ New" next to existing columns
  
- [ ] **Add Database Properties**
  - Click "••• " (three dots) next to "New" button → "Properties"
  - Add these properties:
    - **Status** (Select): Default property, matches column names
    - **Priority** (Select): Options: `Low`, `Medium`, `High`, `Critical`
    - **Assigned** (Person): For assignment
    - **GitHub Link** (URL): For linking commits/PRs
    - **Event Type** (Select): Options: `Commit`, `PR`, `Issue`, `Blocker`, `Decision`
    - **Created** (Created time): Auto-populated
    - **Last Updated** (Last edited time): Auto-populated
  
#### B. Create Notion Integration

- [ ] **Create Integration**
  - Go to: https://www.notion.so/my-integrations
  - Click "New integration"
  - Name: `ProjectManagementBot`
  - Associated workspace: Select your workspace
  - Capabilities: Leave defaults (Read/Update/Insert content)
  - Click "Submit"
  - **COPY "Internal Integration Token"** (starts with `secret_`)
  - **SAVE THIS TOKEN**
  
- [ ] **Share Database with Integration**
  - Open your Kanban board page
  - Click "Share" button (top right)
  - Click "Invite"
  - Search for your integration name: `ProjectManagementBot`
  - Click "Invite"
  - Confirm it shows in "Shared with" section
  
#### C. Get Database ID

- [ ] **Find Database ID**
  - Open your Kanban board in browser
  - Look at URL: `https://www.notion.so/workspace/[DATABASE_ID]?v=...`
  - The `DATABASE_ID` is a 32-character hex string (no dashes)
  - Example: `a1b2c3d4e5f6789012345678901234ab`
  - **COPY and SAVE this ID**
  
**Result:** `NOTION_TOKEN=secret_...` and `NOTION_DATABASE_ID=a1b2c3d4...` ✅

---

### 4. Discord Setup
**Time:** 15 minutes | **Person:** One team member

#### A. Create/Configure Server

- [ ] **Create Discord Server** (if needed)
  - Open Discord
  - Click "+" button (left sidebar)
  - "Create My Own" → "For a club or community"
  - Name: `[Your Team Name] Hackathon`
  - Upload icon (optional)
  
- [ ] **Create Channels**
  - Right-click server name → "Create Channel"
  - Create text channels:
    - `#project-updates` (bot posts here)
    - `#engineering` (team chat)
    - `#standups` (daily summaries)
    - `#ask-bot` (query the database)
    - `#blockers` (blocker alerts)
  
- [ ] **Get Server ID**
  - Enable Developer Mode: Settings → Advanced → Developer Mode (toggle ON)
  - Right-click server name → "Copy Server ID"
  - **SAVE THIS** (numeric ID)
  
- [ ] **Get Channel IDs**
  - Right-click each channel → "Copy Channel ID"
  - Save these:
    - `project-updates` channel ID: _____________
    - `standups` channel ID: _____________
    - `ask-bot` channel ID: _____________
    - `blockers` channel ID: _____________

#### B. Create Discord Bot

- [ ] **Create Application**
  - Go to: https://discord.com/developers/applications
  - Click "New Application"
  - Name: `ProjectManagementBot`
  - Click "Create"
  
- [ ] **Create Bot**
  - In left sidebar: Click "Bot"
  - Click "Add Bot" → "Yes, do it!"
  - **Bot Token:**
    - Under "TOKEN" section
    - Click "Reset Token" → "Yes, do it!"
    - Click "Copy"
    - **SAVE THIS TOKEN IMMEDIATELY** (can't view again)
    - Format: `MTExNjM4NDc.GxYz9k.Abc123...`
  
- [ ] **Configure Bot Permissions**
  - Scroll to "Privileged Gateway Intents"
  - Enable these:
    - ✅ **Presence Intent**
    - ✅ **Server Members Intent**
    - ✅ **Message Content Intent**
  - Click "Save Changes"
  
#### C. Invite Bot to Server

- [ ] **Generate Invite URL**
  - In left sidebar: Click "OAuth2" → "URL Generator"
  - In **SCOPES**, check:
    - ✅ `bot`
    - ✅ `applications.commands` (for slash commands)
  - In **BOT PERMISSIONS**, check:
    - ✅ Send Messages
    - ✅ Send Messages in Threads
    - ✅ Embed Links
    - ✅ Attach Files
    - ✅ Read Message History
    - ✅ Add Reactions
    - ✅ Use Slash Commands
    - ✅ Connect (if want voice for audio)
    - ✅ Speak (if want voice for audio)
  
- [ ] **Invite to Server**
  - Copy the "Generated URL" at bottom
  - Paste URL in browser
  - Select your server from dropdown
  - Click "Authorize"
  - Complete captcha
  - Bot should now appear in member list (offline until code runs)

**Result:** Bot token, server ID, channel IDs ✅

---

### 5. OpenRouter API Key
**Time:** 3 minutes | **Person:** Each team member

- [ ] **Create Account**
  - Go to: https://openrouter.ai/
  - Click "Sign In" → Sign up with GitHub or Google
  
- [ ] **Create API Key**
  - After login: Go to https://openrouter.ai/keys
  - Click "Create Key"
  - Name: `OpenClaw - [Your Name]`
  - Click "Create"
  - **COPY KEY IMMEDIATELY** (starts with `sk-or-v1-...`)
  - **SAVE IN PASSWORD MANAGER**
  
- [ ] **Add Credits** (if needed)
  - If hackathon provides credit code:
    - Settings → Billing → Enter promo code
  - Otherwise: Add $5-10 for testing (plenty for hackathon)

**Result:** `OPENROUTER_API_KEY=sk-or-v1-...` ✅

---

### 6. ElevenLabs API Key (Optional - for audio)
**Time:** 5 minutes | **Person:** Each team member (or one shared)

- [ ] **Create Account**
  - Go to: https://elevenlabs.io/
  - Sign up with email or Google
  
- [ ] **Get API Key**
  - After login: Click profile icon → "Profile"
  - Copy "API Key"
  - **SAVE THIS KEY**
  
- [ ] **Choose Voice**
  - Go to: Voice Library
  - Browse voices, click to preview
  - When you find one you like, click "Add to My Voices"
  - Hover over voice → Click "ID" icon → Copy voice ID
  - **SAVE VOICE ID**
  
- [ ] **Check Quota**
  - Free tier: 10,000 characters/month
  - Should be enough for hackathon testing

**Result:** `ELEVENLABS_API_KEY=...` and `ELEVENLABS_VOICE_ID=...` ✅

---

## ✅ PHASE 2: Local Environment Setup

### 7. Install OpenClaw (Each Team Member)
**Time:** 5 minutes

- [ ] **Install Node.js** (if not already)
  - Verify: `node --version` (should be 22+)
  - If not installed: https://nodejs.org/ → Download LTS
  
- [ ] **Install OpenClaw**
  ```powershell
  npm install -g openclaw@latest
  ```
  - Wait for installation (3-5 minutes)
  - Verify: `openclaw --version`
  
- [ ] **Run Onboarding**
  ```powershell
  openclaw onboard --install-daemon
  ```
  - Select: **QuickStart**
  - Gateway port: 18789 (default)
  - Provider: **OpenRouter**
  - Paste OpenRouter API key
  - Model: `anthropic/claude-3.5-sonnet` (recommended)
  - Channels: **Skip for now** (configure later)
  - Skills: **Skip for now**
  
**Result:** OpenClaw installed ✅

---

### 8. Configure Environment Variables
**Time:** 5 minutes | **Person:** Each team member

- [ ] **Create .env file**
  ```powershell
  cd ~/.openclaw
  notepad .env
  ```
  
- [ ] **Add all credentials**
  ```bash
  # Database
  DATABASE_URL=postgresql://postgres.xxxxx:password@aws-0-region.pooler.supabase.com:6543/postgres
  
  # GitHub
  GITHUB_TOKEN=ghp_yourPersonalAccessToken
  GITHUB_REPO=yourorg/yourrepo
  GITHUB_REPO_OWNER=yourorg
  GITHUB_REPO_NAME=yourrepo
  
  # Notion
  NOTION_TOKEN=secret_yourNotionIntegrationToken
  NOTION_DATABASE_ID=your32characterDatabaseId
  
  # Discord
  DISCORD_BOT_TOKEN=your.discord.bot.token
  DISCORD_GUILD_ID=your_server_id_here
  DISCORD_CHANNEL_UPDATES=channel_id_for_project_updates
  DISCORD_CHANNEL_STANDUPS=channel_id_for_standups
  DISCORD_CHANNEL_BLOCKERS=channel_id_for_blockers
  DISCORD_CHANNEL_ASK_BOT=channel_id_for_ask_bot
  
  # ElevenLabs (optional)
  ELEVENLABS_API_KEY=your_elevenlabs_key_here
  ELEVENLABS_VOICE_ID=your_preferred_voice_id
  ```
  
- [ ] **Save and close** (Ctrl+S, Alt+F4)

- [ ] **Verify file exists**
  ```powershell
  cat ~/.openclaw/.env
  ```
  Should show your credentials

**Result:** All credentials configured ✅

---

### 9. Install Python Dependencies
**Time:** 2 minutes | **Person:** Each team member

- [ ] **Verify Python**
  ```powershell
  python --version
  ```
  Should be 3.8+ (if not, install from python.org)
  
- [ ] **Install packages**
  ```powershell
  pip install psycopg2-binary requests python-dotenv PyGithub notion-client discord.py elevenlabs
  ```
  
- [ ] **Verify installation**
  ```powershell
  python -c "import psycopg2, requests, dotenv, github, notion_client, discord, elevenlabs; print('All packages installed!')"
  ```

**Result:** Python environment ready ✅

---

### 10. Clone Repository
**Time:** 2 minutes | **Person:** Each team member

- [ ] **Authenticate GitHub CLI**
  ```powershell
  gh auth login
  ```
  - Select: GitHub.com
  - Protocol: HTTPS
  - Authenticate: Login with browser
  - Follow browser prompts
  
- [ ] **Clone repo**
  ```powershell
  cd ~/Documents/projects  # or wherever you keep projects
  gh repo clone yourorg/yourrepo
  cd yourrepo
  ```
  
- [ ] **Verify files**
  ```powershell
  ls
  ```
  Should see: `project_state_manager.py`, schema files, etc.

**Result:** Repo cloned ✅

---

## ✅ PHASE 3: Verification

### 11. Test Database Connection
**Time:** 2 minutes

- [ ] **Test with psql** (if installed)
  ```powershell
  $env:DATABASE_URL = "your_connection_string_here"
  psql $env:DATABASE_URL -c "SELECT name FROM projects;"
  ```
  Should show: `Software Class Project`
  
- [ ] **Test with Python**
  ```powershell
  python
  ```
  ```python
  import os
  import psycopg2
  os.environ['DATABASE_URL'] = 'your_connection_string'
  conn = psycopg2.connect(os.environ['DATABASE_URL'])
  cur = conn.cursor()
  cur.execute("SELECT name FROM projects;")
  print(cur.fetchall())
  conn.close()
  # Should print: [('Software Class Project',)]
  ```

**Result:** Database connection works ✅

---

### 12. Test GitHub API
**Time:** 2 minutes

```powershell
python
```
```python
from github import Github
import os
os.environ['GITHUB_TOKEN'] = 'your_token_here'
g = Github(os.environ['GITHUB_TOKEN'])
repo = g.get_repo("yourorg/yourrepo")
print(f"Repo: {repo.name}")
print(f"Latest commit: {list(repo.get_commits())[0].commit.message}")
# Should print repo name and latest commit
```

**Result:** GitHub API works ✅

---

### 13. Test Notion API
**Time:** 2 minutes

```powershell
python
```
```python
from notion_client import Client
import os
os.environ['NOTION_TOKEN'] = 'secret_your_token'
os.environ['NOTION_DATABASE_ID'] = 'your_db_id'
notion = Client(auth=os.environ['NOTION_TOKEN'])
db = notion.databases.retrieve(database_id=os.environ['NOTION_DATABASE_ID'])
print(f"Database: {db['title'][0]['plain_text']}")
# Should print your database name
```

**Result:** Notion API works ✅

---

### 14. Test Discord Bot
**Time:** 2 minutes

```powershell
python
```
```python
import discord
import os
os.environ['DISCORD_BOT_TOKEN'] = 'your_bot_token'
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Bot logged in as {client.user}')
    await client.close()

client.run(os.environ['DISCORD_BOT_TOKEN'])
# Should print: "Bot logged in as ProjectManagementBot#1234"
```

**Result:** Discord bot connects ✅

---

## 📋 SUMMARY CHECKLIST

Before proceeding to implementation, verify you have:

- [ ] **Supabase DATABASE_URL** (connection string)
- [ ] **GitHub token** (ghp_...)
- [ ] **GitHub repo** (owner and name)
- [ ] **Notion token** (secret_...)
- [ ] **Notion database ID** (32 char hex)
- [ ] **Discord bot token** (long token)
- [ ] **Discord server ID** (numeric)
- [ ] **Discord channel IDs** (4+ channels)
- [ ] **OpenRouter API key** (sk-or-v1-...)
- [ ] **ElevenLabs key & voice ID** (optional)
- [ ] **OpenClaw installed** and configured
- [ ] **Python packages installed**
- [ ] **All API connections tested successfully**

---

## 🎯 READY FOR IMPLEMENTATION!

Once all items above are checked off, you're ready for me to:
1. Create the GitHub monitoring script
2. Create the Notion sync script
3. Create the Discord bot
4. Create the audio integration (optional)
5. Set up automation/scheduling
6. Test end-to-end flow

**Next step:** Tell me you've completed this checklist and which priority order you want for implementation:
- Option A: GitHub → Discord → Notion → Audio
- Option B: Discord → GitHub → Notion → Audio
- Option C: Your custom order
