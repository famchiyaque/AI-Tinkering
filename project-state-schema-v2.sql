-- Project State Management Database Schema v2
-- Enhanced for GitHub monitoring, Notion sync, and Discord notifications
-- Run this in Supabase SQL Editor

-- ============================================================================
-- CORE TABLES (from v1)
-- ============================================================================

-- Projects table: Main project tracking
CREATE TABLE IF NOT EXISTS projects (
  id SERIAL PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  status TEXT DEFAULT 'active', -- 'active', 'blocked', 'completed', 'paused'
  current_phase TEXT,
  description TEXT,
  repository_url TEXT, -- GitHub/GitLab repo link
  last_update TIMESTAMPTZ DEFAULT NOW(),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Events table: All project activities
CREATE TABLE IF NOT EXISTS events (
  id SERIAL PRIMARY KEY,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  event_type TEXT NOT NULL, -- 'progress', 'blocker', 'decision', 'pivot', 'milestone'
  description TEXT NOT NULL,
  context TEXT, -- Rich context: why, what was considered, etc.
  metadata JSONB, -- Flexible storage for git commits, links, etc.
  timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Blockers table: Track what's blocking progress
CREATE TABLE IF NOT EXISTS blockers (
  id SERIAL PRIMARY KEY,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  blocker_text TEXT NOT NULL,
  severity TEXT DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
  status TEXT DEFAULT 'open', -- 'open', 'resolved'
  assigned_to TEXT, -- Team member name/email
  created_at TIMESTAMPTZ DEFAULT NOW(),
  resolved_at TIMESTAMPTZ,
  resolution_notes TEXT
);

-- Decisions table: Capture important decisions
CREATE TABLE IF NOT EXISTS decisions (
  id SERIAL PRIMARY KEY,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  decision_text TEXT NOT NULL,
  reasoning TEXT,
  alternatives_considered TEXT,
  decided_by TEXT, -- Who made the decision
  timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Team members table
CREATE TABLE IF NOT EXISTS team_members (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE,
  github_username TEXT,
  discord_id TEXT,
  role TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Project assignments
CREATE TABLE IF NOT EXISTS project_assignments (
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  member_id INTEGER REFERENCES team_members(id) ON DELETE CASCADE,
  role TEXT, -- 'owner', 'contributor', 'reviewer'
  assigned_at TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (project_id, member_id)
);

-- ============================================================================
-- NEW TABLES (v2 additions)
-- ============================================================================

-- GitHub events tracking
CREATE TABLE IF NOT EXISTS github_events (
  id SERIAL PRIMARY KEY,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  event_type TEXT NOT NULL, -- 'push', 'pull_request', 'issue', 'release', 'comment'
  github_id TEXT, -- GitHub's ID for the event (for deduplication)
  author TEXT NOT NULL,
  author_github_username TEXT,
  title TEXT,
  description TEXT,
  url TEXT, -- Link to GitHub (commit, PR, issue)
  branch TEXT, -- For commits/PRs
  pr_number INTEGER, -- For PRs
  issue_number INTEGER, -- For issues
  status TEXT, -- For PRs: 'open', 'merged', 'closed'
  metadata JSONB, -- Full GitHub webhook/API payload
  timestamp TIMESTAMPTZ DEFAULT NOW(),
  synced_to_notion BOOLEAN DEFAULT FALSE,
  notion_page_id TEXT, -- Notion page ID after sync
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(github_id) -- Prevent duplicates
);

-- Notion sync log (tracks what's been synced to Notion)
CREATE TABLE IF NOT EXISTS notion_sync_log (
  id SERIAL PRIMARY KEY,
  event_id INTEGER, -- Can reference events, github_events, blockers, or decisions
  event_source TEXT NOT NULL, -- 'events', 'github_events', 'blockers', 'decisions'
  notion_page_id TEXT NOT NULL,
  notion_database_id TEXT NOT NULL,
  sync_action TEXT NOT NULL, -- 'created', 'updated', 'deleted'
  sync_timestamp TIMESTAMPTZ DEFAULT NOW(),
  sync_status TEXT DEFAULT 'success', -- 'success', 'failed', 'pending', 'retry'
  error_message TEXT,
  retry_count INTEGER DEFAULT 0
);

-- Discord notifications log
CREATE TABLE IF NOT EXISTS discord_notifications (
  id SERIAL PRIMARY KEY,
  event_id INTEGER,
  event_source TEXT, -- 'events', 'github_events', 'blockers', 'decisions'
  channel_id TEXT NOT NULL,
  message_id TEXT, -- Discord message ID after sending
  notification_type TEXT NOT NULL, -- 'status_update', 'blocker_alert', 'pr_review', 'commit', 'standup'
  message_content TEXT,
  mentioned_users TEXT[], -- Array of Discord user IDs mentioned
  sent_at TIMESTAMPTZ DEFAULT NOW(),
  status TEXT DEFAULT 'sent', -- 'sent', 'failed', 'pending'
  error_message TEXT
);

-- Audio messages log (for ElevenLabs integration)
CREATE TABLE IF NOT EXISTS audio_messages (
  id SERIAL PRIMARY KEY,
  source_text TEXT NOT NULL,
  audio_url TEXT, -- URL to generated audio file
  voice_id TEXT, -- ElevenLabs voice ID used
  duration_seconds FLOAT,
  character_count INTEGER,
  discord_message_id TEXT, -- If posted to Discord
  generated_at TIMESTAMPTZ DEFAULT NOW(),
  status TEXT DEFAULT 'generated' -- 'generated', 'failed', 'posted'
);

-- Automation logs (for tracking scheduled jobs)
CREATE TABLE IF NOT EXISTS automation_logs (
  id SERIAL PRIMARY KEY,
  automation_type TEXT NOT NULL, -- 'github_monitor', 'notion_sync', 'standup', 'blocker_alert'
  execution_timestamp TIMESTAMPTZ DEFAULT NOW(),
  status TEXT NOT NULL, -- 'started', 'completed', 'failed'
  duration_ms INTEGER,
  items_processed INTEGER,
  error_message TEXT,
  metadata JSONB
);

-- ============================================================================
-- INDEXES for performance
-- ============================================================================

-- Original indexes
CREATE INDEX IF NOT EXISTS idx_events_project_id ON events(project_id);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_blockers_project_status ON blockers(project_id, status);
CREATE INDEX IF NOT EXISTS idx_decisions_project_id ON decisions(project_id);

-- New indexes for v2 tables
CREATE INDEX IF NOT EXISTS idx_github_events_project_id ON github_events(project_id);
CREATE INDEX IF NOT EXISTS idx_github_events_timestamp ON github_events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_github_events_type ON github_events(event_type);
CREATE INDEX IF NOT EXISTS idx_github_events_synced ON github_events(synced_to_notion) WHERE synced_to_notion = FALSE;
CREATE INDEX IF NOT EXISTS idx_github_events_github_id ON github_events(github_id);

CREATE INDEX IF NOT EXISTS idx_notion_sync_event_id ON notion_sync_log(event_id);
CREATE INDEX IF NOT EXISTS idx_notion_sync_status ON notion_sync_log(sync_status);
CREATE INDEX IF NOT EXISTS idx_notion_sync_source ON notion_sync_log(event_source);

CREATE INDEX IF NOT EXISTS idx_discord_notif_event ON discord_notifications(event_id);
CREATE INDEX IF NOT EXISTS idx_discord_notif_status ON discord_notifications(status);
CREATE INDEX IF NOT EXISTS idx_discord_notif_type ON discord_notifications(notification_type);

CREATE INDEX IF NOT EXISTS idx_automation_logs_type ON automation_logs(automation_type);
CREATE INDEX IF NOT EXISTS idx_automation_logs_timestamp ON automation_logs(execution_timestamp DESC);

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Function to get project status summary
CREATE OR REPLACE FUNCTION get_project_summary(p_project_id INTEGER)
RETURNS JSON AS $$
DECLARE
  result JSON;
BEGIN
  SELECT json_build_object(
    'project', (SELECT row_to_json(p) FROM projects p WHERE id = p_project_id),
    'recent_commits', (
      SELECT json_agg(ge)
      FROM (
        SELECT * FROM github_events
        WHERE project_id = p_project_id AND event_type = 'push'
        ORDER BY timestamp DESC LIMIT 5
      ) ge
    ),
    'open_prs', (
      SELECT json_agg(ge)
      FROM (
        SELECT * FROM github_events
        WHERE project_id = p_project_id 
          AND event_type = 'pull_request' 
          AND status = 'open'
        ORDER BY timestamp DESC
      ) ge
    ),
    'open_blockers', (
      SELECT json_agg(b)
      FROM (
        SELECT * FROM blockers
        WHERE project_id = p_project_id AND status = 'open'
        ORDER BY severity DESC, created_at DESC
      ) b
    ),
    'recent_decisions', (
      SELECT json_agg(d)
      FROM (
        SELECT * FROM decisions
        WHERE project_id = p_project_id
        ORDER BY timestamp DESC LIMIT 5
      ) d
    )
  ) INTO result;
  
  RETURN result;
END;
$$ LANGUAGE plpgsql;

-- Function to check if GitHub event already exists
CREATE OR REPLACE FUNCTION github_event_exists(p_github_id TEXT)
RETURNS BOOLEAN AS $$
BEGIN
  RETURN EXISTS(SELECT 1 FROM github_events WHERE github_id = p_github_id);
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Insert example project (only if not exists)
INSERT INTO projects (name, description, status, current_phase, repository_url)
VALUES 
  ('Software Class Project', 'Event-driven project management with GitHub, Notion, and Discord integration', 'active', 'setup', 'https://github.com/yourteam/class-project')
ON CONFLICT (name) DO NOTHING;

-- ============================================================================
-- VIEWS for common queries
-- ============================================================================

-- View: Recent activity across all sources
CREATE OR REPLACE VIEW recent_activity AS
SELECT 
  'github' as source,
  ge.id,
  ge.project_id,
  ge.event_type,
  ge.title as description,
  ge.author,
  ge.timestamp,
  ge.url
FROM github_events ge
UNION ALL
SELECT 
  'event' as source,
  e.id,
  e.project_id,
  e.event_type,
  e.description,
  NULL as author,
  e.timestamp,
  NULL as url
FROM events e
ORDER BY timestamp DESC;

-- View: Unsynced items (needs Notion sync)
CREATE OR REPLACE VIEW unsynced_to_notion AS
SELECT 
  'github_event' as item_type,
  id,
  project_id,
  title as description,
  timestamp
FROM github_events
WHERE synced_to_notion = FALSE
UNION ALL
SELECT 
  'blocker' as item_type,
  b.id,
  b.project_id,
  b.blocker_text as description,
  b.created_at as timestamp
FROM blockers b
WHERE NOT EXISTS (
  SELECT 1 FROM notion_sync_log nsl
  WHERE nsl.event_id = b.id AND nsl.event_source = 'blockers' AND nsl.sync_status = 'success'
)
ORDER BY timestamp DESC;

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Trigger: Update project last_update when events occur
CREATE OR REPLACE FUNCTION update_project_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  UPDATE projects SET last_update = NOW() WHERE id = NEW.project_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_project_on_event
AFTER INSERT ON events
FOR EACH ROW
EXECUTE FUNCTION update_project_timestamp();

CREATE TRIGGER trg_update_project_on_github_event
AFTER INSERT ON github_events
FOR EACH ROW
EXECUTE FUNCTION update_project_timestamp();

CREATE TRIGGER trg_update_project_on_blocker
AFTER INSERT ON blockers
FOR EACH ROW
EXECUTE FUNCTION update_project_timestamp();

-- ============================================================================
-- PERMISSIONS (adjust as needed for your setup)
-- ============================================================================

-- Grant permissions to authenticated users
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO authenticated;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Run these after schema creation to verify:

-- Check all tables created
-- SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;

-- Check indexes
-- SELECT indexname, tablename FROM pg_indexes WHERE schemaname = 'public' ORDER BY tablename, indexname;

-- Test project summary function
-- SELECT get_project_summary(1);

\echo '✅ Database schema v2 created successfully!'
\echo 'Tables: projects, events, blockers, decisions, team_members, project_assignments'
\echo 'New tables: github_events, notion_sync_log, discord_notifications, audio_messages, automation_logs'
\echo 'Views: recent_activity, unsynced_to_notion'
\echo 'Functions: get_project_summary(), github_event_exists()'
