"""Example usage of the RAG and Vector Database system"""

import os
from dotenv import load_dotenv
from src.rag_pipeline import SimpleRAG
from src.vector_stores import get_vector_store

# Load environment variables
load_dotenv()


def example_basic_usage():
    """Basic usage example with ChromaDB"""
    print("=" * 50)
    print("Example 1: Basic RAG with ChromaDB")
    print("=" * 50)

    # Initialize RAG system with ChromaDB
    rag = SimpleRAG(
        store_type="chroma",
        collection_name="my_documents",
        embedding_type="huggingface"  # Use "openai" if you have OpenAI API key
    )

    # Add some sample documents
    sample_texts = [
        "Python is a high-level programming language known for its simplicity and readability.",
        "Machine learning is a subset of artificial intelligence that enables systems to learn from data.",
        "Vector databases are specialized databases designed to store and search vector embeddings efficiently.",
        "RAG (Retrieval-Augmented Generation) combines retrieval and generation to provide accurate answers.",
    ]

    print("\nAdding sample documents to the knowledge base...")
    rag.add_texts(sample_texts)

    # Ask questions
    print("\nAsking questions:")
    question1 = "What is Python?"
    answer1 = rag.ask(question1)
    print(f"\nQ: {question1}")
    print(f"A: {answer1}")

    question2 = "What is RAG?"
    answer2 = rag.ask(question2)
    print(f"\nQ: {question2}")
    print(f"A: {answer2}")


def example_file_loading():
    """Example of loading documents from files"""
    print("\n" + "=" * 50)
    print("Example 2: Loading documents from files")
    print("=" * 50)

    # Create a sample text file
    sample_file = "data/sample_document.txt"
    os.makedirs("data", exist_ok=True)

    with open(sample_file, "w") as f:
        f.write("""
        Deep Learning and Neural Networks

        Deep learning is a subset of machine learning based on artificial neural networks.
        These networks are inspired by the structure and function of the human brain.

        Neural networks consist of layers of interconnected nodes (neurons).
        Each connection has a weight that adjusts during training.

        Common applications include:
        - Image recognition
        - Natural language processing
        - Speech recognition
        - Autonomous vehicles
        """)

    # Initialize RAG
    rag = SimpleRAG(store_type="chroma", collection_name="documents_from_files")

    # Add the file
    print(f"\nLoading document from {sample_file}...")
    rag.add_file(sample_file)

    # Query
    question = "What are some applications of deep learning?"
    print(f"\nQ: {question}")
    answer = rag.ask(question)
    print(f"A: {answer}")


def example_detailed_query():
    """Example showing detailed query results with sources"""
    print("\n" + "=" * 50)
    print("Example 3: Detailed query with source documents")
    print("=" * 50)

    rag = SimpleRAG(store_type="chroma", collection_name="detailed_example")

    # Add documents with metadata
    texts = [
        "The Eiffel Tower is located in Paris, France. It was completed in 1889.",
        "The Statue of Liberty was a gift from France to the United States in 1886.",
        "The Great Wall of China is one of the most famous landmarks in the world.",
    ]

    metadatas = [
        {"source": "paris_facts", "topic": "landmarks"},
        {"source": "us_history", "topic": "landmarks"},
        {"source": "china_facts", "topic": "landmarks"},
    ]

    print("\nAdding documents with metadata...")
    rag.add_texts(texts, metadatas)

    # Get detailed answer
    question = "Where is the Eiffel Tower?"
    print(f"\nQ: {question}")

    result = rag.ask_detailed(question, k=2)

    print(f"\nA: {result['answer']}")
    print("\nSource documents:")
    for i, doc in enumerate(result['source_documents'], 1):
        print(f"\n{i}. {doc.page_content}")
        print(f"   Metadata: {doc.metadata}")


def example_multiple_vector_stores():
    """Example showing different vector store options"""
    print("\n" + "=" * 50)
    print("Example 4: Using different vector stores")
    print("=" * 50)

    # ChromaDB (local, persistent)
    print("\n1. ChromaDB - Local persistent storage")
    chroma_store = get_vector_store(
        store_type="chroma",
        collection_name="chroma_test",
        persist_directory="./chroma_db"
    )
    print("   ✓ ChromaDB initialized")

    # Qdrant (requires Qdrant server running)
    # Uncomment if you have Qdrant running locally
    # print("\n2. Qdrant - High-performance vector search")
    # qdrant_store = get_vector_store(
    #     store_type="qdrant",
    #     collection_name="qdrant_test",
    #     url="http://localhost:6333"
    # )
    # print("   ✓ Qdrant initialized")

    # Pinecone (requires API key)
    # Uncomment if you have Pinecone API key
    # print("\n3. Pinecone - Cloud-based vector database")
    # pinecone_store = get_vector_store(
    #     store_type="pinecone",
    #     index_name="your-index-name"
    # )
    # print("   ✓ Pinecone initialized")


def main():
    """Main function to run all examples"""
    print("\n🚀 RAG and Vector Database Examples\n")

    try:
        # Run examples
        example_basic_usage()
        example_file_loading()
        example_detailed_query()
        example_multiple_vector_stores()

        print("\n" + "=" * 50)
        print("✓ All examples completed successfully!")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure to:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set up .env file with API keys if using OpenAI")
        print("3. Ensure vector database services are running if needed")


if __name__ == "__main__":
    main()
