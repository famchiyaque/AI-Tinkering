"""
Project State Manager for OpenClaw
Provides helper functions for logging events, blockers, and decisions
to the shared PostgreSQL database.

Usage: This script can be called by OpenClaw via the bash tool,
or used directly by team members.
"""

import os
import sys
import json
from datetime import datetime
from typing import Optional, List, Dict
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db_connection():
    """Get database connection from environment variable."""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable not set")
    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)

def log_progress(project_name: str, description: str, context: str = None, metadata: dict = None):
    """Log a progress event."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Get or create project
    cur.execute("SELECT id FROM projects WHERE name = %s", (project_name,))
    result = cur.fetchone()
    if result:
        project_id = result['id']
    else:
        cur.execute(
            "INSERT INTO projects (name, status) VALUES (%s, 'active') RETURNING id",
            (project_name,)
        )
        project_id = cur.fetchone()['id']
    
    # Insert event
    cur.execute(
        """INSERT INTO events (project_id, event_type, description, context, metadata)
           VALUES (%s, 'progress', %s, %s, %s) RETURNING id""",
        (project_id, description, context, json.dumps(metadata) if metadata else None)
    )
    event_id = cur.fetchone()['id']
    
    # Update project timestamp
    cur.execute(
        "UPDATE projects SET last_update = NOW() WHERE id = %s",
        (project_id,)
    )
    
    conn.commit()
    cur.close()
    conn.close()
    
    return event_id

def log_blocker(project_name: str, blocker_text: str, severity: str = 'medium'):
    """Log a blocker."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id FROM projects WHERE name = %s", (project_name,))
    result = cur.fetchone()
    if not result:
        print(f"Error: Project '{project_name}' not found")
        return None
    
    project_id = result['id']
    
    # Insert blocker
    cur.execute(
        """INSERT INTO blockers (project_id, blocker_text, severity, status)
           VALUES (%s, %s, %s, 'open') RETURNING id""",
        (project_id, blocker_text, severity)
    )
    blocker_id = cur.fetchone()['id']
    
    # Update project status to blocked
    cur.execute(
        "UPDATE projects SET status = 'blocked', last_update = NOW() WHERE id = %s",
        (project_id,)
    )
    
    # Log event
    cur.execute(
        """INSERT INTO events (project_id, event_type, description, context)
           VALUES (%s, 'blocker', %s, %s)""",
        (project_id, f"Blocked: {blocker_text}", f"Severity: {severity}")
    )
    
    conn.commit()
    cur.close()
    conn.close()
    
    return blocker_id

def resolve_blocker(blocker_id: int, resolution_notes: str = None):
    """Mark a blocker as resolved."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute(
        """UPDATE blockers 
           SET status = 'resolved', resolved_at = NOW(), resolution_notes = %s
           WHERE id = %s
           RETURNING project_id""",
        (resolution_notes, blocker_id)
    )
    result = cur.fetchone()
    if not result:
        print(f"Error: Blocker {blocker_id} not found")
        return False
    
    project_id = result['project_id']
    
    # Check if any blockers remain
    cur.execute(
        "SELECT COUNT(*) as count FROM blockers WHERE project_id = %s AND status = 'open'",
        (project_id,)
    )
    open_count = cur.fetchone()['count']
    
    # If no blockers remain, set status back to active
    if open_count == 0:
        cur.execute(
            "UPDATE projects SET status = 'active', last_update = NOW() WHERE id = %s",
            (project_id,)
        )
    
    conn.commit()
    cur.close()
    conn.close()
    
    return True

def log_decision(project_name: str, decision_text: str, reasoning: str = None, 
                 alternatives: str = None, decided_by: str = None):
    """Log a decision."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id FROM projects WHERE name = %s", (project_name,))
    result = cur.fetchone()
    if not result:
        print(f"Error: Project '{project_name}' not found")
        return None
    
    project_id = result['id']
    
    # Insert decision
    cur.execute(
        """INSERT INTO decisions 
           (project_id, decision_text, reasoning, alternatives_considered, decided_by)
           VALUES (%s, %s, %s, %s, %s) RETURNING id""",
        (project_id, decision_text, reasoning, alternatives, decided_by)
    )
    decision_id = cur.fetchone()['id']
    
    # Log event
    cur.execute(
        """INSERT INTO events (project_id, event_type, description, context)
           VALUES (%s, 'decision', %s, %s)""",
        (project_id, f"Decision: {decision_text}", reasoning)
    )
    
    cur.execute(
        "UPDATE projects SET last_update = NOW() WHERE id = %s",
        (project_id,)
    )
    
    conn.commit()
    cur.close()
    conn.close()
    
    return decision_id

def get_project_status(project_name: str) -> Dict:
    """Get comprehensive project status."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Get project info
    cur.execute("SELECT * FROM projects WHERE name = %s", (project_name,))
    project = cur.fetchone()
    if not project:
        return {"error": f"Project '{project_name}' not found"}
    
    project_id = project['id']
    
    # Get recent events (last 10)
    cur.execute(
        """SELECT * FROM events 
           WHERE project_id = %s 
           ORDER BY timestamp DESC LIMIT 10""",
        (project_id,)
    )
    events = cur.fetchall()
    
    # Get open blockers
    cur.execute(
        """SELECT * FROM blockers 
           WHERE project_id = %s AND status = 'open'
           ORDER BY severity DESC, created_at DESC""",
        (project_id,)
    )
    blockers = cur.fetchall()
    
    # Get recent decisions
    cur.execute(
        """SELECT * FROM decisions 
           WHERE project_id = %s 
           ORDER BY timestamp DESC LIMIT 5""",
        (project_id,)
    )
    decisions = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return {
        "project": dict(project),
        "recent_events": [dict(e) for e in events],
        "open_blockers": [dict(b) for b in blockers],
        "recent_decisions": [dict(d) for d in decisions]
    }

def get_all_blockers() -> List[Dict]:
    """Get all open blockers across all projects."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute(
        """SELECT b.*, p.name as project_name
           FROM blockers b
           JOIN projects p ON b.project_id = p.id
           WHERE b.status = 'open'
           ORDER BY b.severity DESC, b.created_at DESC"""
    )
    blockers = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return [dict(b) for b in blockers]

def search_decisions(query: str) -> List[Dict]:
    """Search decisions by text."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute(
        """SELECT d.*, p.name as project_name
           FROM decisions d
           JOIN projects p ON d.project_id = p.id
           WHERE d.decision_text ILIKE %s 
              OR d.reasoning ILIKE %s
              OR d.alternatives_considered ILIKE %s
           ORDER BY d.timestamp DESC""",
        (f'%{query}%', f'%{query}%', f'%{query}%')
    )
    decisions = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return [dict(d) for d in decisions]

def daily_standup_summary(project_name: str = None) -> str:
    """Generate a daily standup summary."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # If no project specified, summarize all
    if project_name:
        cur.execute("SELECT id FROM projects WHERE name = %s", (project_name,))
        result = cur.fetchone()
        if not result:
            return f"Project '{project_name}' not found"
        project_filter = f"AND e.project_id = {result['id']}"
    else:
        project_filter = ""
    
    summary = []
    summary.append("=== Daily Standup Summary ===\n")
    
    # Yesterday's events
    cur.execute(f"""
        SELECT p.name, e.event_type, e.description, e.timestamp
        FROM events e
        JOIN projects p ON e.project_id = p.id
        WHERE e.timestamp >= NOW() - INTERVAL '24 hours'
        {project_filter}
        ORDER BY e.timestamp DESC
    """)
    yesterday = cur.fetchall()
    
    if yesterday:
        summary.append("📅 What happened in the last 24 hours:")
        for event in yesterday:
            ts = event['timestamp'].strftime('%H:%M')
            summary.append(f"  [{ts}] {event['name']}: {event['description']}")
    else:
        summary.append("📅 No activity in the last 24 hours")
    
    summary.append("")
    
    # Open blockers
    cur.execute(f"""
        SELECT p.name, b.blocker_text, b.severity, b.created_at
        FROM blockers b
        JOIN projects p ON b.project_id = p.id
        WHERE b.status = 'open'
        {project_filter}
        ORDER BY b.severity DESC
    """)
    blockers = cur.fetchall()
    
    if blockers:
        summary.append("🚫 Current blockers:")
        for blocker in blockers:
            age = (datetime.now() - blocker['created_at'].replace(tzinfo=None)).days
            summary.append(f"  [{blocker['severity']}] {blocker['name']}: {blocker['blocker_text']} (blocked for {age} days)")
    else:
        summary.append("✅ No open blockers")
    
    cur.close()
    conn.close()
    
    return "\n".join(summary)

if __name__ == "__main__":
    # CLI interface
    if len(sys.argv) < 2:
        print("Usage: python project_state_manager.py <command> [args...]")
        print("Commands:")
        print("  progress <project> <description> [context]")
        print("  blocker <project> <description> [severity]")
        print("  resolve <blocker_id> [notes]")
        print("  decision <project> <decision> [reasoning]")
        print("  status <project>")
        print("  blockers")
        print("  standup [project]")
        print("  search <query>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "progress":
        project = sys.argv[2]
        description = sys.argv[3]
        context = sys.argv[4] if len(sys.argv) > 4 else None
        event_id = log_progress(project, description, context)
        print(f"✅ Logged progress event #{event_id}")
    
    elif command == "blocker":
        project = sys.argv[2]
        description = sys.argv[3]
        severity = sys.argv[4] if len(sys.argv) > 4 else 'medium'
        blocker_id = log_blocker(project, description, severity)
        print(f"🚫 Logged blocker #{blocker_id}")
    
    elif command == "resolve":
        blocker_id = int(sys.argv[2])
        notes = sys.argv[3] if len(sys.argv) > 3 else None
        if resolve_blocker(blocker_id, notes):
            print(f"✅ Resolved blocker #{blocker_id}")
    
    elif command == "decision":
        project = sys.argv[2]
        decision = sys.argv[3]
        reasoning = sys.argv[4] if len(sys.argv) > 4 else None
        decision_id = log_decision(project, decision, reasoning)
        print(f"📝 Logged decision #{decision_id}")
    
    elif command == "status":
        project = sys.argv[2]
        status = get_project_status(project)
        print(json.dumps(status, indent=2, default=str))
    
    elif command == "blockers":
        blockers = get_all_blockers()
        print(json.dumps(blockers, indent=2, default=str))
    
    elif command == "standup":
        project = sys.argv[2] if len(sys.argv) > 2 else None
        print(daily_standup_summary(project))
    
    elif command == "search":
        query = sys.argv[2]
        results = search_decisions(query)
        print(json.dumps(results, indent=2, default=str))
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
