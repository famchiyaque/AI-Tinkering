"""
Notion Sync Script for OpenClaw Project Management
Syncs database events to Notion Kanban boards
Creates and updates cards automatically

Usage:
    python notion_sync.py

Environment variables required:
    DATABASE_URL - PostgreSQL connection string
    NOTION_TOKEN - Notion integration token
    NOTION_DATABASE_ID - Notion database ID (Kanban board)
"""

import os
import sys
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from notion_client import Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.expanduser('~/.openclaw/.env'))

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL')
NOTION_TOKEN = os.getenv('NOTION_TOKEN')
NOTION_DATABASE_ID = os.getenv('NOTION_DATABASE_ID')
SYNC_INTERVAL = int(os.getenv('NOTION_SYNC_INTERVAL', '30'))  # seconds
PROJECT_NAME = os.getenv('PROJECT_NAME', 'Software Class Project')

# Validate configuration
if not all([DATABASE_URL, NOTION_TOKEN, NOTION_DATABASE_ID]):
    print("❌ Error: Missing required environment variables")
    print("Required: DATABASE_URL, NOTION_TOKEN, NOTION_DATABASE_ID")
    sys.exit(1)


class NotionSync:
    def __init__(self):
        self.notion = Client(auth=NOTION_TOKEN)
        self.database_id = NOTION_DATABASE_ID
        self.project_id = None
        
        # Verify Notion connection
        try:
            db = self.notion.databases.retrieve(database_id=self.database_id)
            print(f"✅ Connected to Notion database: {db['title'][0]['plain_text']}")
        except Exception as e:
            print(f"❌ Failed to connect to Notion: {e}")
            sys.exit(1)
    
    def get_db_connection(self):
        """Get database connection"""
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    
    def get_project_id(self):
        """Get project ID from database"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT id FROM projects WHERE name = %s", (PROJECT_NAME,))
        result = cur.fetchone()
        
        if not result:
            print(f"❌ Project '{PROJECT_NAME}' not found in database")
            sys.exit(1)
        
        project_id = result['id']
        cur.close()
        conn.close()
        return project_id
    
    def log_sync(self, event_id: int, event_source: str, notion_page_id: str, 
                 sync_action: str, status: str = 'success', error: str = None):
        """Log sync operation to database"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """INSERT INTO notion_sync_log 
               (event_id, event_source, notion_page_id, notion_database_id,
                sync_action, sync_status, error_message)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (event_id, event_source, notion_page_id, self.database_id,
             sync_action, status, error)
        )
        conn.commit()
        cur.close()
        conn.close()
    
    def get_unsynced_github_events(self) -> List[Dict]:
        """Get GitHub events that haven't been synced to Notion"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """SELECT * FROM github_events 
               WHERE project_id = %s AND synced_to_notion = FALSE
               ORDER BY timestamp ASC
               LIMIT 50""",  # Process in batches
            (self.project_id,)
        )
        events = cur.fetchall()
        
        cur.close()
        conn.close()
        return [dict(e) for e in events]
    
    def get_unsynced_blockers(self) -> List[Dict]:
        """Get blockers that haven't been synced to Notion"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """SELECT b.* FROM blockers b
               WHERE b.project_id = %s
               AND NOT EXISTS (
                   SELECT 1 FROM notion_sync_log nsl
                   WHERE nsl.event_id = b.id 
                   AND nsl.event_source = 'blockers' 
                   AND nsl.sync_status = 'success'
               )
               ORDER BY b.created_at ASC
               LIMIT 20""",
            (self.project_id,)
        )
        blockers = cur.fetchall()
        
        cur.close()
        conn.close()
        return [dict(b) for b in blockers]
    
    def mark_github_event_synced(self, event_id: int, notion_page_id: str):
        """Mark GitHub event as synced"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """UPDATE github_events 
               SET synced_to_notion = TRUE, notion_page_id = %s
               WHERE id = %s""",
            (notion_page_id, event_id)
        )
        conn.commit()
        cur.close()
        conn.close()
    
    def determine_status(self, event_type: str, event_status: Optional[str]) -> str:
        """Determine Notion status based on event type and status"""
        status_map = {
            'push': 'In Progress',
            'pull_request': {
                'open': 'In Review',
                'merged': 'Done',
                'closed': 'Done'
            },
            'issue': {
                'open': 'To Do',
                'closed': 'Done'
            },
            'release': 'Done',
            'blocker': 'Blocked'
        }
        
        mapping = status_map.get(event_type)
        if isinstance(mapping, dict):
            return mapping.get(event_status, 'To Do')
        return mapping or 'To Do'
    
    def determine_priority(self, event_type: str, metadata: Dict) -> str:
        """Determine priority based on event type and metadata"""
        if event_type == 'blocker':
            severity = metadata.get('severity', 'medium')
            priority_map = {
                'critical': 'Critical',
                'high': 'High',
                'medium': 'Medium',
                'low': 'Low'
            }
            return priority_map.get(severity, 'Medium')
        elif event_type == 'pull_request':
            return 'High' if metadata.get('review_comments', 0) > 0 else 'Medium'
        elif event_type == 'issue':
            labels = metadata.get('labels', [])
            if 'bug' in labels or 'critical' in labels:
                return 'High'
            return 'Medium'
        return 'Medium'
    
    def create_notion_page(self, title: str, event_type: str, description: str,
                          url: Optional[str], status: str, priority: str,
                          author: Optional[str] = None, metadata: Dict = None) -> Optional[str]:
        """Create a new page in Notion database"""
        try:
            # Build properties
            properties = {
                "Name": {"title": [{"text": {"content": title[:2000]}}]},  # Notion title limit
                "Status": {"select": {"name": status}},
                "Priority": {"select": {"name": priority}},
                "Event Type": {"select": {"name": self.format_event_type(event_type)}},
            }
            
            # Add GitHub link if available
            if url:
                properties["GitHub Link"] = {"url": url}
            
            # Add description as page content
            children = []
            if description:
                # Split long descriptions into chunks (Notion has limits)
                desc_text = description[:2000]
                children.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": desc_text}}]
                    }
                })
            
            # Add metadata as callout
            if metadata:
                metadata_text = json.dumps(metadata, indent=2)[:2000]
                children.append({
                    "object": "block",
                    "type": "callout",
                    "callout": {
                        "rich_text": [{"type": "text", "text": {"content": f"Metadata:\n{metadata_text}"}}],
                        "icon": {"emoji": "📊"}
                    }
                })
            
            # Create page
            response = self.notion.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=children if children else None
            )
            
            return response['id']
            
        except Exception as e:
            print(f"  ❌ Error creating Notion page: {e}")
            return None
    
    def update_notion_page(self, page_id: str, status: str, description: Optional[str] = None) -> bool:
        """Update existing Notion page"""
        try:
            properties = {
                "Status": {"select": {"name": status}}
            }
            
            self.notion.pages.update(page_id=page_id, properties=properties)
            
            # Update content if provided
            if description:
                # This is more complex - would need to append blocks
                pass
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error updating Notion page: {e}")
            return False
    
    def format_event_type(self, event_type: str) -> str:
        """Format event type for Notion display"""
        type_map = {
            'push': 'Commit',
            'pull_request': 'PR',
            'issue': 'Issue',
            'release': 'Release',
            'blocker': 'Blocker',
            'decision': 'Decision'
        }
        return type_map.get(event_type, event_type.title())
    
    def sync_github_event(self, event: Dict) -> bool:
        """Sync a single GitHub event to Notion"""
        event_id = event['id']
        event_type = event['event_type']
        
        # Determine Notion properties
        status = self.determine_status(event_type, event.get('status'))
        priority = self.determine_priority(event_type, event.get('metadata') or {})
        
        # Create Notion page
        notion_page_id = self.create_notion_page(
            title=event['title'] or f"{event_type} by {event['author']}",
            event_type=event_type,
            description=event.get('description') or '',
            url=event.get('url'),
            status=status,
            priority=priority,
            author=event.get('author'),
            metadata=event.get('metadata')
        )
        
        if notion_page_id:
            # Mark as synced
            self.mark_github_event_synced(event_id, notion_page_id)
            self.log_sync(event_id, 'github_events', notion_page_id, 'created', 'success')
            print(f"  ✅ Synced: {event_type} - {event['title']}")
            return True
        else:
            self.log_sync(event_id, 'github_events', '', 'created', 'failed', 'Failed to create page')
            return False
    
    def sync_blocker(self, blocker: Dict) -> bool:
        """Sync a blocker to Notion"""
        blocker_id = blocker['id']
        
        # Create Notion page for blocker
        notion_page_id = self.create_notion_page(
            title=f"🚫 BLOCKER: {blocker['blocker_text'][:100]}",
            event_type='blocker',
            description=blocker['blocker_text'],
            url=None,
            status='Blocked',
            priority=self.determine_priority('blocker', {'severity': blocker['severity']}),
            metadata={
                'severity': blocker['severity'],
                'status': blocker['status'],
                'created_at': blocker['created_at'].isoformat() if blocker['created_at'] else None
            }
        )
        
        if notion_page_id:
            self.log_sync(blocker_id, 'blockers', notion_page_id, 'created', 'success')
            print(f"  ✅ Synced blocker: {blocker['blocker_text'][:50]}")
            return True
        else:
            self.log_sync(blocker_id, 'blockers', '', 'created', 'failed', 'Failed to create page')
            return False
    
    def run_sync_cycle(self):
        """Run one complete sync cycle"""
        print(f"\n{'='*60}")
        print(f"🔄 Notion Sync - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        total_synced = 0
        
        try:
            # Sync GitHub events
            print("\n📝 Syncing GitHub events...")
            github_events = self.get_unsynced_github_events()
            print(f"   Found {len(github_events)} unsynced events")
            
            for event in github_events:
                if self.sync_github_event(event):
                    total_synced += 1
                time.sleep(0.3)  # Rate limit: ~3 requests/second
            
            # Sync blockers
            print("\n🚫 Syncing blockers...")
            blockers = self.get_unsynced_blockers()
            print(f"   Found {len(blockers)} unsynced blockers")
            
            for blocker in blockers:
                if self.sync_blocker(blocker):
                    total_synced += 1
                time.sleep(0.3)  # Rate limit
            
            print(f"\n✅ Sync cycle complete: {total_synced} items synced to Notion")
            
        except Exception as e:
            print(f"\n❌ Error during sync cycle: {e}")
            import traceback
            traceback.print_exc()
        
        return total_synced
    
    def run(self):
        """Main sync loop"""
        print(f"\n🎯 Starting Notion Sync")
        print(f"   Database: {self.database_id}")
        print(f"   Project: {PROJECT_NAME}")
        print(f"   Sync interval: {SYNC_INTERVAL} seconds")
        print(f"   Press Ctrl+C to stop\n")
        
        # Get project ID
        self.project_id = self.get_project_id()
        print(f"✅ Connected to project ID: {self.project_id}\n")
        
        # Run initial sync
        self.run_sync_cycle()
        
        # Continuous syncing
        while True:
            try:
                time.sleep(SYNC_INTERVAL)
                self.run_sync_cycle()
            except KeyboardInterrupt:
                print("\n\n👋 Stopping Notion sync...")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                import traceback
                traceback.print_exc()
                print(f"\n⏳ Retrying in {SYNC_INTERVAL} seconds...")
                time.sleep(SYNC_INTERVAL)


def main():
    """Main entry point"""
    sync = NotionSync()
    sync.run()


if __name__ == "__main__":
    main()
