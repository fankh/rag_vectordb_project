"""Separate SQLite database for application data (contexts, prompts, logs)"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from contextlib import contextmanager
import json


class AppDatabase:
    """Separate SQLite database for storing contexts, prompts, and query history"""

    def __init__(self, db_path: str = "./sqlite/data.sqlite3"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _initialize_database(self):
        """Create tables if they don't exist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Contexts table - for conversation/session contexts
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS contexts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    context TEXT NOT NULL,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Prompts table - for LLM prompt/response pairs
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt TEXT NOT NULL,
                    response TEXT,
                    model TEXT,
                    tokens_used INTEGER,
                    duration_ms INTEGER,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Query history table - for RAG query logging
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS query_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    collection_name TEXT NOT NULL,
                    query TEXT NOT NULL,
                    k INTEGER,
                    results_count INTEGER,
                    duration_ms INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # User sessions table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    user_id TEXT,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Collections table - for RAG collection metadata
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS collections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    embedding_type TEXT NOT NULL,
                    store_type TEXT DEFAULT 'chroma',
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Prompt templates table - for manager-defined default prompts per collection
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS prompt_templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    collection_name TEXT UNIQUE NOT NULL,
                    template_text TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_by TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Create indexes for better performance
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_contexts_session ON contexts(session_id)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_contexts_created ON contexts(created_at)"
            )
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_prompts_created ON prompts(created_at)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_prompts_model ON prompts(model)")
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_query_collection ON query_history(collection_name)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_query_created ON query_history(created_at)"
            )
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_id ON sessions(session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_collections_name ON collections(name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_templates_collection ON prompt_templates(collection_name)")

            conn.commit()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    # === Session Management ===

    def create_session(
        self, session_id: str, user_id: Optional[str] = None, metadata: Optional[Dict] = None
    ) -> int:
        """Create a new session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO sessions (session_id, user_id, metadata)
                VALUES (?, ?, ?)
            """,
                (session_id, user_id, json.dumps(metadata) if metadata else None),
            )
            conn.commit()
            return cursor.lastrowid

    def update_session_activity(self, session_id: str):
        """Update last activity timestamp for a session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE sessions
                SET last_activity = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """,
                (session_id,),
            )
            conn.commit()

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    # === Context Management ===

    def save_context(self, session_id: str, context: str, metadata: Optional[Dict] = None) -> int:
        """Save a context to the database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO contexts (session_id, context, metadata)
                VALUES (?, ?, ?)
            """,
                (session_id, context, json.dumps(metadata) if metadata else None),
            )
            conn.commit()
            return cursor.lastrowid

    def get_contexts(self, session_id: str, limit: int = 10) -> List[Dict]:
        """Get contexts for a session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM contexts
                WHERE session_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """,
                (session_id, limit),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_all_contexts(self, limit: int = 100) -> List[Dict]:
        """Get all contexts"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM contexts
                ORDER BY created_at DESC
                LIMIT ?
            """,
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def delete_old_contexts(self, days: int = 30) -> int:
        """Delete contexts older than specified days"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                DELETE FROM contexts
                WHERE created_at < datetime('now', '-' || ? || ' days')
            """,
                (days,),
            )
            conn.commit()
            return cursor.rowcount

    # === Prompt Management ===

    def save_prompt(
        self,
        prompt: str,
        response: Optional[str] = None,
        model: Optional[str] = None,
        tokens_used: Optional[int] = None,
        duration_ms: Optional[int] = None,
        metadata: Optional[Dict] = None,
    ) -> int:
        """Save a prompt/response pair"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO prompts (prompt, response, model, tokens_used, duration_ms, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    prompt,
                    response,
                    model,
                    tokens_used,
                    duration_ms,
                    json.dumps(metadata) if metadata else None,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def get_recent_prompts(self, limit: int = 100) -> List[Dict]:
        """Get recent prompts"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM prompts
                ORDER BY created_at DESC
                LIMIT ?
            """,
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_prompts_by_model(self, model: str, limit: int = 100) -> List[Dict]:
        """Get prompts for a specific model"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM prompts
                WHERE model = ?
                ORDER BY created_at DESC
                LIMIT ?
            """,
                (model, limit),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_prompt_stats(self) -> Dict[str, Any]:
        """Get prompt statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Total prompts
            cursor.execute("SELECT COUNT(*) as total FROM prompts")
            total = cursor.fetchone()["total"]

            # By model
            cursor.execute(
                """
                SELECT model, COUNT(*) as count, AVG(tokens_used) as avg_tokens
                FROM prompts
                WHERE model IS NOT NULL
                GROUP BY model
            """
            )
            by_model = [dict(row) for row in cursor.fetchall()]

            # Total tokens
            cursor.execute("SELECT SUM(tokens_used) as total FROM prompts")
            total_tokens = cursor.fetchone()["total"] or 0

            # Average duration
            cursor.execute(
                "SELECT AVG(duration_ms) as avg FROM prompts WHERE duration_ms IS NOT NULL"
            )
            avg_duration = cursor.fetchone()["avg"] or 0

            return {
                "total_prompts": total,
                "total_tokens_used": total_tokens,
                "average_duration_ms": round(avg_duration, 2),
                "by_model": by_model,
            }

    # === Query History ===

    def log_query(
        self,
        collection_name: str,
        query: str,
        k: Optional[int] = None,
        results_count: Optional[int] = None,
        duration_ms: Optional[int] = None,
    ) -> int:
        """Log a query to history"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO query_history (collection_name, query, k, results_count, duration_ms)
                VALUES (?, ?, ?, ?, ?)
            """,
                (collection_name, query, k, results_count, duration_ms),
            )
            conn.commit()
            return cursor.lastrowid

    def get_query_history(
        self, collection_name: Optional[str] = None, limit: int = 100
    ) -> List[Dict]:
        """Get query history"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if collection_name:
                cursor.execute(
                    """
                    SELECT * FROM query_history
                    WHERE collection_name = ?
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (collection_name, limit),
                )
            else:
                cursor.execute(
                    """
                    SELECT * FROM query_history
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (limit,),
                )
            return [dict(row) for row in cursor.fetchall()]

    def get_query_stats(self) -> Dict[str, Any]:
        """Get query statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Total queries
            cursor.execute("SELECT COUNT(*) as total FROM query_history")
            total = cursor.fetchone()["total"]

            # Queries by collection
            cursor.execute(
                """
                SELECT collection_name, COUNT(*) as count, AVG(duration_ms) as avg_duration
                FROM query_history
                GROUP BY collection_name
            """
            )
            by_collection = [dict(row) for row in cursor.fetchall()]

            # Average k value
            cursor.execute("SELECT AVG(k) as avg FROM query_history WHERE k IS NOT NULL")
            avg_k = cursor.fetchone()["avg"] or 0

            return {
                "total_queries": total,
                "average_k": round(avg_k, 2),
                "by_collection": by_collection,
            }

    # === Collection Management ===

    def create_collection(
        self,
        name: str,
        embedding_type: str = "huggingface",
        store_type: str = "chroma",
        metadata: Optional[Dict] = None,
    ) -> int:
        """Create a new collection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO collections (name, embedding_type, store_type, metadata)
                VALUES (?, ?, ?, ?)
            """,
                (name, embedding_type, store_type, json.dumps(metadata) if metadata else None),
            )
            conn.commit()
            return cursor.lastrowid

    def get_collection(self, name: str) -> Optional[Dict]:
        """Get collection by name"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM collections WHERE name = ?", (name,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_collections(self) -> List[Dict]:
        """List all collections"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM collections ORDER BY created_at DESC")
            return [dict(row) for row in cursor.fetchall()]

    def update_collection(self, name: str, metadata: Optional[Dict] = None):
        """Update collection metadata"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE collections
                SET metadata = ?, updated_at = CURRENT_TIMESTAMP
                WHERE name = ?
            """,
                (json.dumps(metadata) if metadata else None, name),
            )
            conn.commit()

    def delete_collection(self, name: str) -> bool:
        """Delete a collection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM collections WHERE name = ?", (name,))
            conn.commit()
            return cursor.rowcount > 0

    # === Prompt Template Management ===

    def set_collection_template(
        self,
        collection_name: str,
        template_text: str,
        created_by: Optional[str] = None
    ) -> int:
        """Set or update prompt template for a collection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Check if template already exists
            cursor.execute(
                "SELECT id FROM prompt_templates WHERE collection_name = ?",
                (collection_name,)
            )
            existing = cursor.fetchone()

            if existing:
                # Update existing template
                cursor.execute(
                    """
                    UPDATE prompt_templates
                    SET template_text = ?, updated_at = CURRENT_TIMESTAMP, created_by = ?
                    WHERE collection_name = ?
                """,
                    (template_text, created_by, collection_name),
                )
                conn.commit()
                return existing["id"]
            else:
                # Insert new template
                cursor.execute(
                    """
                    INSERT INTO prompt_templates (collection_name, template_text, created_by)
                    VALUES (?, ?, ?)
                """,
                    (collection_name, template_text, created_by),
                )
                conn.commit()
                return cursor.lastrowid

    def get_collection_template(self, collection_name: str) -> Optional[Dict]:
        """Get active prompt template for a collection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM prompt_templates
                WHERE collection_name = ? AND is_active = 1
            """,
                (collection_name,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_all_templates(self) -> List[Dict]:
        """List all prompt templates"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM prompt_templates
                ORDER BY created_at DESC
            """
            )
            return [dict(row) for row in cursor.fetchall()]

    def delete_collection_template(self, collection_name: str) -> bool:
        """Delete prompt template for a collection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM prompt_templates WHERE collection_name = ?",
                (collection_name,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def toggle_template_status(self, collection_name: str, is_active: bool) -> bool:
        """Enable or disable a prompt template"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE prompt_templates
                SET is_active = ?, updated_at = CURRENT_TIMESTAMP
                WHERE collection_name = ?
            """,
                (1 if is_active else 0, collection_name),
            )
            conn.commit()
            return cursor.rowcount > 0

    # === Utility Methods ===

    def get_database_size(self) -> Dict[str, Any]:
        """Get database file size and record counts"""
        if not self.db_path.exists():
            return {"exists": False}

        size_bytes = self.db_path.stat().st_size
        size_mb = size_bytes / (1024 * 1024)

        with self.get_connection() as conn:
            cursor = conn.cursor()

            counts = {}
            for table in ["contexts", "prompts", "query_history", "sessions", "collections", "prompt_templates"]:
                cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                counts[table] = cursor.fetchone()["count"]

        return {
            "exists": True,
            "path": str(self.db_path),
            "size_bytes": size_bytes,
            "size_mb": round(size_mb, 2),
            "counts": counts,
        }

    def vacuum(self):
        """Optimize database (reclaim space)"""
        with self.get_connection() as conn:
            conn.execute("VACUUM")

    def clear_old_data(self, days: int = 30):
        """Clear data older than specified days"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Clear old contexts
            cursor.execute(
                """
                DELETE FROM contexts
                WHERE created_at < datetime('now', '-' || ? || ' days')
            """,
                (days,),
            )
            contexts_deleted = cursor.rowcount

            # Clear old prompts
            cursor.execute(
                """
                DELETE FROM prompts
                WHERE created_at < datetime('now', '-' || ? || ' days')
            """,
                (days,),
            )
            prompts_deleted = cursor.rowcount

            # Clear old query history
            cursor.execute(
                """
                DELETE FROM query_history
                WHERE created_at < datetime('now', '-' || ? || ' days')
            """,
                (days,),
            )
            queries_deleted = cursor.rowcount

            conn.commit()

            return {
                "contexts_deleted": contexts_deleted,
                "prompts_deleted": prompts_deleted,
                "queries_deleted": queries_deleted,
            }
