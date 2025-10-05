"""Example: RAG with SQLite Database Logging and Session Tracking"""

import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag_pipeline import SimpleRAG
from src.database.app_database import AppDatabase


def example_1_basic_rag_with_logging():
    """Example 1: Basic RAG query with automatic database logging"""
    print("=" * 70)
    print("Example 1: Basic RAG with Database Logging")
    print("=" * 70)

    # Initialize database
    db = AppDatabase(db_path="./sqlite/data.sqlite3")

    # Initialize RAG with database logging enabled
    rag = SimpleRAG(
        store_type="chroma",
        collection_name="example_docs",
        embedding_type="huggingface",
        db=db,
        enable_logging=True  # Enable automatic logging
    )

    # Add some sample documents
    sample_texts = [
        "Python is a high-level programming language known for its simplicity and readability.",
        "Machine learning is a subset of artificial intelligence that enables systems to learn from data.",
        "Vector databases are specialized databases designed to store and search vector embeddings efficiently.",
    ]

    print("\nAdding sample documents...")
    rag.add_texts(sample_texts)

    # Ask a question
    question = "What is Python?"
    print(f"\nQ: {question}")
    result = rag.ask_detailed(question, k=2)
    print(f"A: {result['answer']}")
    print(f"Duration: {result.get('duration_ms')}ms")

    # Check database logs
    print("\n" + "-" * 70)
    print("Database Logs:")
    print("-" * 70)

    # Get query history
    query_history = db.get_query_history(collection_name="example_docs", limit=5)
    print(f"\nRecent queries ({len(query_history)}):")
    for q in query_history:
        print(f"  - {q['query'][:50]}... (k={q['k']}, {q['duration_ms']}ms)")

    # Get prompt logs
    prompts = db.get_recent_prompts(limit=5)
    print(f"\nRecent prompts ({len(prompts)}):")
    for p in prompts:
        print(f"  - Model: {p['model']}, Duration: {p['duration_ms']}ms")

    # Get query statistics
    stats = db.get_query_stats()
    print(f"\nQuery Statistics:")
    print(f"  Total queries: {stats['total_queries']}")
    print(f"  Average k: {stats['average_k']}")


def example_2_session_based_tracking():
    """Example 2: Session-based conversation tracking"""
    print("\n" + "=" * 70)
    print("Example 2: Session-based Conversation Tracking")
    print("=" * 70)

    # Initialize database
    db = AppDatabase()

    # Create a session for this user
    session_id = "user123_demo_session"
    db.create_session(
        session_id=session_id,
        user_id="user123",
        metadata={"source": "demo_app", "ip": "127.0.0.1"}
    )
    print(f"\nCreated session: {session_id}")

    # Initialize RAG with session tracking
    rag = SimpleRAG(
        store_type="chroma",
        collection_name="session_demo",
        embedding_type="huggingface",
        session_id=session_id,  # Track this session
        db=db,
        enable_logging=True
    )

    # Add documents
    texts = [
        "The Eiffel Tower is located in Paris, France. It was completed in 1889.",
        "The Statue of Liberty was a gift from France to the United States in 1886.",
    ]
    rag.add_texts(texts)

    # Simulate a conversation
    questions = [
        "Where is the Eiffel Tower?",
        "When was it completed?",
        "Tell me about the Statue of Liberty",
    ]

    print("\nSimulating conversation:")
    for q in questions:
        print(f"\nQ: {q}")
        answer = rag.ask(q, k=2)
        print(f"A: {answer[:100]}...")
        time.sleep(0.5)  # Simulate thinking time

    # View session activity
    print("\n" + "-" * 70)
    print("Session Activity:")
    print("-" * 70)

    session = db.get_session(session_id)
    print(f"\nSession Info:")
    print(f"  Session ID: {session['session_id']}")
    print(f"  User ID: {session['user_id']}")
    print(f"  Created: {session['created_at']}")
    print(f"  Last Activity: {session['last_activity']}")

    # Get conversation contexts
    contexts = db.get_contexts(session_id, limit=10)
    print(f"\nConversation Contexts ({len(contexts)}):")
    for ctx in contexts:
        print(f"  - {ctx['context'][:60]}...")


def example_3_query_analytics():
    """Example 3: Query analytics and performance tracking"""
    print("\n" + "=" * 70)
    print("Example 3: Query Analytics and Performance Tracking")
    print("=" * 70)

    db = AppDatabase()

    # Run several queries to generate data
    rag = SimpleRAG(
        store_type="chroma",
        collection_name="analytics_demo",
        db=db,
        enable_logging=True
    )

    texts = [
        "Deep learning uses neural networks with multiple layers.",
        "Natural language processing helps computers understand human language.",
        "Computer vision enables machines to interpret visual information.",
    ]
    rag.add_texts(texts)

    # Run multiple queries
    queries = [
        "What is deep learning?",
        "Explain NLP",
        "What is computer vision?",
        "How do neural networks work?",
    ]

    print("\nRunning queries for analytics...")
    for q in queries:
        rag.ask(q, k=3)
        print(f"  ✓ {q}")

    # Get comprehensive statistics
    print("\n" + "-" * 70)
    print("Analytics Dashboard:")
    print("-" * 70)

    # Database size
    db_info = db.get_database_size()
    print(f"\nDatabase Info:")
    print(f"  Path: {db_info['path']}")
    print(f"  Size: {db_info['size_mb']} MB")
    print(f"  Records: {db_info['counts']}")

    # Query statistics
    query_stats = db.get_query_stats()
    print(f"\nQuery Statistics:")
    print(f"  Total queries: {query_stats['total_queries']}")
    print(f"  Average k: {query_stats['average_k']}")
    print(f"\n  By Collection:")
    for col in query_stats['by_collection']:
        print(f"    - {col['collection_name']}: {col['count']} queries, "
              f"avg duration {col['avg_duration']:.0f}ms")

    # Prompt statistics
    prompt_stats = db.get_prompt_stats()
    print(f"\nPrompt Statistics:")
    print(f"  Total prompts: {prompt_stats['total_prompts']}")
    print(f"  Average duration: {prompt_stats['average_duration_ms']:.2f}ms")
    if prompt_stats['by_model']:
        print(f"\n  By Model:")
        for model in prompt_stats['by_model']:
            print(f"    - {model['model']}: {model['count']} prompts")


def example_4_collection_management():
    """Example 4: Collection management with SQLite metadata"""
    print("\n" + "=" * 70)
    print("Example 4: Collection Management with SQLite")
    print("=" * 70)

    db = AppDatabase()

    # Create multiple collections
    collections_to_create = [
        ("python_docs", "huggingface"),
        ("ml_research", "huggingface"),
        ("web_articles", "huggingface"),
    ]

    print("\nCreating collections...")
    for name, embedding in collections_to_create:
        try:
            db.create_collection(name=name, embedding_type=embedding)
            print(f"  ✓ Created: {name}")
        except Exception as e:
            print(f"  ⚠ {name} already exists")

    # List all collections
    collections = db.list_collections()
    print(f"\nAll Collections ({len(collections)}):")
    for col in collections:
        print(f"  - {col['name']} ({col['embedding_type']}, created: {col['created_at']})")

    # Get specific collection
    col = db.get_collection("python_docs")
    if col:
        print(f"\nPython Docs Collection Details:")
        print(f"  Name: {col['name']}")
        print(f"  Type: {col['embedding_type']}")
        print(f"  Created: {col['created_at']}")


def example_5_data_cleanup():
    """Example 5: Database maintenance and cleanup"""
    print("\n" + "=" * 70)
    print("Example 5: Database Maintenance and Cleanup")
    print("=" * 70)

    db = AppDatabase()

    # Get current size
    before = db.get_database_size()
    print(f"\nBefore cleanup:")
    print(f"  Size: {before['size_mb']} MB")
    print(f"  Records: {before['counts']}")

    # Clean old data (older than 30 days)
    print(f"\nCleaning data older than 30 days...")
    result = db.clear_old_data(days=30)
    print(f"  Deleted:")
    for key, value in result.items():
        print(f"    - {key}: {value}")

    # Vacuum database to reclaim space
    print(f"\nOptimizing database...")
    db.vacuum()
    print(f"  ✓ Database optimized")

    # Get new size
    after = db.get_database_size()
    print(f"\nAfter cleanup:")
    print(f"  Size: {after['size_mb']} MB")
    print(f"  Records: {after['counts']}")


def main():
    """Run all examples"""
    print("\n" + "=" * 70)
    print("RAG with SQLite Database Logging Examples")
    print("Automatic tracking of queries, prompts, sessions, and contexts")
    print("=" * 70)

    try:
        example_1_basic_rag_with_logging()
        example_2_session_based_tracking()
        example_3_query_analytics()
        example_4_collection_management()
        example_5_data_cleanup()

        print("\n" + "=" * 70)
        print("✓ All examples completed successfully!")
        print("=" * 70)

        print("\n📊 Key Features Demonstrated:")
        print("  1. ✅ Automatic query logging to SQLite")
        print("  2. ✅ Session-based conversation tracking")
        print("  3. ✅ LLM prompt/response logging")
        print("  4. ✅ Query performance analytics")
        print("  5. ✅ Collection metadata in SQLite (not JSON)")
        print("  6. ✅ Database maintenance and cleanup")

        print("\n📁 Database Location: ./sqlite/data.sqlite3")
        print("💡 Use any SQLite browser to explore the data!\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
