# Event-Driven Project Management Hub with OpenClaw

## 🎯 What This Is

An **automated project management system** that monitors your GitHub repo, syncs to Notion boards, and lets your team interact via Discord, CLI, or voice. No more manual Kanban updates!

## 🏗️ System Architecture

```
GitHub (commits/PRs/issues)
         ↓ (monitored)
PostgreSQL Database (Supabase) - Single source of truth
         ↓ (syncs)
Notion Kanban Boards (auto-updated)

Interact via:
├─ Discord bot (@ProjectBot status)
├─ OpenClaw CLI (openclaw tui)
└─ Audio responses (ElevenLabs voice)
```

## 📦 What's Included

### Core Files
1. **ACTION_ITEMS.md** - ⭐ START HERE! Quick list of what to set up NOW
2. **SETUP_CHECKLIST.md** - Detailed step-by-step setup guide
3. **IMPLEMENTATION_PLAN.md** - Full architecture and technical details
4. **project-state-schema-v2.sql** - Database schema (run in Supabase)
5. **project_state_manager.py** - Python helper script (existing)

### Documentation (Reference)
6. **TEAM_OPENCLAW_SETUP.md** - Original setup guide (basic version)
7. **COMMAND_EXAMPLES.md** - Example queries for daily use
8. **ARCHITECTURE.md** - Original architecture doc
9. **openclaw-system-prompt.md** - AI assistant customization

### Scripts (To Be Created)
10. `github_monitor.py` - Monitors GitHub for events
11. `notion_sync.py` - Syncs database to Notion
12. `discord_bot.py` - Discord bot for team interaction
13. `elevenlabs_audio.py` - Audio message generation

## 🎯 What Problem Does This Solve?

**The Problem:** Manual project tracking is tedious and gets out of sync
- Kanban boards need constant manual updates
- Team doesn't know what others are working on
- Decisions get lost in chat history
- Blockers aren't visible until standup
- No link between code and project status

**The Solution:** Automated event-driven project management
- **GitHub → Database:** Commits/PRs automatically logged
- **Database → Notion:** Kanban boards auto-update
- **Discord/CLI:** Ask "what's the status?" anytime
- **Voice:** Get audio summaries via ElevenLabs
- **History:** Full context preserved forever

## 🚀 What It Does

### Automatic GitHub Monitoring
Every commit, PR, issue → automatically logged to database → synced to Notion → posted to Discord

### Multiple Interfaces
- **Discord:** `@ProjectBot what's our status?`
- **CLI:** `openclaw tui` → Ask questions naturally
- **Notion:** View/edit Kanban boards (auto-synced)
- **Voice:** Audio responses for standups

### Smart Features
- Blocker tracking with severity levels
- Decision logging with full reasoning
- Automatic standup summaries
- Git commit ↔ project event linking
- Natural language queries

## 🚀 Quick Start

### Step 1: Read ACTION_ITEMS.md
**⭐ START HERE!** This file tells you exactly what to set up:
- Supabase database
- Notion board & integration
- Discord bot
- API keys (GitHub, OpenRouter, ElevenLabs)

### Step 2: Follow SETUP_CHECKLIST.md
Detailed step-by-step instructions for each service with screenshots and verification steps.

### Step 3: Let Me Code
Once you've completed the setup checklist, tell me and I'll create:
- GitHub monitoring script
- Notion sync script  
- Discord bot
- Audio integration
- Automation workflows

### Step 4: Run & Test
Start the system and watch it work:
```bash
# Start monitoring
python github_monitor.py &

# Start Discord bot
python discord_bot.py &

# Test via CLI
openclaw tui
> "What's the project status?"

# Test via Discord
@ProjectBot status
```

## 📚 Documentation Structure

### For Setup Team / Coordinators
Read in this order:
1. **ACTION_ITEMS.md** ⭐ - What to do RIGHT NOW
2. **SETUP_CHECKLIST.md** - Detailed setup steps
3. **IMPLEMENTATION_PLAN.md** - Full technical architecture

### For Team Members
Read in this order:
1. **ACTION_ITEMS.md** - Your personal setup tasks
2. **COMMAND_EXAMPLES.md** - How to use the system daily
3. **SETUP_CHECKLIST.md** - Reference for troubleshooting

### For Developers
Read in this order:
1. **IMPLEMENTATION_PLAN.md** - System architecture
2. **project-state-schema-v2.sql** - Database structure
3. **project_state_manager.py** - Python API reference

## 💡 Example Workflows

### Workflow 1: Developer Pushes Code
```
Developer: git push origin main
         ↓
GitHub: New commit detected
         ↓
github_monitor.py: Logs to database
         ↓
notion_sync.py: Updates Kanban card
         ↓
discord_bot.py: Posts to #project-updates
         ↓
Team sees: "Sarah pushed commit abc1234 - feat: add login page"
```

### Workflow 2: Team Member Asks Question
```
Team member in Discord: @ProjectBot what's the status?
         ↓
Discord bot queries database
         ↓
Generates summary:
  - Recent commits
  - Open blockers
  - Recent decisions
         ↓
Posts formatted response
         ↓
(Optional) React with 🔊 → Audio response via ElevenLabs
```

### Workflow 3: Blocker Alert
```
Developer: openclaw tui → "Blocked on API key"
         ↓
Logs to database as high-severity blocker
         ↓
Creates Notion card in "Blocked" column
         ↓
Discord bot posts to #blockers: "@team New blocker: Waiting for API key"
         ↓
Team lead sees notification → Helps unblock
```

### Workflow 4: Daily Standup
```
Morning: Automated cron job runs
         ↓
Queries database for last 24 hours activity
         ↓
Generates standup summary:
  - What each person completed
  - Open blockers
  - Decisions made
         ↓
Posts to Discord #standups channel
         ↓
(Optional) ElevenLabs reads summary in voice channel
```

## 🔧 Technical Requirements

### Services (Free Tiers Available)
- **Supabase** - PostgreSQL database hosting
- **Notion** - Kanban board visualization
- **Discord** - Team communication & bot interface
- **GitHub** - Code repository (you already have this)
- **OpenRouter** - AI model access
- **ElevenLabs** - Text-to-speech (optional)

### Software (Per Team Member)
- **Node.js 22+** - For OpenClaw
- **Python 3.8+** - For integration scripts
- **PostgreSQL client** - For testing (optional)
- **GitHub CLI** - For authentication
- **OpenClaw** - Via npm

### Python Packages
```bash
pip install psycopg2-binary requests python-dotenv PyGithub notion-client discord.py elevenlabs
```

### API Keys Needed
1. Supabase connection string (DATABASE_URL)
2. GitHub personal access token
3. Notion integration token + database ID
4. Discord bot token + server/channel IDs
5. OpenRouter API key
6. ElevenLabs API key + voice ID (optional)

**See ACTION_ITEMS.md for how to get each of these!**

## 💡 Key Concepts

### 1. Individual Gateways + Shared Database
Each person runs their own OpenClaw instance (private conversations), but all connect to the same PostgreSQL database (shared project state).

### 2. Event-Driven State Management
Instead of manually updating Kanban boards, you just talk naturally:
- "Finished X" → logs progress event
- "Blocked on Y" → logs blocker
- "Decided Z because..." → logs decision with reasoning

### 3. Natural Language Interface
No special syntax needed. Just talk:
- ✅ "Finished the login page"
- ✅ "What's our project status?"
- ✅ "Why did we choose PostgreSQL?"

### 4. Automatic History
Every event is timestamped and stored with full context. Six months later you can still ask "Why did we make that decision?" and get the answer.

## 🎯 Use Cases for Your Class Project

### Daily Development
```
You: Just finished implementing user registration
OpenClaw: ✅ Logged progress event. Moving to user profiles next?
You: Yes, also check recent commits
OpenClaw: Linked 3 commits to this progress event
```

### Decision Documentation
```
You: We decided to use Vercel instead of Netlify because Vercel has better Next.js integration and the team is already familiar with it. We considered Netlify and AWS Amplify but they require more configuration.
OpenClaw: ✅ Decision logged with full reasoning. I'll remember this.
```

### Blocker Management
```
You: Blocked on getting database credentials from professor
OpenClaw: ✅ Logged high-priority blocker. Would you like me to:
1. Email the professor?
2. Notify the team?
3. Suggest workarounds (local dev DB)?
```

### Sprint Planning
```
You: What did we accomplish this week?
OpenClaw: Last 7 days summary:
- Completed: Login, registration, password reset (Sarah & Mike)
- Decisions: Chose PostgreSQL, Tailwind CSS, Vercel deployment
- Blockers resolved: 2 (OAuth config, SSL certificate)
- Open blockers: 1 (waiting for code review)
Ready for sprint demo!
```

### Team Coordination
```
You: Are there any blockers that need my attention?
OpenClaw: Yes, 2 blockers you can help with:
1. Sarah needs code review on PR #47 (1 day old)
2. Mike is waiting for the Notion API key you have access to
```

## 🔐 Security Notes

- **Database credentials**: Share via password manager (1Password, Bitwarden)
- **Never commit** `.env` files to GitHub
- **API keys**: Store in `~/.openclaw/.env` (gitignored)
- **OpenClaw conversations**: Private to each developer
- **Project state**: Shared among team (that's the point!)

Add to your `.gitignore`:
```
.env
.openclaw/*.env
*.local.env
```

## 🚨 Troubleshooting

### "Can't connect to database"
1. Check DATABASE_URL is set: `echo $env:DATABASE_URL`
2. Test manually: `psql $env:DATABASE_URL -c "SELECT 1;"`
3. Verify Supabase firewall allows your IP

### "OpenClaw not responding"
1. Check logs: `openclaw logs --follow`
2. Verify OpenRouter API key is set
3. Check credits remaining on OpenRouter
4. Restart gateway: `openclaw gateway restart`

### "Python script fails"
1. Install dependencies: `pip install psycopg2-binary`
2. Check DATABASE_URL is set
3. Verify Python 3.8+: `python --version`

### "Commands are slow"
- OpenClaw is waiting for AI model response
- Check OpenRouter status page
- Try a faster model in config

## 📖 Learning Path

### Week 1: Basic Usage
- Set up OpenClaw individually
- Practice logging progress and blockers
- Query project status daily

### Week 2: Advanced Features
- Log decisions with full reasoning
- Set up git commit linking
- Configure daily standup automation

### Week 3: Team Optimization
- Add Discord/Slack integration
- Create custom cron jobs
- Develop team workflows

## 🎉 Success Criteria

You'll know it's working when:
- ✅ Everyone can query project status and see each other's updates
- ✅ Blockers are visible immediately (not just at standups)
- ✅ Decisions are documented with reasoning
- ✅ Standup summaries generate automatically
- ✅ Team spends less time on process, more time on building

## 🤝 Team Best Practices

1. **Update throughout the day**, not just at EOD
2. **Log blockers immediately** so others can help
3. **Document decisions when made**, not later
4. **Include "why" not just "what"** in all updates
5. **Query often** - don't guess about project state
6. **Link commits** to provide code traceability
7. **Use natural language** - no need for formal commands

## 📞 Support Resources

- **OpenClaw Docs**: https://docs.openclaw.ai/
- **Supabase Docs**: https://supabase.com/docs
- **Team Discord/Slack**: [your channel]
- **This package**: Re-read guides as needed

## 🎁 Bonus: What You Can Build Next

Once you have basic project state management working, extend it:

- **Analytics Dashboard**: Visualize events over time
- **Velocity Tracking**: Measure team productivity
- **Blocker Patterns**: Identify recurring issues
- **Decision Archive**: Searchable decision database
- **Sprint Reports**: Auto-generate sprint summaries
- **Notion Sync**: Extract decisions from meeting notes
- **PR Automation**: Auto-link PRs to project events

## 📋 File Checklist

Before sharing with your team, ensure you have:
- [ ] TEAM_OPENCLAW_SETUP.md
- [ ] QUICK_START_CHECKLIST.md
- [ ] ARCHITECTURE.md
- [ ] COMMAND_EXAMPLES.md
- [ ] project-state-schema.sql
- [ ] project_state_manager.py
- [ ] openclaw-system-prompt.md
- [ ] README.md (this file)

## 🚀 Getting Started NOW

**Next 5 minutes**:
1. Create Supabase account → get DATABASE_URL
2. Share this package with your team
3. Schedule 30-minute setup session

**Next 30 minutes (as a team)**:
1. One person runs database schema
2. Everyone installs OpenClaw
3. Test: Each person logs a test event

**Next day**:
Start using it for real! Just talk to OpenClaw naturally as you work.

---

**Questions?** Check the detailed guides or ask your team - collaborative troubleshooting is fastest!

**Good luck with your software class project! 🎓🚀**
