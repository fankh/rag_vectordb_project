"""Helper utilities for accessing ChromaDB's SQLite database directly"""

import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb


class ChromaDBHelper:
    """Helper class for direct access to ChromaDB's SQLite database"""

    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = Path(persist_directory)
        self.db_path = self.persist_directory / "chroma.sqlite3"
        self.client = chromadb.PersistentClient(path=str(persist_directory))

    def get_sqlite_connection(self) -> sqlite3.Connection:
        """Get a direct SQLite connection to ChromaDB's database"""
        if not self.db_path.exists():
            raise FileNotFoundError(f"ChromaDB database not found at {self.db_path}")
        return sqlite3.connect(str(self.db_path))

    def list_tables(self) -> List[str]:
        """List all tables in ChromaDB's SQLite database"""
        conn = self.get_sqlite_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        return tables

    def get_collections_from_db(self) -> List[Dict[str, Any]]:
        """Get all collections from the SQLite database"""
        conn = self.get_sqlite_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM collections;")
        collections = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return collections

    def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        """Get statistics for a specific collection"""
        try:
            collection = self.client.get_collection(name=collection_name)
            count = collection.count()

            # Get sample document to check metadata structure
            sample = collection.get(limit=1, include=["documents", "metadatas"])

            return {
                "name": collection_name,
                "count": count,
                "has_documents": count > 0,
                "sample_metadata": sample.get("metadatas", [None])[0] if count > 0 else None
            }
        except Exception as e:
            return {"name": collection_name, "error": str(e)}

    def list_all_collections(self) -> List[str]:
        """List all collection names using ChromaDB client"""
        collections = self.client.list_collections()
        return [col.name for col in collections]

    def get_all_documents_from_collection(
        self,
        collection_name: str,
        include_embeddings: bool = False
    ) -> Dict[str, Any]:
        """Get all documents from a collection"""
        collection = self.client.get_collection(name=collection_name)

        include_list = ["documents", "metadatas"]
        if include_embeddings:
            include_list.append("embeddings")

        return collection.get(include=include_list)

    def query_collection_by_metadata(
        self,
        collection_name: str,
        metadata_filter: Dict[str, Any],
        limit: int = 10
    ) -> Dict[str, Any]:
        """Query collection by metadata filter"""
        collection = self.client.get_collection(name=collection_name)

        return collection.get(
            where=metadata_filter,
            limit=limit,
            include=["documents", "metadatas"]
        )

    def execute_raw_sql(self, query: str) -> List[Dict[str, Any]]:
        """Execute raw SQL query on ChromaDB's SQLite database

        Warning: Use with caution! This bypasses ChromaDB's API.
        """
        conn = self.get_sqlite_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(query)
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_database_size(self) -> Dict[str, Any]:
        """Get ChromaDB database file size and statistics"""
        if not self.db_path.exists():
            return {"error": "Database file not found"}

        file_size = self.db_path.stat().st_size
        file_size_mb = file_size / (1024 * 1024)

        conn = self.get_sqlite_connection()
        cursor = conn.cursor()

        # Get table sizes
        cursor.execute("""
            SELECT name,
                   (SELECT COUNT(*) FROM pragma_table_info(name)) as column_count
            FROM sqlite_master
            WHERE type='table';
        """)
        table_info = cursor.fetchall()
        conn.close()

        return {
            "file_path": str(self.db_path),
            "size_bytes": file_size,
            "size_mb": round(file_size_mb, 2),
            "tables": table_info
        }

    def backup_database(self, backup_path: str) -> bool:
        """Backup ChromaDB's SQLite database"""
        import shutil

        try:
            backup_file = Path(backup_path)
            backup_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.db_path, backup_file)
            return True
        except Exception as e:
            print(f"Backup failed: {e}")
            return False


# Example usage functions
def example_direct_access():
    """Example: Direct SQLite access"""
    helper = ChromaDBHelper()

    # List all tables
    tables = helper.list_tables()
    print("Tables in ChromaDB:", tables)

    # Get collections
    collections = helper.get_collections_from_db()
    print("Collections:", collections)

    # Get database stats
    stats = helper.get_database_size()
    print("Database stats:", stats)


def example_chromadb_client_access():
    """Example: Using ChromaDB client"""
    helper = ChromaDBHelper()

    # List collections
    collections = helper.list_all_collections()
    print("Collections:", collections)

    # Get collection stats
    if collections:
        stats = helper.get_collection_stats(collections[0])
        print(f"Stats for {collections[0]}:", stats)

        # Get documents
        docs = helper.get_all_documents_from_collection(collections[0])
        print(f"Documents: {len(docs.get('documents', []))}")


if __name__ == "__main__":
    print("=== Direct SQLite Access ===")
    example_direct_access()

    print("\n=== ChromaDB Client Access ===")
    example_chromadb_client_access()
