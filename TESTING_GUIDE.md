# Testing Guide - OpenClaw Project Management System

## Pre-Testing Checklist

Before running tests, ensure you have:
- [ ] Completed infrastructure setup (Supabase, Notion, Discord)
- [ ] All API keys in `~/.openclaw/.env`
- [ ] Installed Python packages: `pip install -r requirements.txt`
- [ ] Database schema loaded in Supabase

## Test Plan

### Test 1: Database Connection (2 minutes)

**Test database connectivity**

```powershell
python
```

```python
import os
from dotenv import load_dotenv
import psycopg2

load_dotenv(os.path.expanduser('~/.openclaw/.env'))
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT name FROM projects;")
print(cur.fetchall())  # Should show: [('Software Class Project',)]
conn.close()
print("✅ Database connection works!")
```

**Expected:** See project name printed

---

### Test 2: GitHub Monitor (5 minutes)

**Test GitHub API and event monitoring**

```powershell
python github_monitor.py
```

**Expected output:**
```
✅ Connected to project ID: 1
🚀 GitHub Monitor - [timestamp]
   Repository: yourorg/yourrepo

🔍 Checking commits since [date]...
  ✅ Logged: push - feat: add login page
  📝 Processed 3 new commits

🔍 Checking pull requests...
  ✅ Logged: pull_request - PR #12: Update README
  📝 Processed 2 PR updates

✅ Monitoring cycle complete: 5 events processed in 2341ms
```

**Verify:**
1. Check Supabase → `github_events` table → Should see new entries
2. Press Ctrl+C to stop
3. Run again → Should not duplicate events (skipped messages)

---

### Test 3: Notion Sync (5 minutes)

**Test Notion API and card creation**

```powershell
python notion_sync.py
```

**Expected output:**
```
✅ Connected to Notion database: Project Management Board
✅ Connected to project ID: 1

🔄 Notion Sync - [timestamp]

📝 Syncing GitHub events...
   Found 5 unsynced events
  ✅ Synced: push - feat: add login page
  ✅ Synced: pull_request - PR #12: Update README
  
🚫 Syncing blockers...
   Found 0 unsynced blockers

✅ Sync cycle complete: 5 items synced to Notion
```

**Verify:**
1. Open your Notion board in browser
2. Should see new cards created for commits/PRs
3. Cards should have:
   - Title matching event
   - Status (In Progress, In Review, etc.)
   - Priority
   - GitHub Link
4. Press Ctrl+C to stop

---

### Test 4: Discord Bot (10 minutes)

**Test Discord bot connection and commands**

```powershell
python discord_bot.py
```

**Expected output:**
```
✅ Discord Bot logged in as ProjectManagementBot#1234
   Guild ID: 1234567890
   Connected to 1 server(s)
   Monitoring channels:
     - Updates: 1111111
     - Standups: 2222222
     - Blockers: 3333333
     - Ask Bot: 4444444

🤖 Bot is ready!
```

**Test commands in Discord:**

**In any channel:**
```
!help
```
Expected: Bot shows help menu with all commands

```
!status
```
Expected: Embedded message with project status, recent commits, PRs, blockers

```
!blockers
```
Expected: List of open blockers (or "No open blockers")

```
!activity 24
```
Expected: List of activity from last 24 hours

```
!decisions PostgreSQL
```
Expected: Search results for decisions mentioning PostgreSQL

```
!standup
```
Expected: Full standup summary with sections

**In #ask-bot channel:**
```
@ProjectManagementBot what's the status?
```
Expected: Bot responds with status (same as !status)

```
@ProjectManagementBot what are we blocked on?
```
Expected: Bot responds with blockers

```
@ProjectManagementBot why did we choose X?
```
Expected: Bot searches decisions

**Keep bot running for next test...**

---

### Test 5: End-to-End Flow (15 minutes)

**Test complete automation pipeline**

**Step 1: Create a test commit**
```powershell
cd your-repo
echo "Test file for monitoring" > test_monitor.txt
git add test_monitor.txt
git commit -m "test: monitoring system integration"
git push
```

**Step 2: Monitor the flow**

Watch in this order (should take ~2-3 minutes):

1. **GitHub Monitor terminal**
   - Wait for next cycle (60 seconds max)
   - Should see: "✅ Logged: push - test: monitoring system integration"

2. **Check Supabase**
   - Open Supabase → Table Editor → `github_events`
   - Should see new row with your test commit

3. **Notion Sync terminal**
   - Wait for next cycle (30 seconds max)
   - Should see: "✅ Synced: push - test: monitoring system integration"

4. **Check Notion Board**
   - Refresh your Notion board
   - Should see new card: "test: monitoring system integration"
   - Status: "In Progress"
   - Has GitHub Link

5. **Discord Bot**
   - Check #project-updates channel
   - Should see: "💻 **Push**: test: monitoring system integration"

**Success criteria:**
- ✅ Commit logged to database within 60 seconds
- ✅ Card created in Notion within 90 seconds
- ✅ Notification posted to Discord within 5 minutes

---

### Test 6: Blocker Alert Flow (5 minutes)

**Test blocker tracking and notifications**

**Add a test blocker manually:**

```powershell
python project_state_manager.py blocker "Software Class Project" "Test high-severity blocker for monitoring" "high"
```

Expected: "🚫 Logged blocker #X"

**Verify:**

1. **Notion Sync** (wait 30 seconds)
   - Should sync blocker to Notion
   - Check Notion board → Should see "🚫 BLOCKER:" card
   - Status: "Blocked"
   - Priority: "High"

2. **Discord Bot** (wait 5 minutes max)
   - Check #blockers channel
   - Should see: "🚫 **NEW HIGH BLOCKER**: Test high-severity blocker..."

3. **Test blocker query:**
   ```
   In Discord: !blockers
   ```
   Should show the test blocker

---

### Test 7: Audio Generation (Optional, 3 minutes)

**Test ElevenLabs integration**

```powershell
python elevenlabs_audio.py "This is a test of the audio generation system"
```

Expected:
```
🎤 Generating audio (49 characters)...
✅ Audio saved to: output.mp3

✅ Success! Audio saved to output.mp3
   Size: 12345 bytes
   Characters: 49
```

**Verify:**
- Check current directory for `output.mp3`
- Play the file → Should hear your text spoken

**List available voices:**
```powershell
python elevenlabs_audio.py --voices
```

---

### Test 8: Startup Script (5 minutes)

**Test running all services together**

Stop all individual scripts (Ctrl+C on each), then:

```powershell
python start_all.py
```

Expected:
```
🔍 Checking dependencies...
✅ All dependencies installed

🔍 Checking environment variables...
✅ All required environment variables set

🚀 Starting GitHub Monitor...
✅ GitHub Monitor started (PID: 12345)

🚀 Starting Notion Sync...
✅ Notion Sync started (PID: 12346)

🚀 Starting Discord Bot...
✅ Discord Bot started (PID: 12347)

Running services:
  ● GitHub Monitor (PID: 12345)
  ● Notion Sync (PID: 12346)
  ● Discord Bot (PID: 12347)

📊 Live logs (Ctrl+C to stop):
[GitHub Monitor] 🔍 Checking commits...
[Notion Sync] 🔄 Syncing events...
[Discord Bot] ✅ Bot is ready!
```

**Verify:**
- All three services running
- Logs appearing from all services
- Press Ctrl+C → All services stop cleanly

---

## Troubleshooting

### Database Connection Fails
```
❌ Error: could not connect to server
```

**Fix:**
1. Check `DATABASE_URL` in `~/.openclaw/.env`
2. Verify password is correct
3. Check Supabase dashboard → Project is running
4. Test manually: `psql $env:DATABASE_URL -c "SELECT 1;"`

### GitHub Monitor: "Authentication failed"
```
❌ Error: 401 Bad credentials
```

**Fix:**
1. Check `GITHUB_TOKEN` in `.env`
2. Token might be expired → Generate new one
3. Verify token has `repo` scope

### Notion Sync: "Could not find database"
```
❌ Error: Could not find database with ID
```

**Fix:**
1. Check `NOTION_DATABASE_ID` in `.env`
2. Verify integration has access to database (Share → Check integration is invited)
3. Try fetching database manually with Python to test

### Discord Bot: "Privileged intent required"
```
❌ Error: Privileged intent provided is not enabled
```

**Fix:**
1. Go to Discord Developer Portal
2. Your Application → Bot → Privileged Gateway Intents
3. Enable: Message Content Intent, Server Members Intent, Presence Intent
4. Save changes, restart bot

### Notion: "Rate limit exceeded"
```
❌ Error: Rate limited
```

**Fix:**
1. This is normal if syncing many events
2. Script automatically waits 0.3s between requests
3. If still happening, increase `time.sleep(0.3)` to `time.sleep(0.5)` in `notion_sync.py`

---

## Performance Benchmarks

**Expected performance:**

| Metric | Expected Value |
|--------|----------------|
| GitHub check cycle | 30-60 seconds |
| Events logged per cycle | 0-20 |
| Notion sync cycle | 30 seconds |
| Cards created per cycle | 0-20 |
| Discord response time | < 2 seconds |
| Database query time | < 100ms |
| Audio generation | 2-5 seconds |

---

## Success Criteria Summary

Your system is working correctly if:

- ✅ GitHub events appear in database within 60 seconds
- ✅ Notion cards created within 90 seconds
- ✅ Discord notifications posted within 5 minutes
- ✅ Bot responds to commands in < 2 seconds
- ✅ No duplicate events logged
- ✅ All services restart cleanly after Ctrl+C
- ✅ Audio generates successfully (optional)

---

## Next Steps After Testing

Once all tests pass:

1. **Clean up test data:**
   - Delete test commit if needed
   - Remove test blocker: `UPDATE blockers SET status='resolved' WHERE id=X`
   - Archive test Notion cards

2. **Run in production:**
   ```powershell
   python start_all.py
   ```

3. **Monitor for 24 hours:**
   - Check logs for errors
   - Verify notifications working
   - Ensure no rate limiting issues

4. **Customize:**
   - Adjust polling intervals in `.env`
   - Customize Discord messages
   - Add more slash commands
   - Set up automated standup cron job

---

## Demo Script for Hackathon

**5-minute demo flow:**

1. **Show Notion board** (currently has some cards)
2. **Push a commit** to GitHub
3. **Show GitHub Monitor** detecting it (live terminal)
4. **Wait 30 seconds**, refresh Notion → Card appears
5. **Check Discord** → Notification posted
6. **Ask bot:** `@bot what's the status?`
7. **Bot responds** with formatted status
8. **Ask for audio:** `@bot standup`
9. **Generate audio** of summary (optional)
10. **Show database** in Supabase → All events logged

**Judges see:**
✅ Zero manual work
✅ Real-time automation
✅ Multiple interfaces
✅ Professional implementation

Good luck! 🚀
