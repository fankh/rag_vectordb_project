"""Example usage of the AppDatabase for storing contexts, prompts, and query history"""

import sys
from pathlib import Path
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.app_database import AppDatabase


def example_1_basic_setup():
    """Example 1: Basic database setup"""
    print("=" * 70)
    print("Example 1: Basic Database Setup")
    print("=" * 70)

    # Initialize database (creates file and tables)
    db = AppDatabase(db_path="./sqlite/data.sqlite3")

    # Get database info
    info = db.get_database_size()
    print(f"\nDatabase created: {info['path']}")
    print(f"Size: {info['size_mb']} MB")
    print(f"Record counts: {info['counts']}")


def example_2_session_management():
    """Example 2: Session management"""
    print("\n" + "=" * 70)
    print("Example 2: Session Management")
    print("=" * 70)

    db = AppDatabase()

    # Create a session
    session_id = "user123_session_001"
    db.create_session(
        session_id=session_id,
        user_id="user123",
        metadata={"ip": "192.168.1.1", "user_agent": "Mozilla/5.0"},
    )
    print(f"\n✓ Created session: {session_id}")

    # Get session info
    session = db.get_session(session_id)
    print(f"Session info: {session}")

    # Update activity
    db.update_session_activity(session_id)
    print("✓ Updated session activity")


def example_3_context_storage():
    """Example 3: Store and retrieve contexts"""
    print("\n" + "=" * 70)
    print("Example 3: Context Storage")
    print("=" * 70)

    db = AppDatabase()
    session_id = "user123_session_001"

    # Save multiple contexts
    contexts = [
        "User asked about Python programming",
        "Discussed machine learning basics",
        "Explained neural networks",
        "Compared different ML frameworks",
    ]

    print(f"\nSaving {len(contexts)} contexts...")
    for ctx in contexts:
        ctx_id = db.save_context(
            session_id=session_id, context=ctx, metadata={"source": "chat", "language": "en"}
        )
        print(f"  Saved context {ctx_id}: {ctx[:50]}...")

    # Retrieve contexts
    retrieved = db.get_contexts(session_id, limit=3)
    print(f"\nRetrieved {len(retrieved)} most recent contexts:")
    for ctx in retrieved:
        print(f"  [{ctx['created_at']}] {ctx['context']}")


def example_4_prompt_logging():
    """Example 4: Log prompts and responses"""
    print("\n" + "=" * 70)
    print("Example 4: Prompt Logging")
    print("=" * 70)

    db = AppDatabase()

    # Simulate LLM interactions
    prompts = [
        {
            "prompt": "What is Python?",
            "response": "Python is a high-level programming language...",
            "model": "gemini-2.0-flash",
            "tokens_used": 150,
            "duration_ms": 234,
        },
        {
            "prompt": "Explain machine learning",
            "response": "Machine learning is a subset of AI...",
            "model": "gemini-2.0-flash",
            "tokens_used": 180,
            "duration_ms": 312,
        },
        {
            "prompt": "What are neural networks?",
            "response": "Neural networks are computing systems...",
            "model": "gpt-4",
            "tokens_used": 220,
            "duration_ms": 456,
        },
    ]

    print(f"\nLogging {len(prompts)} prompts...")
    for p in prompts:
        prompt_id = db.save_prompt(**p)
        print(f"  Saved prompt {prompt_id} ({p['model']}, {p['tokens_used']} tokens)")

    # Get statistics
    stats = db.get_prompt_stats()
    print(f"\nPrompt Statistics:")
    print(f"  Total prompts: {stats['total_prompts']}")
    print(f"  Total tokens used: {stats['total_tokens_used']}")
    print(f"  Average duration: {stats['average_duration_ms']:.2f}ms")
    print(f"\nBy model:")
    for model_stat in stats["by_model"]:
        print(
            f"  {model_stat['model']}: {model_stat['count']} prompts, "
            f"avg {model_stat['avg_tokens']:.0f} tokens"
        )


def example_5_query_history():
    """Example 5: Log RAG query history"""
    print("\n" + "=" * 70)
    print("Example 5: Query History Logging")
    print("=" * 70)

    db = AppDatabase()

    # Simulate queries
    queries = [
        {"collection": "docs", "query": "Python programming", "k": 4, "results": 4, "duration": 45},
        {"collection": "docs", "query": "machine learning", "k": 5, "results": 5, "duration": 52},
        {
            "collection": "research",
            "query": "neural networks",
            "k": 3,
            "results": 3,
            "duration": 38,
        },
        {"collection": "docs", "query": "data science", "k": 4, "results": 4, "duration": 41},
    ]

    print(f"\nLogging {len(queries)} queries...")
    for q in queries:
        db.log_query(
            collection_name=q["collection"],
            query=q["query"],
            k=q["k"],
            results_count=q["results"],
            duration_ms=q["duration"],
        )
        print(f"  Logged: '{q['query']}' on {q['collection']}")

    # Get query stats
    stats = db.get_query_stats()
    print(f"\nQuery Statistics:")
    print(f"  Total queries: {stats['total_queries']}")
    print(f"  Average k: {stats['average_k']}")
    print(f"\nBy collection:")
    for col_stat in stats["by_collection"]:
        print(
            f"  {col_stat['collection_name']}: {col_stat['count']} queries, "
            f"avg duration {col_stat['avg_duration']:.0f}ms"
        )


def example_6_performance_test():
    """Example 6: Performance benchmark"""
    print("\n" + "=" * 70)
    print("Example 6: Performance Benchmark")
    print("=" * 70)

    db = AppDatabase(db_path="./data/performance_test.sqlite3")

    # Test 1: Insert performance
    print("\n[Test 1] Inserting 1000 contexts...")
    start = time.time()
    for i in range(1000):
        db.save_context(session_id=f"session_{i % 10}", context=f"Context message number {i}")
    duration = time.time() - start
    print(f"  Time: {duration:.2f}s ({1000/duration:.0f} inserts/sec)")

    # Test 2: Read performance
    print("\n[Test 2] Reading contexts...")
    start = time.time()
    for i in range(100):
        contexts = db.get_contexts(f"session_{i % 10}", limit=10)
    duration = time.time() - start
    print(f"  Time: {duration:.3f}s ({100/duration:.0f} reads/sec)")

    # Test 3: Stats queries
    print("\n[Test 3] Running statistics queries...")
    start = time.time()
    for i in range(10):
        info = db.get_database_size()
    duration = time.time() - start
    print(f"  Time: {duration:.3f}s ({10/duration:.0f} stats/sec)")

    # Cleanup
    Path("./data/performance_test.sqlite3").unlink(missing_ok=True)
    print("\n  ✓ Performance test database cleaned up")


def example_7_data_management():
    """Example 7: Data cleanup and maintenance"""
    print("\n" + "=" * 70)
    print("Example 7: Data Management")
    print("=" * 70)

    db = AppDatabase()

    # Get current size
    before = db.get_database_size()
    print(f"\nBefore cleanup:")
    print(f"  Size: {before['size_mb']} MB")
    print(f"  Records: {before['counts']}")

    # Clear old data (older than 30 days)
    # Note: In real usage, you'd have actual old data
    print("\nClearing data older than 30 days...")
    result = db.clear_old_data(days=30)
    print(f"  Deleted: {result}")

    # Vacuum database to reclaim space
    print("\nVacuuming database...")
    db.vacuum()

    # Get new size
    after = db.get_database_size()
    print(f"\nAfter cleanup:")
    print(f"  Size: {after['size_mb']} MB")
    print(f"  Records: {after['counts']}")


def example_8_integration_example():
    """Example 8: Real-world integration example"""
    print("\n" + "=" * 70)
    print("Example 8: Real-World Integration")
    print("=" * 70)

    db = AppDatabase()

    # Simulate a complete user interaction
    session_id = "real_user_session"

    print("\n[1] User starts session")
    db.create_session(session_id, user_id="user456")

    print("[2] User uploads documents and asks questions")
    # Save context
    db.save_context(
        session_id,
        "User uploaded research papers about AI",
        metadata={"files_count": 5, "total_pages": 45},
    )

    # Log query
    start_time = time.time()
    # ... (actual RAG query would happen here)
    duration = int((time.time() - start_time) * 1000)

    db.log_query(
        collection_name="research_papers",
        query="What are the latest advancements in transformer models?",
        k=5,
        results_count=5,
        duration_ms=duration,
    )

    print("[3] LLM generates response")
    # Save prompt
    db.save_prompt(
        prompt="What are the latest advancements in transformer models?",
        response="Based on the research papers, the latest advancements include...",
        model="gemini-2.0-flash",
        tokens_used=450,
        duration_ms=567,
        metadata={"collection": "research_papers", "sources_used": 5},
    )

    print("[4] Update session activity")
    db.update_session_activity(session_id)

    print("\n✓ Complete interaction logged successfully!")

    # Show summary
    print("\nSession Summary:")
    session = db.get_session(session_id)
    print(f"  Session ID: {session['session_id']}")
    print(f"  Created: {session['created_at']}")
    print(f"  Last activity: {session['last_activity']}")

    contexts = db.get_contexts(session_id)
    print(f"  Contexts saved: {len(contexts)}")

    queries = db.get_query_history(collection_name="research_papers", limit=10)
    print(f"  Queries made: {len(queries)}")


def main():
    """Run all examples"""
    print("\n" + "=" * 70)
    print("AppDatabase Usage Examples")
    print("Separate SQLite Database for Contexts, Prompts, and Logs")
    print("=" * 70)

    try:
        example_1_basic_setup()
        example_2_session_management()
        example_3_context_storage()
        example_4_prompt_logging()
        example_5_query_history()
        example_6_performance_test()
        example_7_data_management()
        example_8_integration_example()

        print("\n" + "=" * 70)
        print("✓ All examples completed successfully!")
        print("=" * 70)

        # Final summary
        db = AppDatabase()
        info = db.get_database_size()
        print(f"\nFinal Database Info:")
        print(f"  Location: {info['path']}")
        print(f"  Size: {info['size_mb']} MB")
        print(f"  Total records: {sum(info['counts'].values())}")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
