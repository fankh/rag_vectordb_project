#!/usr/bin/env python3
"""
ChromaDB CLI - Manual search and inspection tool
Usage: python chromadb_cli.py [command] [options]
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.chromadb_helper import ChromaDBHelper
from src.vector_stores.chromadb import ChromaDBStore
from src.config import Settings


def list_collections(persist_dir: str = "./chroma_db"):
    """List all collections in ChromaDB"""
    helper = ChromaDBHelper(persist_directory=persist_dir)
    collections = helper.list_all_collections()

    print("\n" + "=" * 60)
    print(f"ChromaDB Collections ({len(collections)} found)")
    print("=" * 60)

    if not collections:
        print("No collections found!")
        return

    for i, name in enumerate(collections, 1):
        stats = helper.get_collection_stats(name)
        count = stats.get('count', 'N/A')
        print(f"{i}. {name} ({count} documents)")
    print()


def show_collection_info(collection_name: str, persist_dir: str = "./chroma_db"):
    """Show detailed information about a collection"""
    helper = ChromaDBHelper(persist_directory=persist_dir)

    # Verify collection exists
    existing_collections = helper.list_all_collections()
    if collection_name not in existing_collections:
        print(f"\n❌ Collection '{collection_name}' not found!")
        print(f"\nAvailable collections ({len(existing_collections)}):")
        for col in existing_collections:
            print(f"  - {col}")
        return

    print("\n" + "=" * 60)
    print(f"Collection: {collection_name}")
    print("=" * 60)

    # Get stats
    stats = helper.get_collection_stats(collection_name)
    print(f"\nDocument count: {stats.get('count', 'N/A')}")
    print(f"Has documents: {stats.get('has_documents', False)}")

    if stats.get('sample_metadata'):
        print(f"Sample metadata: {stats['sample_metadata']}")

    # Get all documents
    docs = helper.get_all_documents_from_collection(
        collection_name,
        include_embeddings=False
    )

    print(f"\nShowing first 5 documents:")
    print("-" * 60)

    for i, (doc, metadata) in enumerate(
        zip(docs.get('documents', [])[:5], docs.get('metadatas', [])[:5]), 1
    ):
        print(f"\n[{i}] Content (preview):")
        print(f"  {doc[:150]}...")
        print(f"  Metadata: {metadata}")
    print()


def search_collection(
    collection_name: str,
    query: str,
    k: int = 4,
    persist_dir: str = "./chroma_db"
):
    """Search a collection using semantic search"""
    print("\n" + "=" * 60)
    print(f"Searching: {collection_name}")
    print(f"Query: {query}")
    print(f"Top K: {k}")
    print("=" * 60)

    # Verify collection exists
    helper = ChromaDBHelper(persist_directory=persist_dir)
    existing_collections = helper.list_all_collections()

    if collection_name not in existing_collections:
        print(f"\n❌ Collection '{collection_name}' not found!")
        print(f"\nAvailable collections ({len(existing_collections)}):")
        for col in existing_collections:
            print(f"  - {col}")
        print(f"\nUse: python chromadb_cli.py list  # to see all collections")
        return

    # Initialize vector store
    settings = Settings()
    store = ChromaDBStore(
        collection_name=collection_name,
        persist_directory=persist_dir,
        embedding_type=settings.embedding_type
    )

    # Search with scores
    results = store.similarity_search_with_score(query, k=k)

    print(f"\nFound {len(results)} results:\n")

    for i, (doc, score) in enumerate(results, 1):
        print(f"[{i}] Score: {score:.4f}")
        print(f"Content: {doc.page_content[:200]}...")
        print(f"Metadata: {doc.metadata}")
        print("-" * 60)
    print()


def export_collection(
    collection_name: str,
    output_file: str,
    persist_dir: str = "./chroma_db"
):
    """Export collection to JSON file"""
    import json

    helper = ChromaDBHelper(persist_directory=persist_dir)

    # Verify collection exists
    existing_collections = helper.list_all_collections()
    if collection_name not in existing_collections:
        print(f"\n❌ Collection '{collection_name}' not found!")
        print(f"\nAvailable collections ({len(existing_collections)}):")
        for col in existing_collections:
            print(f"  - {col}")
        return

    print(f"\nExporting collection '{collection_name}' to {output_file}...")

    docs = helper.get_all_documents_from_collection(
        collection_name,
        include_embeddings=False
    )

    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(docs, f, indent=2, ensure_ascii=False)

    count = len(docs.get('documents', []))
    print(f"✓ Exported {count} documents to {output_file}\n")


def raw_sql(query: str, persist_dir: str = "./chroma_db"):
    """Execute raw SQL query on ChromaDB database"""
    helper = ChromaDBHelper(persist_directory=persist_dir)

    print("\n" + "=" * 60)
    print("Executing SQL Query")
    print("=" * 60)
    print(f"Query: {query}\n")

    try:
        results = helper.execute_raw_sql(query)

        if not results:
            print("No results returned.")
            return

        # Print results as table
        if len(results) > 0:
            # Print headers
            headers = list(results[0].keys())
            print(" | ".join(headers))
            print("-" * 60)

            # Print rows
            for row in results[:20]:  # Limit to 20 rows
                print(" | ".join(str(row.get(h, '')) for h in headers))

            if len(results) > 20:
                print(f"\n... ({len(results) - 20} more rows)")

        print(f"\nTotal rows: {len(results)}\n")

    except Exception as e:
        print(f"Error: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description="ChromaDB CLI - Manual search and inspection tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all collections
  python chromadb_cli.py list

  # Show collection info
  python chromadb_cli.py info my_collection

  # Search a collection
  python chromadb_cli.py search my_collection "What is Python?"

  # Search with custom top-k
  python chromadb_cli.py search my_collection "AI" --k 10

  # Export collection to JSON
  python chromadb_cli.py export my_collection output.json

  # Execute raw SQL
  python chromadb_cli.py sql "SELECT * FROM collections"
        """
    )

    parser.add_argument(
        '--persist-dir',
        default='./chroma_db',
        help='ChromaDB persist directory (default: ./chroma_db)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # List command
    subparsers.add_parser('list', help='List all collections')

    # Info command
    info_parser = subparsers.add_parser('info', help='Show collection information')
    info_parser.add_argument('collection', help='Collection name')

    # Search command
    search_parser = subparsers.add_parser('search', help='Search a collection')
    search_parser.add_argument('collection', help='Collection name')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--k', type=int, default=4, help='Number of results (default: 4)')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export collection to JSON')
    export_parser.add_argument('collection', help='Collection name')
    export_parser.add_argument('output', help='Output JSON file')

    # SQL command
    sql_parser = subparsers.add_parser('sql', help='Execute raw SQL query')
    sql_parser.add_argument('query', help='SQL query')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == 'list':
            list_collections(args.persist_dir)

        elif args.command == 'info':
            show_collection_info(args.collection, args.persist_dir)

        elif args.command == 'search':
            search_collection(args.collection, args.query, args.k, args.persist_dir)

        elif args.command == 'export':
            export_collection(args.collection, args.output, args.persist_dir)

        elif args.command == 'sql':
            raw_sql(args.query, args.persist_dir)

    except FileNotFoundError:
        print("\n⚠ ChromaDB database not found!")
        print(f"Make sure the database exists at: {args.persist_dir}\n")
    except Exception as e:
        print(f"\n✗ Error: {e}\n")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
