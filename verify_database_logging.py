#!/usr/bin/env python3
"""
Database Logging Verification Script
Checks that all RAG interactions are properly logged to SQLite
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.database.app_database import AppDatabase


def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_section(title):
    """Print a section header"""
    print(f"\n{title}")
    print("-" * 70)


def main():
    """Main verification function"""
    print("\n" + "=" * 70)
    print("       RAG DATABASE LOGGING VERIFICATION")
    print("=" * 70)

    # Initialize database
    db = AppDatabase(db_path="./sqlite/data.sqlite3")

    # 1. Database Info
    print_section("1. DATABASE INFORMATION")
    info = db.get_database_size()

    if not info['exists']:
        print("❌ Database does not exist!")
        print("   Location: ./sqlite/data.sqlite3")
        print("   Run the application first to create the database.")
        sys.exit(1)

    print(f"✓ Database Path: {info['path']}")
    print(f"✓ Database Size: {info['size_mb']} MB")
    print(f"✓ Database exists and is accessible")

    # 2. Table Record Counts
    print_section("2. TABLE RECORD COUNTS")
    counts = info['counts']

    print(f"  Collections:   {counts['collections']:>6} records")
    print(f"  Sessions:      {counts['sessions']:>6} records")
    print(f"  Contexts:      {counts['contexts']:>6} records")
    print(f"  Prompts:       {counts['prompts']:>6} records")
    print(f"  Query History: {counts['query_history']:>6} records")

    total_records = sum(counts.values())
    print(f"\n  Total Records: {total_records:>6}")

    # 3. Collections
    print_section("3. COLLECTIONS")
    collections = db.list_collections()

    if collections:
        print(f"Found {len(collections)} collection(s):")
        for col in collections:
            print(f"\n  📁 {col['name']}")
            print(f"     Type: {col['embedding_type']}")
            print(f"     Store: {col['store_type']}")
            print(f"     Created: {col['created_at']}")
    else:
        print("  ⚠ No collections found")
        print("     Create collections using the API or examples")

    # 4. Query Statistics
    print_section("4. QUERY STATISTICS")
    query_stats = db.get_query_stats()

    print(f"Total Queries: {query_stats['total_queries']}")
    print(f"Average k:     {query_stats['average_k']:.1f}")

    if query_stats['by_collection']:
        print("\nBy Collection:")
        for col_stat in query_stats['by_collection']:
            print(f"  • {col_stat['collection_name']:<20} "
                  f"{col_stat['count']:>4} queries, "
                  f"avg duration {col_stat['avg_duration']:>5.0f}ms")
    else:
        print("\n  ⚠ No queries logged yet")

    # 5. Prompt Statistics
    print_section("5. PROMPT STATISTICS")
    prompt_stats = db.get_prompt_stats()

    print(f"Total Prompts:  {prompt_stats['total_prompts']}")
    print(f"Total Tokens:   {prompt_stats['total_tokens_used'] or 'N/A'}")
    print(f"Avg Duration:   {prompt_stats['average_duration_ms']:.2f}ms")

    if prompt_stats['by_model']:
        print("\nBy Model:")
        for model_stat in prompt_stats['by_model']:
            avg_tokens = model_stat.get('avg_tokens') or 0
            print(f"  • {model_stat['model']:<30} "
                  f"{model_stat['count']:>4} prompts, "
                  f"avg {avg_tokens:>5.0f} tokens")
    else:
        print("\n  ⚠ No prompts logged yet")

    # 6. Recent Queries
    print_section("6. RECENT QUERIES (Last 10)")
    recent_queries = db.get_query_history(limit=10)

    if recent_queries:
        for i, query in enumerate(recent_queries, 1):
            query_text = query['query'][:50] + "..." if len(query['query']) > 50 else query['query']
            print(f"  {i}. [{query['created_at']}] {query_text}")
            print(f"     Collection: {query['collection_name']}, "
                  f"k={query['k']}, "
                  f"results={query['results_count']}, "
                  f"duration={query['duration_ms']}ms")
    else:
        print("  ⚠ No queries logged yet")

    # 7. Recent Prompts
    print_section("7. RECENT PROMPTS (Last 5)")
    recent_prompts = db.get_recent_prompts(limit=5)

    if recent_prompts:
        for i, prompt in enumerate(recent_prompts, 1):
            response_preview = prompt['response'][:60] + "..." if prompt['response'] and len(prompt['response']) > 60 else (prompt['response'] or 'N/A')
            print(f"  {i}. [{prompt['created_at']}]")
            print(f"     Model: {prompt['model']}")
            print(f"     Response: {response_preview}")
            print(f"     Duration: {prompt['duration_ms']}ms")
            print()
    else:
        print("  ⚠ No prompts logged yet")

    # 8. Sessions
    print_section("8. ACTIVE SESSIONS")

    # Get all sessions (we'll limit to recent ones)
    # Note: This is a simple query; you might want to add a method to get recent sessions
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT session_id, user_id, created_at, last_activity
                FROM sessions
                ORDER BY last_activity DESC
                LIMIT 10
            """)
            sessions = [dict(row) for row in cursor.fetchall()]

        if sessions:
            print(f"Found {len(sessions)} recent session(s):")
            for session in sessions:
                print(f"\n  🔑 Session: {session['session_id']}")
                print(f"     User: {session['user_id'] or 'N/A'}")
                print(f"     Created: {session['created_at']}")
                print(f"     Last Activity: {session['last_activity']}")

                # Get context count for this session
                contexts = db.get_contexts(session['session_id'], limit=100)
                print(f"     Contexts: {len(contexts)}")
        else:
            print("  ⚠ No sessions found")
    except Exception as e:
        print(f"  ❌ Error reading sessions: {e}")

    # 9. Verification Summary
    print_section("9. VERIFICATION SUMMARY")

    checks = []

    # Check 1: Database exists and is accessible
    checks.append(("Database exists and accessible", info['exists']))

    # Check 2: Collections table has data
    checks.append(("Collections configured", counts['collections'] > 0))

    # Check 3: Query logging is working
    checks.append(("Query logging active", counts['query_history'] > 0))

    # Check 4: Prompt logging is working
    checks.append(("Prompt logging active", counts['prompts'] > 0))

    # Check 5: Database has reasonable size
    checks.append(("Database size reasonable", info['size_mb'] < 1000))  # Less than 1GB

    # Print results
    passed = 0
    failed = 0

    for check_name, result in checks:
        if result:
            print(f"  ✅ {check_name}")
            passed += 1
        else:
            print(f"  ❌ {check_name}")
            failed += 1

    print(f"\n  Checks Passed: {passed}/{len(checks)}")

    # 10. Recommendations
    print_section("10. RECOMMENDATIONS")

    if counts['query_history'] == 0:
        print("  ⚠ No queries logged. Run some queries to test logging:")
        print("     python examples/rag_with_database_logging.py")

    if counts['sessions'] == 0:
        print("  💡 No sessions created. Try session-based tracking:")
        print("     See examples/rag_with_database_logging.py")

    if total_records > 10000:
        print("  🧹 Database has many records. Consider cleanup:")
        print("     python -c \"from src.database.app_database import AppDatabase; \"")
        print("     print(AppDatabase().clear_old_data(days=30))\"")

    if info['size_mb'] > 100:
        print("  💾 Database is large. Run VACUUM:")
        print("     python -c \"from src.database.app_database import AppDatabase; \"")
        print("     AppDatabase().vacuum()\"")

    # Final status
    print_header("VERIFICATION COMPLETE")

    if failed == 0 and counts['query_history'] > 0:
        print("  ✅ All checks passed! Database logging is working correctly.")
        print(f"  📊 {total_records} total records across all tables")
        print(f"  💾 Database size: {info['size_mb']} MB")
        sys.exit(0)
    elif counts['query_history'] == 0:
        print("  ⚠ Database is set up but no queries logged yet.")
        print("     Run the application or examples to generate logs.")
        sys.exit(0)
    else:
        print(f"  ⚠ {failed} check(s) failed. See details above.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
