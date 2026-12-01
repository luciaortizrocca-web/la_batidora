"""
Database management for Metagenomics Paper Radar.
Handles papers, user status (inbox, read, tweeted, dismissed, starred), and feedback history.
"""

import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Any

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "radar.sqlite")


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH):
    """Initializes the database schema."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        
        # Papers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id TEXT PRIMARY KEY,               -- DOI or unique identifier (e.g., biorxiv:10.1101/...)
                doi TEXT,
                title TEXT NOT NULL,
                abstract TEXT,
                authors TEXT,                      -- Comma-separated or JSON list
                journal TEXT,                      -- e.g., 'bioRxiv', 'Microbiome', 'Nature Methods'
                published_date TEXT,
                url TEXT,
                source TEXT,                       -- 'biorxiv', 'pubmed', 'arxiv', 'zotero'
                category TEXT,                     -- Primary category ID
                secondary_categories TEXT,         -- JSON array of other matched categories
                score REAL DEFAULT 0.0,            -- Computed relevance score
                why_relevant TEXT,                 -- Curated/generated 1-line reason
                status TEXT DEFAULT 'inbox',       -- 'inbox', 'read', 'tweeted', 'dismissed', 'starred'
                tweet_draft TEXT,                  -- Auto-generated draft for X/Twitter
                metadata_json TEXT,                -- Extra raw metadata
                created_at TEXT,
                updated_at TEXT
            )
        """)
        
        # Feedback log for continuous learning
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paper_id TEXT NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                category TEXT,
                paper_title TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY(paper_id) REFERENCES papers(id)
            )
        """)
        
        # User preferences / profile overrides
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                key TEXT PRIMARY KEY,
                value_json TEXT,
                updated_at TEXT
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_status ON papers(status);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_category ON papers(category);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_score ON papers(score DESC);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_date ON papers(published_date DESC);")
        conn.commit()


def upsert_paper(paper: Dict[str, Any], db_path: str = DB_PATH) -> bool:
    """Inserts a new paper or updates score/metadata if it's still in inbox."""
    now = datetime.utcnow().isoformat()
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        
        existing = cursor.execute("SELECT status FROM papers WHERE id = ?", (paper["id"],)).fetchone()
        
        if existing:
            # Do NOT overwrite status if user has already acted on it
            cursor.execute("""
                UPDATE papers SET
                    score = ?,
                    why_relevant = COALESCE(why_relevant, ?),
                    tweet_draft = COALESCE(tweet_draft, ?),
                    category = COALESCE(category, ?),
                    updated_at = ?
                WHERE id = ?
            """, (
                paper.get("score", 0.0),
                paper.get("why_relevant"),
                paper.get("tweet_draft"),
                paper.get("category"),
                now,
                paper["id"]
            ))
            conn.commit()
            return False
        else:
            cursor.execute("""
                INSERT INTO papers (
                    id, doi, title, abstract, authors, journal, published_date,
                    url, source, category, secondary_categories, score,
                    why_relevant, status, tweet_draft, metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                paper["id"],
                paper.get("doi"),
                paper["title"],
                paper.get("abstract", ""),
                paper.get("authors", ""),
                paper.get("journal", ""),
                paper.get("published_date", now[:10]),
                paper.get("url", ""),
                paper.get("source", "unknown"),
                paper.get("category", "environmental_soil"),
                json.dumps(paper.get("secondary_categories", [])),
                paper.get("score", 0.0),
                paper.get("why_relevant", ""),
                paper.get("status", "inbox"),
                paper.get("tweet_draft", ""),
                json.dumps(paper.get("metadata", {})),
                now,
                now
            ))
            conn.commit()
            return True


def update_paper_status(paper_id: str, new_status: str, db_path: str = DB_PATH) -> bool:
    """Updates paper status ('inbox', 'read', 'tweeted', 'dismissed', 'starred') and logs feedback."""
    now = datetime.utcnow().isoformat()
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        row = cursor.execute("SELECT status, category, title FROM papers WHERE id = ?", (paper_id,)).fetchone()
        if not row:
            return False
        
        old_status = row["status"]
        category = row["category"]
        title = row["title"]
        
        cursor.execute("UPDATE papers SET status = ?, updated_at = ? WHERE id = ?", (new_status, now, paper_id))
        
        cursor.execute("""
            INSERT INTO feedback_log (paper_id, old_status, new_status, category, paper_title, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (paper_id, old_status, new_status, category, title, now))
        
        conn.commit()
        return True


def get_papers(
    status: Optional[str] = "inbox",
    category: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 12,
    db_path: str = DB_PATH
) -> Dict[str, Any]:
    """Retrieves paginated papers matching filters."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM papers WHERE 1=1"
        params = []
        
        if status and status != "all":
            query += " AND status = ?"
            params.append(status)
            
        if category and category != "all":
            query += " AND (category = ? OR secondary_categories LIKE ?)"
            params.extend([category, f"%{category}%"])
            
        if search and search.strip():
            tokens = [t for t in search.strip().lower().split() if t]
            for tok in tokens:
                term = f"%{tok}%"
                query += (
                    " AND (lower(title) LIKE ? OR lower(abstract) LIKE ? OR lower(authors) LIKE ?"
                    " OR lower(journal) LIKE ? OR lower(published_date) LIKE ? OR lower(doi) LIKE ?"
                    " OR lower(why_relevant) LIKE ?)"
                )
                params.extend([term, term, term, term, term, term, term])
            
        # Total count
        count_query = query.replace("SELECT *", "SELECT COUNT(*)", 1)
        total = cursor.execute(count_query, params).fetchone()[0]
        
        # Ordering: by score descending, then published_date descending
        query += " ORDER BY score DESC, published_date DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        rows = cursor.execute(query, params).fetchall()
        papers = []
        for r in rows:
            d = dict(r)
            try:
                d["secondary_categories"] = json.loads(d.get("secondary_categories") or "[]")
            except:
                d["secondary_categories"] = []
            papers.append(d)
            
        total_pages = max(1, (total + page_size - 1) // page_size)
        
        return {
            "papers": papers,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }


def get_stats(db_path: str = DB_PATH) -> Dict[str, Any]:
    """Returns overview statistics of the database."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        
        statuses = dict(cursor.execute("""
            SELECT status, COUNT(*) FROM papers GROUP BY status
        """).fetchall())
        
        categories = dict(cursor.execute("""
            SELECT category, COUNT(*) FROM papers WHERE status != 'dismissed' GROUP BY category
        """).fetchall())
        
        total = cursor.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        
        return {
            "total": total,
            "inbox": statuses.get("inbox", 0),
            "read": statuses.get("read", 0),
            "tweeted": statuses.get("tweeted", 0),
            "starred": statuses.get("starred", 0),
            "dismissed": statuses.get("dismissed", 0),
            "by_category": categories
        }


def get_setting(key: str, default=None, db_path: str = DB_PATH):
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT value_json FROM user_profile WHERE key = ?", (key,)).fetchone()
        if row and row["value_json"]:
            try:
                return json.loads(row["value_json"])
            except:
                return row["value_json"]
    return default


def set_setting(key: str, value: Any, db_path: str = DB_PATH):
    now = datetime.utcnow().isoformat()
    val_str = json.dumps(value) if not isinstance(value, str) else value
    with get_connection(db_path) as conn:
        conn.execute("""
            INSERT INTO user_profile (key, value_json, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json, updated_at = excluded.updated_at
        """, (key, val_str, now))
        conn.commit()
