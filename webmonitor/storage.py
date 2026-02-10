"""
Data storage and database management
"""

import sqlite3
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

class DataStorage:
    """SQLite database storage for WebMonitor"""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.db_path = data_dir / "database.db"
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    url TEXT NOT NULL,
                    schedule TEXT DEFAULT 'hourly',
                    enabled BOOLEAN DEFAULT 1,
                    selectors TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    site_id INTEGER,
                    url TEXT NOT NULL,
                    title TEXT,
                    content TEXT,
                    screenshot_path TEXT,
                    method TEXT DEFAULT 'browser',
                    raw_data TEXT,
                    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (site_id) REFERENCES sites (id)
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS classifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id INTEGER,
                    relevance_score REAL,
                    category TEXT,
                    key_points TEXT,
                    summary TEXT,
                    is_relevant BOOLEAN DEFAULT 0,
                    llm_used BOOLEAN DEFAULT 0,
                    classification_data TEXT,
                    classified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (content_id) REFERENCES content (id)
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS findings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_id INTEGER,
                    site_id INTEGER,
                    relevance_score REAL,
                    category TEXT,
                    summary TEXT,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (content_id) REFERENCES content (id),
                    FOREIGN KEY (site_id) REFERENCES sites (id)
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    site_id INTEGER,
                    status TEXT DEFAULT 'pending',
                    items_found INTEGER DEFAULT 0,
                    items_relevant INTEGER DEFAULT 0,
                    error_message TEXT,
                    scan_duration INTEGER,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (site_id) REFERENCES sites (id)
                )
            """)
            
            # Create indexes for better performance
            conn.execute("CREATE INDEX IF NOT EXISTS idx_content_site_id ON content (site_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_classifications_content_id ON classifications (content_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_findings_site_id ON findings (site_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_findings_created_at ON findings (created_at)")
    
    def save_site(self, site_config: Dict[str, Any]) -> Optional[int]:
        """Save or update site configuration"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO sites (name, url, schedule, enabled, selectors, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                site_config['name'],
                site_config['url'],
                site_config.get('schedule', 'hourly'),
                site_config.get('enabled', True),
                json.dumps(site_config.get('selectors', {})),
                datetime.now().isoformat()
            ))
            
            return cursor.lastrowid or None
    
    def get_sites(self, enabled_only: bool = True) -> List[Dict[str, Any]]:
        """Get all sites"""
        query = "SELECT * FROM sites"
        params = []
        
        if enabled_only:
            query += " WHERE enabled = 1"
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            sites = []
            for row in cursor.fetchall():
                site = dict(row)
                if site['selectors']:
                    site['selectors'] = json.loads(site['selectors'])
                sites.append(site)
            
            return sites
    
    def save_scraped_content(self, site_id: int, content_data: List[Dict[str, Any]]) -> List[int]:
        """Save scraped content to database"""
        content_ids = []
        
        with sqlite3.connect(self.db_path) as conn:
            for content in content_data:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO content (
                        site_id, url, title, content, screenshot_path, 
                        method, raw_data, scraped_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    site_id,
                    content.get('url'),
                    content.get('title'),
                    content.get('content'),
                    content.get('screenshot'),
                    content.get('method', 'browser'),
                    json.dumps(content),
                    content.get('timestamp', datetime.now().isoformat())
                ))
                
                content_ids.append(cursor.lastrowid)
        
        return content_ids
    
    def save_classification(self, content_id: int, classification_data: Dict[str, Any]) -> Optional[int]:
        """Save classification results"""
        classification = classification_data.get('classification', {})
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO classifications (
                    content_id, relevance_score, category, key_points,
                    summary, is_relevant, llm_used, classification_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                content_id,
                classification.get('relevance_score', 0.0),
                classification.get('category'),
                json.dumps(classification.get('key_points', [])),
                classification.get('summary'),
                classification.get('is_relevant', False),
                classification_data.get('llm_used', False),
                json.dumps(classification)
            ))
            
            return cursor.lastrowid or None
    
    def save_finding(self, content_id: int, site_id: int, classification_data: Dict[str, Any]):
        """Save relevant finding"""
        classification = classification_data.get('classification', {})
        
        if not classification.get('is_relevant', False):
            return  # Only save relevant findings
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO findings (
                    content_id, site_id, relevance_score, category,
                    summary, metadata
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                content_id,
                site_id,
                classification.get('relevance_score', 0.0),
                classification.get('category'),
                classification.get('summary'),
                json.dumps(classification_data)
            ))
    
    def get_findings(self, 
                    site_id: Optional[int] = None,
                    since_hours: Optional[int] = None,
                    limit: Optional[int] = 100) -> List[Dict[str, Any]]:
        """Get findings with filtering options"""
        query = """
            SELECT 
                f.*,
                s.name as site_name,
                s.url as site_url,
                c.title,
                c.url as content_url
            FROM findings f
            JOIN sites s ON f.site_id = s.id
            JOIN content c ON f.content_id = c.id
            WHERE 1=1
        """
        params = []
        
        if site_id:
            query += " AND f.site_id = ?"
            params.append(site_id)
        
        if since_hours:
            since_date = datetime.now() - timedelta(hours=since_hours)
            query += " AND f.created_at >= ?"
            params.append(since_date.isoformat())
        
        query += " ORDER BY f.created_at DESC"
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            findings = []
            for row in cursor.fetchall():
                finding = dict(row)
                if finding['metadata']:
                    finding['metadata'] = json.loads(finding['metadata'])
                findings.append(finding)
            
            return findings
    
    def start_scan(self, site_id: int) -> Optional[int]:
        """Start a new scan record"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO scans (site_id, status, started_at)
                VALUES (?, 'running', ?)
            """, (site_id, datetime.now().isoformat()))
            
            return cursor.lastrowid or None
    
    def complete_scan(self, scan_id: int, status: str, items_found: int, items_relevant: int, 
                    error_message: Optional[str] = None):
        """Complete a scan record"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE scans SET 
                    status = ?, 
                    items_found = ?, 
                    items_relevant = ?,
                    error_message = ?,
                    completed_at = ?
                WHERE id = ?
            """, (
                status, items_found, items_relevant, error_message,
                datetime.now().isoformat(), scan_id
            ))
    
    def export_findings_to_csv(self, findings: List[Dict[str, Any]], output_path: Path):
        """Export findings to CSV file"""
        if not findings:
            return
        
        # Flatten findings for CSV
        flat_findings = []
        for finding in findings:
            flat_finding = {
                'created_at': finding['created_at'],
                'site_name': finding['site_name'],
                'relevance_score': finding['relevance_score'],
                'category': finding['category'],
                'summary': finding['summary'],
                'title': finding['title'],
                'url': finding['content_url']
            }
            flat_findings.append(flat_finding)
        
        df = pd.DataFrame(flat_findings)
        df.to_csv(output_path, index=False)
    
    def export_findings_to_json(self, findings: List[Dict[str, Any]], output_path: Path):
        """Export findings to JSON file"""
        export_data = {
            'report_id': f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'generated_at': datetime.now().isoformat(),
            'total_findings': len(findings),
            'findings': findings
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total sites
            cursor.execute("SELECT COUNT(*) FROM sites WHERE enabled = 1")
            total_sites = cursor.fetchone()[0]
            
            # Total findings
            cursor.execute("SELECT COUNT(*) FROM findings")
            total_findings = cursor.fetchone()[0]
            
            # Recent findings (last 24h)
            since_date = datetime.now() - timedelta(hours=24)
            cursor.execute("SELECT COUNT(*) FROM findings WHERE created_at >= ?", (since_date.isoformat(),))
            recent_findings = cursor.fetchone()[0]
            
            # Last scan
            cursor.execute("""
                SELECT s.started_at, s.status, st.name 
                FROM scans s 
                JOIN sites st ON s.site_id = st.id 
                ORDER BY s.started_at DESC 
                LIMIT 1
            """)
            last_scan = cursor.fetchone()
            
            return {
                'total_sites': total_sites,
                'total_findings': total_findings,
                'recent_findings_24h': recent_findings,
                'last_scan': {
                    'started_at': last_scan[0] if last_scan else None,
                    'status': last_scan[1] if last_scan else None,
                    'site_name': last_scan[2] if last_scan else None
                }
            }