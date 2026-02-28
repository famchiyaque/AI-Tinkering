# Quick Start Checklist for Team

## Before First Team Meeting

- [ ] One person creates Supabase account and database
- [ ] Database creator runs `project-state-schema.sql` in Supabase SQL editor
- [ ] One person creates GitHub repository
- [ ] Add all team members as collaborators
- [ ] Share DATABASE_URL securely with team (via password manager or Signal)

## Each Team Member Does

- [ ] Install Node.js 22+ 
- [ ] Install PostgreSQL client: `choco install postgresql`
- [ ] Install GitHub CLI: `choco install gh`
- [ ] Install OpenClaw: `npm install -g openclaw@latest`
- [ ] Run onboarding: `openclaw onboard --install-daemon`
- [ ] Configure OpenRouter API key during setup
- [ ] Create `.env` file: `C:\Users\YOUR_USERNAME\.openclaw\.env`
- [ ] Add to `.env`: `DATABASE_URL=postgresql://...` (from team shared credentials)
- [ ] Install Python dependencies: `pip install psycopg2-binary`
- [ ] Authenticate GitHub: `gh auth login`
- [ ] Clone team repo: `gh repo clone YOUR_ORG/class-project`
- [ ] Copy `project_state_manager.py` to repo
- [ ] Test OpenClaw: `openclaw tui` then type "Hello"
- [ ] Test database: `python project_state_manager.py status "Software Class Project"`

## Verify Team Setup Works

Have everyone do this in OpenClaw TUI at the same time:

1. Person 1: "Log progress: Set up OpenClaw integration"
2. Person 2: "What's the project status?"
3. Person 3: "Show me recent events"

If Person 2 and 3 can see Person 1's event, you're good to go! ✅

## Daily Workflow

Each morning:
1. Start gateway: `openclaw gateway start` (or it auto-starts)
2. Open TUI: `openclaw tui`
3. Check status: "What's the project status?"
4. Start work and log as you go

Throughout the day:
- Finished something? Tell OpenClaw
- Hit a blocker? Tell OpenClaw
- Made a decision? Tell OpenClaw with reasoning

Before standup:
- Ask OpenClaw: "Generate daily standup summary"
- Review what everyone did

## Files You Need

All team members should have these files:

1. `TEAM_OPENCLAW_SETUP.md` - Full setup guide
2. `project-state-schema.sql` - Database schema (one person runs)
3. `project_state_manager.py` - Python helper script (in repo)
4. `openclaw-system-prompt.md` - Prompt template (optional customization)

## Troubleshooting

**Can't connect to database?**
- Check DATABASE_URL is set: `echo $env:DATABASE_URL` (PowerShell)
- Test connection: `psql $env:DATABASE_URL -c "SELECT 1;"`

**OpenClaw not responding?**
- Check logs: `openclaw logs --follow`
- Verify API key: `openclaw config get models.providers.openrouter`
- Restart gateway: `openclaw gateway restart`

**GitHub commands fail?**
- Re-auth: `gh auth login`
- Test: `gh repo view`

## Support

- OpenClaw docs: https://docs.openclaw.ai/
- Team Discord/Slack: [your channel]
- Ask in team chat if someone else solved it!

---

**Time estimate**: 
- Initial setup: 30-45 minutes per person
- Daily overhead: ~5 minutes (just talk naturally to OpenClaw)
- Weekly time saved: 2-3 hours (no more manual status tracking!)
