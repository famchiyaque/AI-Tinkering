"""
GitHub Monitor Script for OpenClaw Project Management
Monitors GitHub repository for commits, PRs, issues, and comments
Logs events to database and triggers Notion sync + Discord notifications

Usage:
    python github_monitor.py

Environment variables required:
    DATABASE_URL - PostgreSQL connection string
    GITHUB_TOKEN - GitHub personal access token
    GITHUB_REPO_OWNER - Repository owner (e.g., 'yourorg')
    GITHUB_REPO_NAME - Repository name (e.g., 'yourrepo')
"""

import os
import sys
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from github import Github
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.expanduser('~/.openclaw/.env'))

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL')
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
GITHUB_REPO_OWNER = os.getenv('GITHUB_REPO_OWNER')
GITHUB_REPO_NAME = os.getenv('GITHUB_REPO_NAME')
POLL_INTERVAL = int(os.getenv('GITHUB_POLL_INTERVAL', '60'))  # seconds
PROJECT_NAME = os.getenv('PROJECT_NAME', 'Software Class Project')

# Validate configuration
if not all([DATABASE_URL, GITHUB_TOKEN, GITHUB_REPO_OWNER, GITHUB_REPO_NAME]):
    print("❌ Error: Missing required environment variables")
    print("Required: DATABASE_URL, GITHUB_TOKEN, GITHUB_REPO_OWNER, GITHUB_REPO_NAME")
    sys.exit(1)


class GitHubMonitor:
    def __init__(self):
        self.github = Github(GITHUB_TOKEN)
        self.repo = self.github.get_repo(f"{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}")
        self.project_id = None
        self.last_check = datetime.utcnow() - timedelta(hours=24)  # Start with last 24 hours
        
    def get_db_connection(self):
        """Get database connection"""
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    
    def get_or_create_project(self):
        """Get project ID from database or create if doesn't exist"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT id FROM projects WHERE name = %s", (PROJECT_NAME,))
        result = cur.fetchone()
        
        if result:
            project_id = result['id']
        else:
            cur.execute(
                """INSERT INTO projects (name, description, status, repository_url)
                   VALUES (%s, %s, 'active', %s) RETURNING id""",
                (PROJECT_NAME, 
                 f"Automated monitoring of {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}",
                 self.repo.html_url)
            )
            project_id = cur.fetchone()['id']
            conn.commit()
        
        cur.close()
        conn.close()
        return project_id
    
    def log_automation_start(self):
        """Log that monitoring started"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """INSERT INTO automation_logs 
               (automation_type, status, metadata)
               VALUES ('github_monitor', 'started', %s)
               RETURNING id""",
            (json.dumps({'repo': f"{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}"}),)
        )
        automation_log_id = cur.fetchone()['id']
        conn.commit()
        cur.close()
        conn.close()
        return automation_log_id
    
    def log_automation_complete(self, log_id: int, items_processed: int, duration_ms: int):
        """Log successful monitoring cycle completion"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            """UPDATE automation_logs 
               SET status = 'completed', items_processed = %s, duration_ms = %s
               WHERE id = %s""",
            (items_processed, duration_ms, log_id)
        )
        conn.commit()
        cur.close()
        conn.close()
    
    def event_exists(self, github_id: str) -> bool:
        """Check if event already logged (prevent duplicates)"""
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT github_event_exists(%s)", (github_id,))
        exists = cur.fetchone()['github_event_exists']
        
        cur.close()
        conn.close()
        return exists
    
    def log_github_event(self, event_type: str, event_data: Dict) -> Optional[int]:
        """Log GitHub event to database"""
        github_id = event_data.get('github_id')
        
        # Check for duplicates
        if github_id and self.event_exists(github_id):
            print(f"  ⏭️  Skipping duplicate: {event_type} {github_id}")
            return None
        
        conn = self.get_db_connection()
        cur = conn.cursor()
        
        try:
            cur.execute(
                """INSERT INTO github_events 
                   (project_id, event_type, github_id, author, author_github_username,
                    title, description, url, branch, pr_number, issue_number, status, metadata)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                   RETURNING id""",
                (
                    self.project_id,
                    event_type,
                    github_id,
                    event_data.get('author'),
                    event_data.get('author_username'),
                    event_data.get('title'),
                    event_data.get('description'),
                    event_data.get('url'),
                    event_data.get('branch'),
                    event_data.get('pr_number'),
                    event_data.get('issue_number'),
                    event_data.get('status'),
                    json.dumps(event_data.get('metadata', {}))
                )
            )
            event_id = cur.fetchone()['id']
            conn.commit()
            
            print(f"  ✅ Logged: {event_type} - {event_data.get('title', github_id)}")
            return event_id
            
        except Exception as e:
            conn.rollback()
            print(f"  ❌ Error logging event: {e}")
            return None
        finally:
            cur.close()
            conn.close()
    
    def process_commits(self):
        """Process new commits since last check"""
        print(f"\n🔍 Checking commits since {self.last_check.strftime('%Y-%m-%d %H:%M:%S')}...")
        
        commits = self.repo.get_commits(since=self.last_check)
        count = 0
        
        for commit in commits:
            if commit.commit.author.date <= self.last_check:
                continue
                
            event_data = {
                'github_id': f"commit_{commit.sha}",
                'author': commit.commit.author.name,
                'author_username': commit.author.login if commit.author else None,
                'title': commit.commit.message.split('\n')[0][:200],  # First line, max 200 chars
                'description': commit.commit.message,
                'url': commit.html_url,
                'branch': None,  # Commits don't have direct branch info in this API
                'metadata': {
                    'sha': commit.sha,
                    'files_changed': commit.stats.total,
                    'additions': commit.stats.additions,
                    'deletions': commit.stats.deletions,
                }
            }
            
            if self.log_github_event('push', event_data):
                count += 1
        
        print(f"  📝 Processed {count} new commits")
        return count
    
    def process_pull_requests(self):
        """Process new/updated PRs since last check"""
        print(f"\n🔍 Checking pull requests...")
        
        # Get all open PRs and recently closed PRs
        open_prs = self.repo.get_pulls(state='open', sort='updated', direction='desc')
        closed_prs = self.repo.get_pulls(state='closed', sort='updated', direction='desc')
        
        count = 0
        
        for pr in list(open_prs)[:20] + list(closed_prs)[:10]:  # Limit to recent
            if pr.updated_at <= self.last_check:
                continue
            
            status = 'merged' if pr.merged else ('open' if pr.state == 'open' else 'closed')
            
            event_data = {
                'github_id': f"pr_{pr.number}",
                'author': pr.user.name or pr.user.login,
                'author_username': pr.user.login,
                'title': pr.title,
                'description': pr.body or '',
                'url': pr.html_url,
                'branch': pr.head.ref,
                'pr_number': pr.number,
                'status': status,
                'metadata': {
                    'base_branch': pr.base.ref,
                    'head_branch': pr.head.ref,
                    'commits': pr.commits,
                    'changed_files': pr.changed_files,
                    'additions': pr.additions,
                    'deletions': pr.deletions,
                    'comments': pr.comments,
                    'review_comments': pr.review_comments,
                    'state': pr.state,
                    'merged': pr.merged,
                    'mergeable': pr.mergeable,
                    'reviewers': [r.login for r in pr.requested_reviewers] if pr.requested_reviewers else []
                }
            }
            
            if self.log_github_event('pull_request', event_data):
                count += 1
        
        print(f"  📝 Processed {count} PR updates")
        return count
    
    def process_issues(self):
        """Process new/updated issues since last check"""
        print(f"\n🔍 Checking issues...")
        
        issues = self.repo.get_issues(state='all', sort='updated', direction='desc', since=self.last_check)
        count = 0
        
        for issue in issues:
            # Skip pull requests (they appear in issues API too)
            if issue.pull_request:
                continue
                
            if issue.updated_at <= self.last_check:
                continue
            
            event_data = {
                'github_id': f"issue_{issue.number}",
                'author': issue.user.name or issue.user.login,
                'author_username': issue.user.login,
                'title': issue.title,
                'description': issue.body or '',
                'url': issue.html_url,
                'issue_number': issue.number,
                'status': issue.state,
                'metadata': {
                    'state': issue.state,
                    'comments': issue.comments,
                    'labels': [label.name for label in issue.labels],
                    'assignees': [a.login for a in issue.assignees] if issue.assignees else [],
                    'milestone': issue.milestone.title if issue.milestone else None
                }
            }
            
            if self.log_github_event('issue', event_data):
                count += 1
        
        print(f"  📝 Processed {count} issue updates")
        return count
    
    def process_releases(self):
        """Process new releases"""
        print(f"\n🔍 Checking releases...")
        
        releases = self.repo.get_releases()
        count = 0
        
        for release in releases:
            if release.created_at <= self.last_check:
                continue
            
            event_data = {
                'github_id': f"release_{release.id}",
                'author': release.author.name or release.author.login if release.author else 'Unknown',
                'author_username': release.author.login if release.author else None,
                'title': release.title or release.tag_name,
                'description': release.body or '',
                'url': release.html_url,
                'metadata': {
                    'tag_name': release.tag_name,
                    'draft': release.draft,
                    'prerelease': release.prerelease,
                    'created_at': release.created_at.isoformat(),
                    'published_at': release.published_at.isoformat() if release.published_at else None
                }
            }
            
            if self.log_github_event('release', event_data):
                count += 1
        
        print(f"  📝 Processed {count} new releases")
        return count
    
    def run_monitoring_cycle(self):
        """Run one complete monitoring cycle"""
        print(f"\n{'='*60}")
        print(f"🚀 GitHub Monitor - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Repository: {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}")
        print(f"{'='*60}")
        
        start_time = time.time()
        log_id = self.log_automation_start()
        
        total_events = 0
        
        try:
            # Process all event types
            total_events += self.process_commits()
            total_events += self.process_pull_requests()
            total_events += self.process_issues()
            total_events += self.process_releases()
            
            # Update last check time
            self.last_check = datetime.utcnow()
            
            duration_ms = int((time.time() - start_time) * 1000)
            self.log_automation_complete(log_id, total_events, duration_ms)
            
            print(f"\n✅ Monitoring cycle complete: {total_events} events processed in {duration_ms}ms")
            
        except Exception as e:
            print(f"\n❌ Error during monitoring cycle: {e}")
            import traceback
            traceback.print_exc()
    
    def run(self):
        """Main monitoring loop"""
        print(f"\n🎯 Starting GitHub Monitor")
        print(f"   Repository: {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}")
        print(f"   Project: {PROJECT_NAME}")
        print(f"   Poll interval: {POLL_INTERVAL} seconds")
        print(f"   Press Ctrl+C to stop\n")
        
        # Get project ID
        self.project_id = self.get_or_create_project()
        print(f"✅ Connected to project ID: {self.project_id}\n")
        
        # Run initial check
        self.run_monitoring_cycle()
        
        # Continuous monitoring
        while True:
            try:
                time.sleep(POLL_INTERVAL)
                self.run_monitoring_cycle()
            except KeyboardInterrupt:
                print("\n\n👋 Stopping GitHub monitor...")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                import traceback
                traceback.print_exc()
                print(f"\n⏳ Retrying in {POLL_INTERVAL} seconds...")
                time.sleep(POLL_INTERVAL)


def main():
    """Main entry point"""
    monitor = GitHubMonitor()
    monitor.run()


if __name__ == "__main__":
    main()
