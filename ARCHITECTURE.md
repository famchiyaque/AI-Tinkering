# Project State Management Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Your Software Team                       │
└─────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
            ┌──────────┐  ┌──────────┐  ┌──────────┐
            │ Member 1 │  │ Member 2 │  │ Member 3 │
            │ OpenClaw │  │ OpenClaw │  │ OpenClaw │
            │ Gateway  │  │ Gateway  │  │ Gateway  │
            └────┬─────┘  └────┬─────┘  └────┬─────┘
                 │             │             │
                 │             │             │
                 └─────────────┼─────────────┘
                               │
                               ▼
                 ┌─────────────────────────┐
                 │  Shared PostgreSQL DB   │
                 │  (Supabase / Cloud)     │
                 ├─────────────────────────┤
                 │ • projects              │
                 │ • events                │
                 │ • blockers              │
                 │ • decisions             │
                 │ • team_members          │
                 └─────────────────────────┘
                               │
                               │ (queries/updates)
                               │
                               ▼
                 ┌─────────────────────────┐
                 │   GitHub Repository     │
                 │                         │
                 │ • Code                  │
                 │ • Issues & PRs          │
                 │ • Commit History        │
                 └─────────────────────────┘
```

## Data Flow

### 1. Logging Progress
```
Developer says:
"Finished the login page"
         │
         ▼
    OpenClaw parses intent
         │
         ▼
    Runs Python script:
    project_state_manager.py
         │
         ▼
    PostgreSQL INSERT INTO events
    (event_type='progress', ...)
         │
         ▼
    Confirms to developer
```

### 2. Querying Status
```
Developer asks:
"What's our project status?"
         │
         ▼
    OpenClaw queries database
         │
         ▼
    Fetches:
    - Current project info
    - Recent events (last 10)
    - Open blockers
    - Recent decisions
         │
         ▼
    Formats human-readable summary
         │
         ▼
    Returns to developer
```

### 3. Git Integration
```
Developer commits code
         │
         ▼
    git commit -m "feat: add OAuth"
         │
         ▼
    OpenClaw (on request) scans:
    git log --since="24 hours ago"
         │
         ▼
    Links commits to events:
    UPDATE events SET metadata = 
    '{"commit": "abc123", ...}'
         │
         ▼
    Traceability: know which code
    relates to which progress
```

## Component Responsibilities

### OpenClaw Gateway (Per Developer)
- Natural language interface
- Parses user intent
- Calls Python scripts
- Queries database
- Generates summaries
- **Private**: Each developer's conversations stay local

### Shared PostgreSQL Database
- Single source of truth for project state
- Tracks: progress, blockers, decisions
- Queryable by all team members
- Indexed for fast queries
- **Shared**: All developers read/write

### Python Helper Scripts
- Abstraction layer for database
- Provides clean API for common operations
- Can be called by OpenClaw or manually
- Handles SQL complexity

### GitHub Repository
- Code storage
- Issue tracking (optional)
- Commit history
- **Linked**: Commits can reference events

## Why This Architecture?

### Problem: Multiple Sources of Truth
- Notion has meeting notes
- Docusaurus has docs
- Drive has diagrams
- GitHub has code
- **Nobody knows what's actually happening**

### Solution: Event-Driven State Management
- **One database** for project state
- **Natural language** updates (via OpenClaw)
- **Automatic** history tracking
- **Queryable** anytime
- **Shared** across team

### Benefits

1. **No Manual Updates**: Just talk to OpenClaw
2. **Automatic History**: Every event is timestamped
3. **Context Preservation**: "Why did we decide X?" → instant answer
4. **Blocker Visibility**: Everyone knows what's stuck
5. **Standup Automation**: Daily summaries write themselves
6. **Git Integration**: Link commits to progress
7. **Multi-Platform**: Works from terminal, web, Discord, Telegram

## Comparison to Traditional Tools

| Feature | Jira/Trello | This System |
|---------|-------------|-------------|
| Update Method | Manual card dragging | Natural conversation |
| Context Capture | Limited text fields | Full reasoning in events |
| History | Basic changelog | Rich event stream |
| Query Interface | UI filters | Natural language |
| Git Integration | Manual links | Automatic scanning |
| Decision Log | Scattered in comments | Dedicated table |
| Blockers | Manual tagging | Severity + auto-tracking |
| Standup Prep | Manual review | Auto-generated summary |

## Security & Privacy

- **Database**: Shared, requires credentials (DATABASE_URL)
- **OpenClaw Conversations**: Private to each developer
- **API Keys**: Stored locally in `~/.openclaw/.env`
- **Git History**: Public/private per repo settings

## Scalability

This architecture works for:
- **Small teams** (2-5 people): Perfect fit
- **Medium teams** (5-15 people): Still good, may want Discord integration
- **Large teams** (15+ people): Need sub-projects, may want multiple databases

## Future Extensions

- [ ] Discord bot for team notifications
- [ ] Slack integration for standup summaries
- [ ] Web dashboard for visual project timeline
- [ ] Analytics: velocity tracking, blocker patterns
- [ ] AI-powered sprint planning based on historical data
- [ ] Notion sync (read meeting notes, extract decisions)
- [ ] Automatic PR linking (detect "fixes #123" in commits)

---

## Real-World Example

**Scenario**: Your team is building a course management system

**Monday Morning**:
- **Sarah**: "Starting work on the student dashboard"
  - OpenClaw logs: event(progress, "Starting student dashboard")
  - Project phase: "student_dashboard"

**Tuesday Afternoon**:
- **Mike**: "Blocked on database migration - need admin access"
  - OpenClaw logs: blocker(severity=high, "Need DB admin access")
  - Project status: "blocked"

**Wednesday**:
- **Sarah**: "What are we blocked on?"
  - OpenClaw queries: `SELECT * FROM blockers WHERE status='open'`
  - Returns: Mike's blocker
- **Sarah**: Fixes admin access issue
- **Mike**: "Blocker resolved, got admin access from IT"
  - OpenClaw: updates blocker(status='resolved')
  - Project status: "active" (if no other blockers)

**Thursday Standup**:
- **Anyone**: "Generate standup summary"
  - OpenClaw scans last 24 hours
  - Shows: Sarah's progress, Mike's blocker resolution, commits linked

**Result**: Everyone always knows the project state without manual updates!
