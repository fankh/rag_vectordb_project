"""
Customer Support Knowledge Base RAG Example

This example demonstrates how to build a customer support knowledge base
using RAG to answer customer questions automatically.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store
from src.database.app_database import AppDatabase


def setup_customer_support_kb():
    """Initialize customer support knowledge base"""

    # Initialize database for tracking
    db = AppDatabase(db_path="./sqlite/data.sqlite3")

    # Create vector store for support knowledge
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="customer_support_kb",
        persist_directory="./chroma_db"
    )

    # Initialize RAG with logging
    rag = RAGPipeline(
        vector_store=vector_store,
        llm_provider="gemini",
        llm_model="gemini-2.0-flash",
        chunk_size=800,  # Smaller chunks for FAQs
        chunk_overlap=150,
        collection_name="customer_support_kb",
        db=db,
        enable_logging=True
    )

    return rag, db


def add_support_faqs(rag: RAGPipeline):
    """Add common customer support FAQs"""

    faqs = [
        # Account Management
        {
            "text": """Q: How do I reset my password?
            A: To reset your password:
            1. Click 'Forgot Password' on the login page
            2. Enter your registered email address
            3. Check your email for a password reset link
            4. Click the link and create a new password
            5. Your password must be at least 8 characters with numbers and letters

            The reset link expires in 24 hours. If you don't receive the email, check your spam folder.""",
            "metadata": {
                "category": "account",
                "type": "faq",
                "priority": "high",
                "topic": "password_reset",
                "last_updated": "2025-10-01"
            }
        },
        {
            "text": """Q: How do I update my email address?
            A: To change your email address:
            1. Log into your account
            2. Go to Settings > Account Information
            3. Click 'Edit' next to your email
            4. Enter your new email address
            5. Verify the new email by clicking the confirmation link sent to it

            Note: You'll need to verify both your old and new email addresses for security.""",
            "metadata": {
                "category": "account",
                "type": "faq",
                "priority": "medium",
                "topic": "email_change",
                "last_updated": "2025-10-01"
            }
        },

        # Billing & Subscriptions
        {
            "text": """Q: How do I cancel my subscription?
            A: To cancel your subscription:
            1. Log into your account
            2. Navigate to Settings > Billing
            3. Click 'Manage Subscription'
            4. Select 'Cancel Subscription'
            5. Confirm the cancellation

            Your subscription remains active until the end of your current billing period.
            You can reactivate anytime before the period ends without losing data.""",
            "metadata": {
                "category": "billing",
                "type": "faq",
                "priority": "high",
                "topic": "subscription_cancel",
                "last_updated": "2025-10-01"
            }
        },
        {
            "text": """Q: What payment methods do you accept?
            A: We accept the following payment methods:
            - Credit Cards: Visa, MasterCard, American Express, Discover
            - Debit Cards: All major debit cards
            - PayPal
            - Bank Transfer (for annual subscriptions only)
            - Apple Pay and Google Pay (mobile only)

            All payments are securely processed through our PCI-compliant payment gateway.""",
            "metadata": {
                "category": "billing",
                "type": "faq",
                "priority": "medium",
                "topic": "payment_methods",
                "last_updated": "2025-10-01"
            }
        },

        # Technical Support
        {
            "text": """Q: The app is running slow, what should I do?
            A: If the app is running slow, try these troubleshooting steps:
            1. Clear your browser cache and cookies
            2. Close other browser tabs and applications
            3. Check your internet connection speed (minimum 5 Mbps recommended)
            4. Update your browser to the latest version
            5. Try using a different browser (Chrome, Firefox, Safari)
            6. Disable browser extensions temporarily

            If the issue persists, contact support with your browser version and operating system.""",
            "metadata": {
                "category": "technical",
                "type": "faq",
                "priority": "high",
                "topic": "performance",
                "last_updated": "2025-10-01"
            }
        },
        {
            "text": """Q: How do I download my data?
            A: To download your data:
            1. Go to Settings > Data & Privacy
            2. Click 'Export Data'
            3. Select the data types you want to export
            4. Choose format: CSV, JSON, or PDF
            5. Click 'Request Export'
            6. You'll receive an email with a download link (usually within 24 hours)

            Exports are available for 7 days after creation.""",
            "metadata": {
                "category": "technical",
                "type": "faq",
                "priority": "medium",
                "topic": "data_export",
                "last_updated": "2025-10-01"
            }
        },

        # Product Features
        {
            "text": """Q: What features are included in the Pro plan?
            A: The Pro plan includes:
            - Unlimited projects (Free plan: 3 projects)
            - Advanced analytics and reporting
            - Priority customer support (24/7)
            - API access with higher rate limits
            - Team collaboration (up to 10 members)
            - Custom branding and white-label options
            - Advanced security features (SSO, 2FA)
            - 1TB storage (Free plan: 10GB)

            You can upgrade anytime and the price is prorated.""",
            "metadata": {
                "category": "product",
                "type": "faq",
                "priority": "high",
                "topic": "pricing_plans",
                "last_updated": "2025-10-01"
            }
        }
    ]

    # Add all FAQs
    print(f"Adding {len(faqs)} FAQs to knowledge base...")
    for faq in faqs:
        rag.add_texts([faq["text"]], [faq["metadata"]])

    print(f"✓ Successfully added {len(faqs)} FAQs")
    return len(faqs)


def handle_customer_query(rag: RAGPipeline, question: str, session_id: str = None):
    """Handle a customer support query"""

    print("\n" + "=" * 70)
    print(f"Customer Question: {question}")
    print("=" * 70)

    # Query the knowledge base
    result = rag.query(
        question=question,
        k=3,  # Get top 3 relevant FAQs
        return_sources=True,
        session_id=session_id
    )

    print(f"\nAnswer:\n{result['answer']}\n")

    # Show sources
    if result.get('source_documents'):
        print("Sources:")
        for i, doc in enumerate(result['source_documents'][:2], 1):
            metadata = doc.metadata
            print(f"  [{i}] Category: {metadata.get('category', 'N/A')}, "
                  f"Topic: {metadata.get('topic', 'N/A')}")

    print(f"\nResponse Time: {result.get('duration_ms', 0)}ms")
    print("=" * 70)

    return result


def demo_customer_support():
    """Run customer support demo"""

    print("\n" + "=" * 70)
    print("CUSTOMER SUPPORT KNOWLEDGE BASE - RAG DEMO")
    print("=" * 70)

    # Setup
    rag, db = setup_customer_support_kb()

    # Add FAQs
    add_support_faqs(rag)

    # Simulate customer queries
    customer_questions = [
        "I forgot my password, how can I recover it?",
        "What are the payment options available?",
        "The application is very slow on my computer",
        "I want to cancel my subscription, what's the process?",
        "What's included in the Pro subscription?",
    ]

    print("\n" + "=" * 70)
    print("SIMULATING CUSTOMER QUERIES")
    print("=" * 70)

    for i, question in enumerate(customer_questions, 1):
        session_id = f"customer_session_{i}"
        handle_customer_query(rag, question, session_id)

    # Show analytics
    print("\n" + "=" * 70)
    print("SUPPORT ANALYTICS")
    print("=" * 70)

    # Query statistics
    stats = db.get_query_stats()
    print(f"\nQuery Statistics:")
    print(f"  Total queries handled: {stats.get('total_queries', 0)}")
    print(f"  Average response time: {stats.get('average_duration_ms', 0):.2f}ms")

    # Recent queries
    recent_queries = db.get_query_history(
        collection_name="customer_support_kb",
        limit=5
    )

    print(f"\nRecent Queries:")
    for q in recent_queries:
        print(f"  - \"{q['query'][:60]}...\" (k={q['k']}, {q['duration_ms']}ms)")

    print("\n" + "=" * 70)
    print("DEMO COMPLETED")
    print("=" * 70)


def interactive_mode():
    """Interactive customer support mode"""

    print("\n" + "=" * 70)
    print("INTERACTIVE CUSTOMER SUPPORT MODE")
    print("Type 'quit' to exit")
    print("=" * 70)

    rag, db = setup_customer_support_kb()

    # Check if we have FAQs, if not add them
    collection_stats = rag.vector_store.vectorstore._collection.count()
    if collection_stats == 0:
        print("\nNo FAQs found. Adding default FAQs...")
        add_support_faqs(rag)
    else:
        print(f"\nKnowledge base ready with {collection_stats} entries")

    session_id = "interactive_session"

    while True:
        question = input("\nYour question: ").strip()

        if question.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using customer support!")
            break

        if not question:
            continue

        handle_customer_query(rag, question, session_id)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        demo_customer_support()
