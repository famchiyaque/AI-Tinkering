# What You Need to Setup - Quick Reference

## Required Setup (Must Have)

### 1. ✅ Supabase Database (Free)
**Who**: ONE person creates, everyone connects  
**What**: Shared PostgreSQL database - your single source of truth  
**Steps**:
- Sign up: https://supabase.com/
- Create project, set password
- Get connection string (URI format)
- Share connection string with team (encrypted!)
- Run `project-state-schema.sql` in SQL Editor

**Cost**: FREE (500MB storage, plenty for your project)

---

### 2. ✅ GitHub Repository
**Who**: ONE person creates, add everyone as collaborators  
**What**: Store code, documentation, and helper scripts  
**Steps**:
- Create repo at github.com/new
- Add teammates as collaborators
- Everyone clones the repo

**Cost**: FREE

---

### 3. ✅ OpenRouter API Keys  
**Who**: EVERYONE gets their own  
**What**: AI model access (your hackathon provides credits!)  
**Steps**:
- Sign up: https://openrouter.ai/
- Go to Settings → Keys → Create Key
- Copy key (starts with `sk-or-v1-...`)
- Use during OpenClaw setup

**Cost**: FREE with hackathon credits (or pay-as-you-go, ~$0.02 per query)

---

## Optional Setup (Nice to Have)

### 4. 🔔 Discord Bot (Recommended)
**Who**: ONE person creates, everyone benefits  
**What**: Team notifications, auto-post standup summaries  
**Steps**:
- Create Discord server (if don't have one)
- Create bot at discord.com/developers
- Get bot token
- Each person configures it in OpenClaw

**Cost**: FREE

**Worth it?** YES if you want automated standup summaries posted to Discord

---

### 5. 🔐 Password Manager (Recommended)
**Who**: Whole team uses  
**What**: Securely share DATABASE_URL and bot tokens  
**Options**:
- 1Password (free for students)
- Bitwarden (free tier)
- LastPass (free tier)

**Cost**: FREE

**Worth it?** YES - never share credentials via Discord/email

---

## Time Investment

| Setup Phase | Who | Time Required |
|-------------|-----|---------------|
| Supabase database | 1 person | 10 minutes |
| GitHub repo | 1 person | 5 minutes |
| OpenRouter key | Everyone | 2 minutes |
| OpenClaw install | Everyone | 30-45 minutes |
| Discord bot (optional) | 1 person | 15 minutes |

**Total team time**: ~1 hour if you do it together on a call

---

## What Each Service Does

```
┌─────────────────────────────────────────────────┐
│  Supabase (PostgreSQL Database)                 │
│  - Stores: projects, events, blockers,          │
│    decisions                                    │
│  - Single source of truth for project state    │
│  - Everyone reads/writes                        │
└─────────────────────────────────────────────────┘
                    ▲
                    │ (queries/updates)
                    │
┌─────────────────────────────────────────────────┐
│  OpenClaw (on each person's computer)           │
│  - Natural language interface                   │
│  - Personal AI assistant                        │
│  - Talks to database automatically              │
└─────────────────────────────────────────────────┘
                    ▲
                    │ (uses)
                    │
┌─────────────────────────────────────────────────┐
│  OpenRouter (AI Models)                         │
│  - Provides: GPT-4, Claude, Llama, etc.         │
│  - Powers the AI responses                      │
│  - You have hackathon credits!                  │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  GitHub (Code Repository)                       │
│  - Code, docs, helper scripts                   │
│  - Everyone clones and contributes              │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  Discord Bot (Optional - Team Notifications)    │
│  - Posts standup summaries                      │
│  - Notifies about blockers                      │
│  - Team-wide visibility                         │
└─────────────────────────────────────────────────┘
```

---

## Decision Matrix

### Should we set up Discord bot?

**YES if**:
- ✅ Team uses Discord regularly
- ✅ Want automated standup summaries
- ✅ Want team visibility of blockers
- ✅ Have 15 minutes to set it up

**NO if**:
- ❌ Team doesn't use Discord
- ❌ Just want to try OpenClaw first
- ❌ Time-constrained (hackathon deadline soon)

**Verdict**: Set it up after you get basic OpenClaw working. Not required on day 1.

---

### Should we use a password manager?

**YES** - Sharing database credentials via Discord/Slack/email is insecure.

Use Signal (encrypted messaging) or password manager to share the Supabase DATABASE_URL.

---

## Cost Breakdown (Per Month)

| Service | Free Tier | What You Get |
|---------|-----------|--------------|
| **Supabase** | ✅ FREE | 500MB DB, unlimited API requests |
| **GitHub** | ✅ FREE | Unlimited public/private repos |
| **OpenRouter** | ✅ FREE with credits | ~1000 queries with hackathon credits |
| **Discord** | ✅ FREE | Unlimited messages/bots |
| **Password Manager** | ✅ FREE | 1Password free for students, Bitwarden free forever |

**Total Cost**: $0 for your class project! 🎉

---

## Setup Order (Recommended)

Do this **in order** for smoothest experience:

### Day 1: Core Setup (1 hour team meeting)
1. One person creates Supabase → shares DATABASE_URL
2. One person creates GitHub repo → adds collaborators  
3. Everyone gets OpenRouter API key
4. Everyone installs OpenClaw individually
5. Everyone tests: "What's the project status?"

### Day 2-3: Start Using It
6. Team logs progress for 2-3 days
7. Test queries: "What did we accomplish?"
8. Document a decision with full reasoning

### Day 4: Optional Enhancements
9. Set up Discord bot (if team wants it)
10. Configure daily standup automation
11. Link git commits to project events

---

## Quick Answers

**Q: Can we skip Supabase and just use OpenClaw?**  
A: No - OpenClaw is the interface, Supabase is where data is stored. You need both.

**Q: Can we all share one OpenRouter API key?**  
A: Not recommended - each person should have their own key. Your hackathon might provide credit codes for everyone.

**Q: Do we all need to install OpenClaw?**  
A: Yes - each person runs their own instance. Think of it like everyone having their own AI assistant that talks to the shared database.

**Q: What if one person is offline - can others still use the system?**  
A: Yes! The database is in the cloud (Supabase), so everyone can access it independently.

**Q: Can we use this for multiple projects?**  
A: Yes - just create multiple projects in the same database. Each project has its own events, blockers, etc.

**Q: What happens to our data after the class ends?**  
A: It stays in Supabase forever (free tier). You can export it or delete it anytime.

---

## What You DON'T Need

❌ VPS/server hosting (Supabase is cloud-hosted)  
❌ Docker (everything runs locally)  
❌ Special networking setup (all cloud-based)  
❌ Database administration experience (schema provided)  
❌ Linux/WSL (works on Windows native)  
❌ Paid subscriptions (everything free tier)

---

## Summary: Just 3 Things to Set Up

1. **Supabase** (1 person creates) → shared database
2. **GitHub** (1 person creates) → code repo
3. **OpenRouter** (everyone gets key) → AI models

**Discord bot** is optional - add it later if you want!

---

**Total setup time**: ~1 hour as a team  
**Total cost**: $0  
**Time saved weekly**: 2-3 hours per person  

**Start with `TEAM_OPENCLAW_SETUP.md` for detailed steps!**
