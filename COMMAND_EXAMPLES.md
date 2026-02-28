# OpenClaw Command Examples
## Copy-paste these into OpenClaw TUI or use via CLI

## Getting Started

### Test your setup
```
Hello, can you connect to the database and show me all projects?
```

### Initialize your first project
```
Create a new project called "Software Class Project" with description "Course management system for CS 101" and set status to active
```

## Daily Usage

### Logging Progress

**Simple progress update:**
```
Finished implementing the login page
```

**Detailed progress with context:**
```
Completed the user authentication flow. It took longer than expected because we had to configure OAuth with Google. The flow now supports email/password and Google Sign-In. Moving to user profile management next.
```

**Progress with git commit link:**
```
Just pushed commit abc1234 - added password reset functionality. Check the repo for details.
```

### Reporting Blockers

**Simple blocker:**
```
Blocked on getting the Notion API key from Sarah
```

**Detailed blocker with severity:**
```
High priority blocker: Can't deploy to production because we're waiting for SSL certificate approval from IT. This is blocking the entire release, no workaround available.
```

**Medium priority blocker:**
```
Blocked on code review for PR #47 - need feedback from Mike before I can merge and continue with the next feature
```

### Resolving Blockers

```
The Notion API key blocker is resolved - Sarah shared it via 1Password
```

```
Blocker resolved: Got the SSL certificate from IT, deploying to production now
```

### Logging Decisions

**Simple decision:**
```
We decided to use Tailwind CSS for styling instead of plain CSS
```

**Detailed decision with reasoning:**
```
Decision: We're using PostgreSQL instead of MongoDB for our database.

Reasoning: Our data is highly relational (students, courses, enrollments, grades) and we need strong ACID compliance for grade calculations. PostgreSQL also has better TypeScript support via Prisma.

Alternatives considered:
- MongoDB: Better for document storage, but we don't have that use case
- MySQL: Viable option but team is more familiar with PostgreSQL
- SQLite: Too limited for production with multiple users

This decision was made by the team after a 30-minute discussion on Tuesday.
```

**Decision with context:**
```
Decided to use Docusaurus for documentation after evaluating GitBook and MkDocs. Docusaurus has better GitHub integration, supports React components for interactive examples, and the team already knows React. GitBook requires a paid plan for private repos, and MkDocs would add Python to our stack unnecessarily.
```

## Querying Project State

### Get project status
```
What's the status of our Software Class Project?
```

```
Show me the current project status with recent activity
```

### Check blockers
```
What are we currently blocked on?
```

```
Show all open blockers across all projects
```

```
Are there any critical blockers?
```

### Search decisions
```
Why did we choose PostgreSQL?
```

```
What did we decide about the documentation tool?
```

```
Search decisions for "authentication"
```

### View recent activity
```
What happened in the last 24 hours?
```

```
Show me recent events for the Software Class Project
```

```
What did the team work on this week?
```

### Query specific areas
```
What's the current phase of the project?
```

```
When was the last update to the project?
```

```
Who's working on what right now?
```

## Team Coordination

### Daily standup preparation
```
Generate our daily standup summary
```

```
Create a standup summary for the Software Class Project
```

### Check team blockers
```
Are there any blockers that need team attention?
```

```
Show blockers that have been open for more than 3 days
```

### Review decisions
```
List all decisions we've made this month
```

```
Show me the major decisions we've made about architecture
```

## Git Integration

### Link commits to progress
```
Check recent commits and update project state
```

```
Scan the last 10 commits and link them to project events
```

### Review commit history
```
What commits were made in the last 24 hours?
```

```
Show me commits related to authentication
```

### Check PR status
```
Are there any open PRs that need review?
```

```
What's the status of PR #47?
```

## Advanced Queries

### Timeline and history
```
Show me a timeline of major events this month
```

```
What was our progress like last week compared to this week?
```

### Analytics
```
How many blockers have we resolved this month?
```

```
What types of events are most common?
```

### Context recovery
```
We made a decision about caching last week - what was it and why?
```

```
There was a blocker about database migrations - what happened with that?
```

## Automation Setup

### Configure cron jobs
```
Set up a daily standup summary that runs at 9 AM every weekday
```

```
Create a cron job to check for stale blockers (open >3 days) every Monday at 10 AM
```

### Discord/Slack integration
```
Send the daily standup summary to our Discord channel
```

```
Post critical blockers to Slack #engineering channel
```

## Troubleshooting

### Database connection
```
Can you verify the database connection is working?
```

```
Test the connection to the project state database
```

### Check configuration
```
What database are we connected to?
```

```
Show me the current OpenClaw configuration
```

## Example Full Conversation

```
You: Good morning! What's the project status?

OpenClaw: Good morning! Here's the status of Software Class Project:

**Status**: Active
**Current Phase**: User Authentication
**Last Update**: 2 hours ago

**Recent Progress** (last 24 hours):
- Sarah completed login page implementation
- Mike finished OAuth integration with Google
- Database migration for user sessions completed

**Open Blockers** (1):
- [MEDIUM] Waiting for code review on PR #47 (1 day old)

**Recent Decisions**:
- Decided to use Tailwind CSS for styling (yesterday)
- Decided to deploy on Vercel instead of Netlify (3 days ago)

Would you like more details on anything?

---

You: Finished the password reset feature. It uses email tokens that expire after 1 hour. Moving to profile management next.

OpenClaw: ✅ Logged your progress! Updated project state:
- Event logged: "Completed password reset feature"
- Context: "Uses email tokens with 1-hour expiration"
- Next phase: "Profile Management"

Would you like me to check if there are any related git commits to link?

---

You: Yes, check commits

OpenClaw: Found 2 relevant commits from the last hour:
- abc1234: "feat: add password reset endpoint"
- def5678: "feat: email token generation and validation"

Linked these commits to your progress event. Great work! 🎉

---

You: What's blocking us right now?

OpenClaw: We have 1 open blocker:

**[MEDIUM] PR #47 needs code review** (blocked for 1 day)
- Assigned to: Mike
- Context: Password reset feature PR waiting for review

Would you like me to:
1. Ping Mike on Discord to review?
2. Check if there are other reviewers available?
3. Update the blocker severity?
```

## Tips for Effective Use

1. **Be conversational**: You don't need formal commands, just talk naturally
2. **Add context**: More detail = better project history
3. **Link commits**: Mention commit hashes or PR numbers when relevant
4. **Update blockers**: When resolved, say so - don't leave them hanging
5. **Document decisions**: The "why" is more important than the "what"
6. **Query often**: Don't guess - ask OpenClaw for current state
7. **Use daily summaries**: Great for standups and sprint reviews
8. **Capture alternatives**: When logging decisions, mention what you didn't choose

## Integration with Existing Tools

### Notion Integration
```
I just documented the API design in Notion. Log this as a progress event: "Completed API documentation in Notion - see link [URL]"
```

### Google Drive
```
Uploaded architecture diagram to Drive. Link: [URL]. Decision: Using microservices architecture based on this design.
```

### Slack/Discord
```
Post the current project status to our Discord #engineering channel
```

---

**Pro tip**: Set up keyboard shortcuts or shell aliases for common commands:

```powershell
# PowerShell profile (~\Documents\PowerShell\Microsoft.PowerShell_profile.ps1)
function oc-status { openclaw agent --session-id main --message "What's the project status?" }
function oc-blockers { openclaw agent --session-id main --message "Show all open blockers" }
function oc-standup { openclaw agent --session-id main --message "Generate daily standup" }
```

Then just type `oc-status` instead of the full command!
