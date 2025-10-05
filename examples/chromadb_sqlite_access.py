"""Examples of accessing ChromaDB's SQLite database directly"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.chromadb_helper import ChromaDBHelper


def example_1_list_tables():
    """Example 1: List all tables in ChromaDB's SQLite database"""
    print("=" * 60)
    print("Example 1: List Tables")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")
    tables = helper.list_tables()

    print(f"Found {len(tables)} tables:")
    for table in tables:
        print(f"  - {table}")


def example_2_get_collections():
    """Example 2: Get all collections from database"""
    print("\n" + "=" * 60)
    print("Example 2: Get Collections")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")

    # Method 1: From SQLite directly
    collections_db = helper.get_collections_from_db()
    print(f"\nFrom SQLite ({len(collections_db)} collections):")
    for col in collections_db:
        print(f"  - {col}")

    # Method 2: Using ChromaDB client
    collections_client = helper.list_all_collections()
    print(f"\nUsing ChromaDB Client ({len(collections_client)} collections):")
    for col in collections_client:
        print(f"  - {col}")


def example_3_collection_stats():
    """Example 3: Get collection statistics"""
    print("\n" + "=" * 60)
    print("Example 3: Collection Statistics")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")
    collections = helper.list_all_collections()

    if not collections:
        print("No collections found!")
        return

    for collection_name in collections:
        stats = helper.get_collection_stats(collection_name)
        print(f"\nCollection: {collection_name}")
        print(f"  Document count: {stats.get('count', 'N/A')}")
        print(f"  Has documents: {stats.get('has_documents', False)}")
        if stats.get('sample_metadata'):
            print(f"  Sample metadata: {stats['sample_metadata']}")


def example_4_query_documents():
    """Example 4: Query documents from collection"""
    print("\n" + "=" * 60)
    print("Example 4: Query Documents")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")
    collections = helper.list_all_collections()

    if not collections:
        print("No collections found!")
        return

    # Get documents from first collection
    collection_name = collections[0]
    print(f"\nQuerying collection: {collection_name}")

    docs = helper.get_all_documents_from_collection(
        collection_name,
        include_embeddings=False
    )

    print(f"\nTotal documents: {len(docs.get('documents', []))}")

    # Show first 3 documents
    for i, (doc, metadata) in enumerate(
        zip(docs.get('documents', [])[:3], docs.get('metadatas', [])[:3])
    ):
        print(f"\nDocument {i + 1}:")
        print(f"  Content: {doc[:100]}...")
        print(f"  Metadata: {metadata}")


def example_5_metadata_filter():
    """Example 5: Query by metadata filter"""
    print("\n" + "=" * 60)
    print("Example 5: Query by Metadata Filter")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")
    collections = helper.list_all_collections()

    if not collections:
        print("No collections found!")
        return

    collection_name = collections[0]

    # Example: Filter by metadata (adjust according to your data)
    # metadata_filter = {"source": "docs"}
    # results = helper.query_collection_by_metadata(
    #     collection_name,
    #     metadata_filter,
    #     limit=5
    # )
    # print(f"Found {len(results.get('documents', []))} documents matching filter")

    print(f"\nCollection: {collection_name}")
    print("Note: Uncomment and adjust metadata filter according to your data structure")


def example_6_raw_sql():
    """Example 6: Execute raw SQL queries"""
    print("\n" + "=" * 60)
    print("Example 6: Raw SQL Queries")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")

    # Query 1: Get collections with their IDs
    query = "SELECT id, name, topic FROM collections;"
    results = helper.execute_raw_sql(query)

    print("\nCollections (from raw SQL):")
    for row in results:
        print(f"  ID: {row.get('id')}, Name: {row.get('name')}")

    # Query 2: Get database info
    query = "PRAGMA table_info(collections);"
    schema = helper.execute_raw_sql(query)

    print("\nCollections table schema:")
    for col in schema:
        print(f"  - {col.get('name')} ({col.get('type')})")


def example_7_database_info():
    """Example 7: Get database file information"""
    print("\n" + "=" * 60)
    print("Example 7: Database Information")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")
    info = helper.get_database_size()

    print(f"\nDatabase file: {info.get('file_path')}")
    print(f"Size: {info.get('size_mb')} MB ({info.get('size_bytes')} bytes)")
    print(f"\nTables:")
    for table_name, col_count in info.get('tables', []):
        print(f"  - {table_name} ({col_count} columns)")


def example_8_backup():
    """Example 8: Backup ChromaDB database"""
    print("\n" + "=" * 60)
    print("Example 8: Backup Database")
    print("=" * 60)

    helper = ChromaDBHelper(persist_directory="./chroma_db")

    backup_path = "./backups/chroma_backup.sqlite3"
    success = helper.backup_database(backup_path)

    if success:
        print(f"\n✓ Database backed up to: {backup_path}")
    else:
        print("\n✗ Backup failed!")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("ChromaDB SQLite Access Examples")
    print("=" * 60)

    try:
        example_1_list_tables()
        example_2_get_collections()
        example_3_collection_stats()
        example_4_query_documents()
        example_5_metadata_filter()
        example_6_raw_sql()
        example_7_database_info()
        example_8_backup()

        print("\n" + "=" * 60)
        print("All examples completed!")
        print("=" * 60)

    except FileNotFoundError:
        print("\n⚠ ChromaDB database not found!")
        print("Make sure to run the API and create some collections first.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
