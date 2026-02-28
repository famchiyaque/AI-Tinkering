-- Project State Management Database Schema
-- Run this with: psql -U postgres -f project-state-schema.sql

-- Create database (run separately if needed)
-- CREATE DATABASE project_state;

-- Switch to the database
\c project_state;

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

-- Team members table (optional, for multi-person projects)
CREATE TABLE IF NOT EXISTS team_members (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE,
  role TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Project assignments (optional)
CREATE TABLE IF NOT EXISTS project_assignments (
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  member_id INTEGER REFERENCES team_members(id) ON DELETE CASCADE,
  role TEXT, -- 'owner', 'contributor', 'reviewer'
  assigned_at TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (project_id, member_id)
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_events_project_id ON events(project_id);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_blockers_project_status ON blockers(project_id, status);
CREATE INDEX IF NOT EXISTS idx_decisions_project_id ON decisions(project_id);

-- Insert example project
INSERT INTO projects (name, description, status, current_phase, repository_url)
VALUES 
  ('Software Class Project', 'Class project with multiple sources of truth problem', 'active', 'setup', 'https://github.com/yourteam/class-project')
ON CONFLICT (name) DO NOTHING;

-- Grant permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO your_user;

\echo 'Database schema created successfully!'
