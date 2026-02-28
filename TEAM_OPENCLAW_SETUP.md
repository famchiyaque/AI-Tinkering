# Team OpenClaw Setup Guide
## Project State Management for Your Software Class

> **Setup Approach**: Each team member runs their own OpenClaw instance (private AI assistant), but you all connect to the **same Supabase database** (shared project state). This gives you collaborative project tracking while keeping conversations private.

---

## What You're Building

An AI-powered project tracker where you just talk naturally:
- "Finished the login page" → automatically logged
- "What's our project status?" → instant answer  
- "Why did we choose PostgreSQL?" → full decision history
- "Generate daily standup" → auto-summary of team progress

**No more manual Kanban updates!** ✨

---

## Architecture

```
Team Member 1 (OpenClaw) ──┐
Team Member 2 (OpenClaw) ──┼──> Shared Supabase Database
Team Member 3 (OpenClaw) ──┘    (Project State - Single Source of Truth)
         │
         └──> GitHub Repo (Code + Docs)
```

---

## What Needs Setup?

### Required (Team-wide)
1. ✅ **Supabase** - Shared database (one person creates, everyone connects)
2. ✅ **GitHub Repository** - Code and documentation  
3. ✅ **OpenRouter API Keys** - AI models (your hackathon provides credits!)

### Optional but Recommended
4. 🔔 **Discord Bot** - Team notifications and standup summaries
5. 🔐 **Password Manager** - Securely share credentials (1Password, Bitwarden)

---

## Prerequisites (Everyone Installs First)

### 1. Node.js 22+
**Windows**: https://nodejs.org/ → Download LTS → Install
```powershell
# Verify
node --version  # Should show v22.x.x or higher
```

### 2. Python 3.8+
**Windows**: https://www.python.org/downloads/ → Download → Install
```powershell
# Verify
python --version  # Should show Python 3.8+

# Install database library
pip install psycopg2-binary
```

### 3. PostgreSQL Client
**Windows**: https://www.postgresql.org/download/windows/ → Download installer
Or via Chocolatey:
```powershell
choco install postgresql
```

### 4. Git + GitHub CLI
- **Git**: https://git-scm.com/download/win
- **GitHub CLI**: https://cli.github.com/
```powershell
# Verify
git --version
gh --version
```

---

## PART 1: Team Setup (30 minutes, do together)

### Step 1: Create Supabase Database

**👤 ONE PERSON (team coordinator) does this:**

1. **Sign up for Supabase**
   - Go to https://supabase.com/
   - Click "Start your project"
   - Sign up with GitHub (easiest)

2. **Create new project**
   - Click "New Project"
   - Organization: Select or create one
   - Fill in:
     - **Name**: `class-project-state` (or your choice)
     - **Database Password**: Click "Generate a password" → **SAVE THIS PASSWORD!**
     - **Region**: Choose closest to your team (e.g., East US, West US, Europe)
   - Click "Create new project"
   - Wait 2-3 minutes while it provisions

3. **Get connection string**
   - Once project is ready, click "Settings" (gear icon in sidebar)
   - Click "Database"
   - Scroll to "Connection string" section
   - Select **"URI"** tab
   - You'll see something like:
   ```
   postgresql://postgres.xxxxx:[YOUR-PASSWORD]@aws-0-us-east-1.pooler.supabase.com:6543/postgres
   ```
   - Click "Copy"
   - Replace `[YOUR-PASSWORD]` with your actual password from step 2
   
4. **Final connection string should look like:**
   ```
   postgresql://postgres.abcdefgh:MyStr0ngP@ssw0rd@aws-0-us-east-1.pooler.supabase.com:6543/postgres
   ```

5. **Share this with your team securely:**
   - ✅ Signal/WhatsApp (encrypted messaging)
   - ✅ Password manager (1Password, Bitwarden)
   - ✅ In-person (write it down)
   - ❌ **NEVER** via email, Slack, Discord, or public chat

### Step 2: Initialize Database Schema

**👤 SAME PERSON continues:**

1. In Supabase dashboard, click **"SQL Editor"** (in left sidebar)
2. Click **"New query"**
3. Open the `project-state-schema.sql` file from this package
4. Copy the **entire contents** (Ctrl+A, Ctrl+C)
5. Paste into Supabase SQL editor (Ctrl+V)
6. Click **"Run"** button (or press Ctrl+Enter)
7. You should see: ✅ **"Success. No rows returned"**
8. In left sidebar, click **"Table Editor"** → you should now see tables:
   - `projects`
   - `events`
   - `blockers`
   - `decisions`
   - `team_members`

**Done!** Your database is ready.

### Step 3: Create GitHub Repository

**👤 ONE PERSON does this:**

**Option A: Via GitHub Website (Easier)**
1. Go to https://github.com/new
2. Repository name: `class-project` (or your choice)
3. Set to **Public** or **Private** (your choice)
4. ✅ Check "Add a README file"
5. Add .gitignore: Select **"Python"**
6. Click **"Create repository"**
7. Add collaborators:
   - Click "Settings" → "Collaborators"
   - Click "Add people"
   - Add each teammate's GitHub username

**Option B: Via GitHub CLI (Faster if you know CLI)**
```powershell
# Create repo
gh repo create class-project --public --clone
cd class-project

# Add collaborators
gh repo add-collaborator class-project teammate1-username
gh repo add-collaborator class-project teammate2-username
```

**Share the repo URL** with your team (e.g., `https://github.com/yourteam/class-project`)

### Step 4: Get OpenRouter API Keys

**👤 EVERYONE does this individually:**

1. Go to https://openrouter.ai/
2. Click "Sign In" → Sign up with GitHub or Google
3. Once logged in, go to https://openrouter.ai/keys
4. Click **"Create Key"**
5. Name it: `OpenClaw - [Your Name]`
6. Copy the API key (starts with `sk-or-v1-...`)
7. **Save this key somewhere safe** - you'll need it in the next section

**Hackathon credits**: Check with your organizers if they provided a credit code. You may need to apply it in your OpenRouter account settings.

### Step 5 (Optional): Setup Discord Bot

**👤 ONE PERSON does this if you want team notifications:**

**A. Create Discord Server (if you don't have one)**
1. Open Discord
2. Click "+" button → "Create My Own"
3. Select "For a club or community"
4. Name it: "Software Class Project"
5. Create channels:
   - `#general` (default)
   - `#project-updates` (for OpenClaw bot)
   - `#standups` (for daily summaries)
6. Invite all team members

**B. Create Discord Bot**
1. Go to https://discord.com/developers/applications
2. Click **"New Application"**
3. Name: `ProjectStateBot`
4. Click "Create"

5. Go to **"Bot"** tab (left sidebar)
6. Click **"Add Bot"** → "Yes, do it!"
7. Under "Token" section, click **"Copy"** 
   - **Save this token!** (looks like: `MTExNjM4NDc.GxYz9k.Abc123...`)
8. Scroll down to "Privileged Gateway Intents"
9. Enable these:
   - ✅ **Message Content Intent**
   - ✅ **Server Members Intent**

10. Go to **"OAuth2"** tab → **"URL Generator"**
11. In **Scopes**, check:
    - ✅ `bot`
12. In **Bot Permissions**, check:
    - ✅ Send Messages
    - ✅ Read Message History  
    - ✅ Embed Links
13. Copy the **Generated URL** at bottom
14. Paste URL in browser → Select your server → **Authorize**

**Your bot is now in your Discord server!** Save the bot token - you'll use it later.

---

## PART 2: Individual Setup (30-45 minutes per person)

### Step 1: Install OpenClaw

```powershell
npm install -g openclaw@latest
```

Wait for installation to complete (may take 3-5 minutes).

### Step 2: Run OpenClaw Onboarding

```powershell
openclaw onboard --install-daemon
```

Follow the interactive wizard:

1. **Security warning**: Read it, then select **"Yes"** to continue

2. **Onboarding mode**: Select **"QuickStart"**

3. **Gateway settings**: Accept defaults
   - Port: 18789
   - Bind: Loopback
   - Auth: Token

4. **Model/auth provider**: Select **"OpenRouter"**

5. **Enter OpenRouter API key**: Paste your key from Step 4 above
   - Should start with `sk-or-v1-...`

6. **Default model**: Choose one:
   - `anthropic/claude-3.5-sonnet` (recommended - best quality)
   - `openai/gpt-4-turbo` (fast, good quality)
   - `meta-llama/llama-3.1-70b-instruct` (cheapest)

7. **Channel status**: Select **"Skip for now"** (you can add Discord later)

8. **Configure skills**: Select **"Yes"**

9. **Install missing dependencies**: Select skills you want (recommend skipping most):
   - Just press Enter to skip bulk install
   - You can add skills later with `openclaw doctor`

10. **Gateway service install**: 
    - If prompted that it needs admin rights:
      - Option A: Open PowerShell as Administrator, rerun onboarding
      - Option B: Select "Skip" and run gateway manually (easier)

11. **Onboarding complete!** You should see a browser tab open with the dashboard.

### Step 3: Configure Database Connection

Now connect to your team's Supabase database:

```powershell
# Create .env file in OpenClaw directory
cd ~\.openclaw
notepad .env
```

In Notepad, paste this (replace with YOUR team's connection string):
```
DATABASE_URL=postgresql://postgres.xxxxx:password@aws-0-us-east-1.pooler.supabase.com:6543/postgres
```

Save and close Notepad (Ctrl+S, Alt+F4).

### Step 4: Start Gateway

```powershell
# If you installed as service (admin PowerShell):
openclaw gateway start

# If you skipped service install (run in foreground):
openclaw gateway
```

Keep this terminal open. The gateway will run in foreground.

### Step 5: Authenticate with GitHub

Open a **new** PowerShell window:

```powershell
gh auth login
```

Follow prompts:
- What account: **GitHub.com**
- Protocol: **HTTPS**
- Authenticate: **Login with a web browser**
- Copy one-time code → Press Enter → Browser opens → Paste code → Authorize

### Step 6: Clone Team Repository

```powershell
# Navigate to where you keep projects
cd ~\Documents
mkdir projects
cd projects

# Clone the repo (replace with your team's repo)
gh repo clone yourteam/class-project
cd class-project
```

### Step 7: Add Helper Scripts to Repo

Copy the `project_state_manager.py` script to your repo:

```powershell
# If you have the file from this package:
copy C:\Users\YOUR_USERNAME\Documents\tecbooks-complete\project_state_manager.py .

# Commit it so everyone has it
git add project_state_manager.py
git commit -m "Add project state manager helper script"
git push
```

### Step 8: Test Everything

Open OpenClaw TUI:

```powershell
openclaw tui
```

In the TUI, type:

```
Connect to the database and show me all projects
```

**Expected result**: You should see the "Software Class Project" from the database!

If it works → **✅ You're all set!**

If it fails → Check troubleshooting section below.

---

## PART 3: Optional - Discord Integration

**IF** you created a Discord bot in Part 1, configure it:

### Each Person Does:

1. Open your OpenClaw config:
```powershell
openclaw configure --section channels
```

2. Select **"Discord"**

3. When asked for Discord bot token, paste the token from Part 1, Step 5

4. Select which channels to monitor (or skip for now)

5. Test it:
```powershell
openclaw tui
```

In TUI, type:
```
Post a message to Discord #project-updates: "OpenClaw is now connected!"
```

Check your Discord - you should see the message!

---

## Daily Workflow

### Morning Routine

1. **Start gateway** (if not auto-started):
```powershell
openclaw gateway start
```

2. **Open TUI**:
```powershell
openclaw tui
```

3. **Check project status**:
```
What's our project status?
```

### During the Day

Just talk naturally to OpenClaw as you work:

```
Finished implementing user registration with email validation

Blocked on API documentation - need link from Sarah

Decided to use JWT tokens instead of session cookies because we're building an API-first architecture
```

### Before Standup

```
Generate daily standup summary for our team
```

Copy the summary to use in your standup meeting!

---

## Example Team Conversation

**Sarah (via OpenClaw TUI)**:
```
Finished the login page with OAuth integration. Moving to password reset next.
```

**Mike (via OpenClaw TUI)**:
```
What's the project status?
```

Mike sees:
```
Software Class Project - Status: Active

Recent Activity:
- Sarah completed login page with OAuth (2 minutes ago)
- Mike finished database migration (1 hour ago)
  
Current Phase: User Authentication

Open Blockers: None

Next Steps: Password reset feature (Sarah)
```

**Alex (via OpenClaw TUI)**:
```
Blocked on OAuth credentials - need Google client ID from team lead
```

**Mike (checking again)**:
```
Show all open blockers
```

Mike sees:
```
Current Blockers:
[MEDIUM] Alex: Waiting for Google OAuth credentials from team lead
```

Mike can now help Alex unblock!

---

## Troubleshooting

### "Can't connect to database"

**Check DATABASE_URL is set:**
```powershell
cd ~\.openclaw
type .env
```

Should show your connection string.

**Test connection manually:**
```powershell
psql "YOUR_CONNECTION_STRING" -c "SELECT 1;"
```

If this fails, check:
- Is the password correct in connection string?
- Is Supabase project running? (check dashboard)
- Are you connected to internet?

### "OpenClaw not responding in TUI"

**Check logs:**
```powershell
openclaw logs --follow
```

Look for errors. Common issues:
- OpenRouter API key invalid → Rerun `openclaw configure --section models`
- No credits on OpenRouter → Check your account
- Model not responding → Try a different model

**Restart gateway:**
```powershell
openclaw gateway restart
```

### "Commands hang or timeout"

The AI model might be slow. Try:
1. Use a faster model (gpt-4-turbo instead of claude)
2. Check OpenRouter status: https://status.openrouter.ai/
3. Simplify your query

### "Python script fails"

**Install dependencies:**
```powershell
pip install psycopg2-binary
```

**Check DATABASE_URL:**
```powershell
echo $env:DATABASE_URL
```

Should show your connection string. If empty:
```powershell
$env:DATABASE_URL = "YOUR_CONNECTION_STRING"
```

### "GitHub commands don't work"

**Re-authenticate:**
```powershell
gh auth login
```

**Test:**
```powershell
gh repo view
```

---

## Files You Need

Make sure everyone has these files from this package:

1. ✅ `project-state-schema.sql` - Database schema (one person runs in Supabase)
2. ✅ `project_state_manager.py` - Python helper (commit to repo)
3. ✅ `COMMAND_EXAMPLES.md` - What to say to OpenClaw
4. ✅ `.gitignore` - Protect secrets (commit to repo)

---

## Security Best Practices

### DO:
- ✅ Share DATABASE_URL via encrypted channels (Signal, password manager)
- ✅ Add `.env` to `.gitignore` (never commit it!)
- ✅ Use strong Supabase password
- ✅ Rotate API keys if someone leaves the team

### DON'T:
- ❌ Commit `.env` files to GitHub
- ❌ Share credentials in Discord/Slack
- ❌ Use the same API key for everyone
- ❌ Leave connection strings in code comments

---

## What's Next?

1. **Week 1**: Get comfortable with basic usage
   - Log progress daily
   - Query project status  
   - Document decisions as you make them

2. **Week 2**: Add automation
   - Set up Discord notifications
   - Configure daily standup cron job
   - Link git commits to events

3. **Week 3**: Optimize for your workflow
   - Create custom skills
   - Build analytics on project data
   - Generate sprint reports

---

## Team Best Practices

1. **Update throughout the day**, not just at EOD
2. **Log blockers immediately** so others can help
3. **Document decisions with "why"**, not just "what"
4. **Query before asking teammates** - the database might have the answer
5. **Link commits** when mentioning code work
6. **Be specific** in progress updates
7. **Mark blockers as resolved** when fixed

---

## Support Resources

- **OpenClaw Docs**: https://docs.openclaw.ai/
- **Supabase Docs**: https://supabase.com/docs
- **This Package**: Re-read `COMMAND_EXAMPLES.md` for usage ideas
- **Team Chat**: Ask your teammates - they might have solved it!

---

## Summary Checklist

**Team Setup (Once)**:
- [ ] One person creates Supabase database
- [ ] Run schema SQL in Supabase
- [ ] Create GitHub repository
- [ ] Add all collaborators
- [ ] Share DATABASE_URL securely
- [ ] (Optional) Create Discord bot

**Individual Setup (Everyone)**:
- [ ] Install Node.js, Python, PostgreSQL, Git, GitHub CLI
- [ ] Install OpenClaw
- [ ] Run onboarding with OpenRouter key
- [ ] Create `.env` with DATABASE_URL
- [ ] Start gateway
- [ ] Authenticate with GitHub
- [ ] Clone team repo
- [ ] Test: Query project status in TUI

**Daily Usage**:
- [ ] Start gateway
- [ ] Log progress naturally
- [ ] Report blockers immediately
- [ ] Document decisions
- [ ] Generate standup summary

---

**You're all set! Start building and let OpenClaw handle the project tracking.** 🚀
