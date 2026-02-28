# Setup Flowchart - Visual Guide

## Team Setup Process (Do Once)

```
START
  │
  ▼
┌─────────────────────────────────────┐
│  ONE PERSON: Create Supabase Account│
│  → Sign up at supabase.com          │
│  → Create project                   │
│  → Set database password            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SAME PERSON: Get Connection String │
│  → Settings → Database → URI        │
│  → Copy connection string           │
│  → Replace [YOUR-PASSWORD]          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SAME PERSON: Run Database Schema   │
│  → SQL Editor in Supabase           │
│  → Paste project-state-schema.sql   │
│  → Click Run                        │
│  → Verify tables created            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SHARE: Database Connection String  │
│  ✅ Via Signal/WhatsApp (encrypted) │
│  ✅ Via password manager            │
│  ❌ NOT via Discord/email           │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  ONE PERSON: Create GitHub Repo     │
│  → github.com/new                   │
│  → Add name, make public/private    │
│  → Add .gitignore (Python)          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SAME PERSON: Add Team Collaborators│
│  → Settings → Collaborators         │
│  → Add each teammate's GitHub       │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  EVERYONE: Get OpenRouter API Key   │
│  → Sign up at openrouter.ai         │
│  → Settings → Keys → Create         │
│  → Copy key (sk-or-v1-...)          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  OPTIONAL: Setup Discord Bot        │
│  → Create Discord server            │
│  → discord.com/developers           │
│  → Create bot, get token            │
│  → Invite bot to server             │
└──────────────┬──────────────────────┘
               │
               ▼
      TEAM SETUP COMPLETE!
         Now each person does individual setup...
```

## Individual Setup Process (Everyone Does)

```
START
  │
  ▼
┌─────────────────────────────────────┐
│  Install Prerequisites              │
│  → Node.js 22+                      │
│  → Python 3.8+                      │
│  → PostgreSQL client                │
│  → Git + GitHub CLI                 │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Install OpenClaw                   │
│  → npm install -g openclaw@latest   │
│  → Wait 3-5 minutes                 │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Run OpenClaw Onboarding            │
│  → openclaw onboard --install-daemon│
│  → Select "QuickStart"              │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Configure OpenRouter               │
│  → Select "OpenRouter" provider     │
│  → Paste your API key               │
│  → Choose model (Claude recommended)│
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Skip Channels (For Now)            │
│  → Select "Skip for now"            │
│  → Can add Discord later            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Gateway Service Install            │
│  → If admin: Install as service     │
│  → If not admin: Skip (run manually)│
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Configure Database Connection      │
│  → Create ~\.openclaw\.env          │
│  → Add DATABASE_URL=<connection>    │
│  → Save file                        │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Start OpenClaw Gateway             │
│  → openclaw gateway start  (service)│
│  OR                                 │
│  → openclaw gateway  (foreground)   │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Authenticate with GitHub           │
│  → gh auth login                    │
│  → Follow browser prompts           │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Clone Team Repository              │
│  → cd ~/Documents/projects          │
│  → gh repo clone yourteam/class-proj│
│  → cd class-project                 │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Install Python Dependencies        │
│  → pip install psycopg2-binary      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  TEST: Open OpenClaw TUI            │
│  → openclaw tui                     │
│  → Type: "Show all projects"        │
│  → Should see: Software Class Project│
└──────────────┬──────────────────────┘
               │
               ▼
         ┌──────────┐
         │ SUCCESS! │
         └──────────┘
           │        │
    Worked? │        │ Failed?
            │        │
            ▼        ▼
         Start    Troubleshoot
         Using!   (See guide)
```

## Daily Workflow

```
MORNING
  │
  ▼
┌─────────────────────────────────────┐
│  Start Gateway (if not running)     │
│  → openclaw gateway start           │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Open TUI                           │
│  → openclaw tui                     │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Check Project Status               │
│  → "What's the project status?"     │
│  → See: team activity, blockers     │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│     START WORKING ON TASKS          │
└──────────────┬──────────────────────┘
               │
      ┌────────┴────────┐
      │                 │
      ▼                 ▼
   Progress         Blocked?
      │                 │
      ▼                 ▼
Tell OpenClaw:    Tell OpenClaw:
"Finished X"      "Blocked on Y"
      │                 │
      └────────┬────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Made a Decision?                   │
│  → Tell OpenClaw with reasoning     │
│  → "Decided X because Y. Considered │
│     alternatives: A, B"             │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  END OF DAY                         │
│  → All your updates are logged!     │
│  → Team can see your progress       │
└──────────────────────────────────────┘

BEFORE STANDUP
  │
  ▼
┌─────────────────────────────────────┐
│  Generate Standup Summary           │
│  → "Generate daily standup summary" │
│  → Copy/paste to team meeting       │
└─────────────────────────────────────┘
```

## Information Flow

```
┌─────────────────────────────────────┐
│  DEVELOPER                          │
│  Says: "Finished the login page"    │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  OPENCLAW (Local)                   │
│  Parses intent → Calls Python script│
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  PYTHON HELPER SCRIPT               │
│  project_state_manager.py           │
│  Connects to database               │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SUPABASE DATABASE                  │
│  INSERT INTO events (...)           │
│  UPDATE projects SET ...            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  CONFIRMATION                       │
│  OpenClaw: "✅ Logged progress"     │
└─────────────────────────────────────┘

MEANWHILE...

┌─────────────────────────────────────┐
│  ANOTHER TEAM MEMBER                │
│  Asks: "What's the project status?" │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  THEIR OPENCLAW                     │
│  Queries database                   │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  SUPABASE DATABASE                  │
│  SELECT * FROM events, blockers...  │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  RESPONSE                           │
│  Shows: ALL team activity including │
│  the login page completion!         │
└─────────────────────────────────────┘
```

## Decision Tree: What to Say to OpenClaw

```
WHAT DID YOU DO?
      │
      ├──> Finished something?
      │    Say: "Finished [task]"
      │    Example: "Finished user login page"
      │
      ├──> Hit a blocker?
      │    Say: "Blocked on [issue]"
      │    Example: "Blocked on API key from Sarah"
      │
      ├──> Made a decision?
      │    Say: "Decided [X] because [Y]. Considered [Z]"
      │    Example: "Decided to use PostgreSQL because 
      │             our data is relational. Considered 
      │             MongoDB but it's not a good fit."
      │
      ├──> Want to check status?
      │    Ask: "What's the project status?"
      │    Or: "Show recent activity"
      │
      ├──> Looking for a decision?
      │    Ask: "Why did we choose [X]?"
      │    Or: "Search decisions for [keyword]"
      │
      ├──> Need standup summary?
      │    Say: "Generate daily standup summary"
      │
      └──> Checking blockers?
           Ask: "What are we blocked on?"
           Or: "Show all open blockers"
```

## Troubleshooting Flowchart

```
PROBLEM: OpenClaw not responding
      │
      ▼
   Check logs
   → openclaw logs --follow
      │
      ├──> "Connection refused" or "ECONNREFUSED"?
      │    → Gateway not running
      │    → Fix: openclaw gateway start
      │
      ├──> "Unauthorized" or "Invalid API key"?
      │    → OpenRouter key wrong
      │    → Fix: openclaw configure --section models
      │
      ├──> "Database connection failed"?
      │    → DATABASE_URL wrong or not set
      │    → Fix: Check ~\.openclaw\.env
      │
      └──> Something else?
           → Restart gateway: openclaw gateway restart
           → Still broken? Check OpenRouter status

PROBLEM: Can't connect to database
      │
      ▼
   Test connection manually
   → psql "YOUR_CONNECTION_STRING" -c "SELECT 1;"
      │
      ├──> Works?
      │    → DATABASE_URL not set in OpenClaw
      │    → Fix: Create ~\.openclaw\.env
      │
      └──> Fails?
           ├──> "password authentication failed"
           │    → Wrong password in connection string
           │    → Fix: Get correct string from Supabase
           │
           ├──> "could not connect to server"
           │    → Network issue or Supabase down
           │    → Fix: Check internet, Supabase dashboard
           │
           └──> "database does not exist"
                → Schema not created
                → Fix: Run project-state-schema.sql
```

## Success Indicators

```
✅ YOU'RE READY WHEN:
   │
   ├──> openclaw gateway start → "Gateway running on port 18789"
   │
   ├──> openclaw tui → Opens without errors
   │
   ├──> "Show all projects" → Returns "Software Class Project"
   │
   ├──> "Finished test task" → "✅ Logged progress event"
   │
   └──> Another teammate can see your test event
        when they ask "What's the project status?"

🎉 ALL GREEN? YOU'RE READY TO START BUILDING! 🎉
```

---

## Time Estimates

```
Setup Phase Timeline:
├─ Team meeting (everyone on call): 30 min
│  ├─ One person creates Supabase: 10 min
│  ├─ One person creates GitHub repo: 5 min
│  └─ Everyone gets OpenRouter key: 5 min
│
├─ Individual setup (everyone parallel): 30-45 min
│  ├─ Install prerequisites: 10 min
│  ├─ Install OpenClaw: 5 min
│  ├─ Run onboarding: 10 min
│  ├─ Configure database: 5 min
│  └─ Test everything: 10 min
│
└─ Optional Discord setup: 15 min
   └─ Can do later!

Total: ~1 hour to get everyone working
```

---

## Visual Summary

```
BEFORE OpenClaw                    AFTER OpenClaw
──────────────────                 ──────────────────
Multiple tools:                    One interface:
- Notion (planning)                - OpenClaw TUI
- Jira (tasks)                       │
- Slack (updates)                    ├─> Queries project state
- Email (decisions)                  ├─> Logs progress
- Mental notes                       ├─> Documents decisions
                                     └─> Links git commits
Result: Confusion                  
"What's the status?"               Result: Clarity
"Why did we choose X?"             "What's the status?" → Instant answer
"What did Sarah work on?"          "Why did we choose X?" → Full history
                                   "What did Sarah work on?" → All events

Time spent: 2 hrs/week             Time spent: 15 min/week
Manual tracking                    Automatic tracking
```

---

**Follow `TEAM_OPENCLAW_SETUP.md` for detailed step-by-step instructions!**
