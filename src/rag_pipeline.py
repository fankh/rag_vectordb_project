"""RAG (Retrieval-Augmented Generation) pipeline implementation"""

import os
import time
from typing import List, Optional, Dict, Any

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_openai import OpenAI, ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.docstore.document import Document
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredMarkdownLoader
)

from .vector_stores import VectorStoreBase, get_vector_store
from .database.app_database import AppDatabase
from .logging_config import get_logger

logger = get_logger(__name__)


class RAGPipeline:
    """Complete RAG pipeline for document ingestion, retrieval, and generation"""

    def __init__(
        self,
        vector_store: VectorStoreBase,
        llm_model: str = "gemini-2.0-flash",
        llm_provider: str = "gemini",
        temperature: float = 0.7,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        collection_name: Optional[str] = None,
        session_id: Optional[str] = None,
        db: Optional[AppDatabase] = None,
        enable_logging: bool = True
    ):
        self.vector_store = vector_store
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.collection_name = collection_name or "default"
        self.session_id = session_id
        self.llm_model = llm_model
        self.llm_provider = llm_provider

        # Database for logging (optional)
        self.db = db
        self.enable_logging = enable_logging and db is not None

        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

        # Initialize LLM based on provider
        if llm_provider == "gemini":
            # Ensure model name has correct format for Gemini
            model_name = llm_model if llm_model.startswith("models/") else f"models/{llm_model}"
            self.llm = ChatGoogleGenerativeAI(
                model=model_name,
                temperature=temperature
            )
        elif llm_provider == "openai":
            self.llm = ChatOpenAI(
                model_name=llm_model,
                temperature=temperature
            )
        else:
            raise ValueError(f"Unknown LLM provider: {llm_provider}. Use 'gemini' or 'openai'")

        # Define prompt template
        self.prompt_template = """Use the following pieces of context to answer the question at the end.
If you don't know the answer, just say that you don't know, don't try to make up an answer.

Context:
{context}

Question: {question}

Answer:"""

        self.PROMPT = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "question"]
        )

    def load_documents(self, file_path: str) -> List[Document]:
        """Load documents from various file formats"""
        _, ext = os.path.splitext(file_path)

        loaders = {
            '.txt': TextLoader,
            '.pdf': PyPDFLoader,
            '.docx': Docx2txtLoader,
            '.md': UnstructuredMarkdownLoader
        }

        if ext not in loaders:
            raise ValueError(f"Unsupported file type: {ext}. Supported types: {list(loaders.keys())}")

        loader = loaders[ext](file_path)
        return loader.load()

    def process_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        return self.text_splitter.split_documents(documents)

    def add_documents_from_file(self, file_path: str) -> None:
        """Load, process, and add documents to vector store"""
        documents = self.load_documents(file_path)
        chunks = self.process_documents(documents)
        self.vector_store.add_documents(chunks)

    def add_documents_from_text(self, texts: List[str], metadatas: Optional[List[Dict]] = None) -> None:
        """Add documents from text strings"""
        documents = [
            Document(page_content=text, metadata=metadatas[i] if metadatas else {})
            for i, text in enumerate(texts)
        ]
        chunks = self.process_documents(documents)
        self.vector_store.add_documents(chunks)

    def retrieve(self, query: str, k: int = 4) -> List[Document]:
        """Retrieve relevant documents for a query"""
        return self.vector_store.similarity_search(query, k=k)

    def retrieve_with_scores(self, query: str, k: int = 4) -> List[tuple]:
        """Retrieve relevant documents with similarity scores"""
        return self.vector_store.similarity_search_with_score(query, k=k)

    def query(self, question: str, k: int = 4) -> Dict[str, Any]:
        """Query the RAG system and get an answer"""
        start_time = time.time()

        # Step 1: Log request received
        logger.info(f"[STEP 1] Request received - Question: '{question[:100]}...' | Collection: {self.collection_name} | k={k}")
        logger.debug(f"Full question: {question}")

        # Step 2: Vector retrieval start
        logger.info(f"[STEP 2] Starting vector retrieval - Searching for {k} similar documents")
        retrieval_start = time.time()

        # Retrieve relevant documents
        relevant_docs = self.retrieve(question, k=k)
        retrieval_time = time.time()
        retrieval_duration_ms = int((retrieval_time - retrieval_start) * 1000)

        # Step 3: Vector retrieval complete
        logger.info(f"[STEP 3] Vector retrieval complete - Found {len(relevant_docs)} documents in {retrieval_duration_ms}ms")
        for i, doc in enumerate(relevant_docs):
            logger.debug(f"  Doc {i+1}: {doc.page_content[:100]}... (metadata: {doc.metadata})")

        # Step 3.5: Fetch prompt template from database
        template_text = None
        template_source = "default"
        if self.enable_logging and self.db:
            try:
                template = self.db.get_collection_template(self.collection_name)
                if template:
                    template_text = template['template_text']
                    template_source = "custom"
                    logger.info(f"[STEP 3.5] Custom prompt template loaded - Template length: {len(template_text)} characters")
                    logger.debug(f"Template preview: {template_text[:200]}...")
                else:
                    logger.info(f"[STEP 3.5] No custom template found - Using default template")
            except Exception as e:
                logger.warning(f"[STEP 3.5] Failed to fetch template, using default: {e}")

        # Step 4: Context preparation
        context_text = "\n\n".join([doc.page_content for doc in relevant_docs])
        logger.info(f"[STEP 4] Context prepared - Combined context length: {len(context_text)} characters")
        logger.debug(f"Context preview: {context_text[:200]}...")

        # Step 5: Prompt construction (with or without template)
        if template_text:
            # Use custom template: [Template] + [Context] + [Question]
            full_prompt_text = f"{template_text}\n\nContext:\n{context_text}\n\nQuestion: {question}\n\nAnswer:"
            # Update the PROMPT object for the QA chain
            custom_prompt = PromptTemplate(
                template=f"{template_text}\n\nContext:\n{{context}}\n\nQuestion: {{question}}\n\nAnswer:",
                input_variables=["context", "question"]
            )
        else:
            # Use default template
            full_prompt_text = self.prompt_template.format(context=context_text, question=question)
            custom_prompt = self.PROMPT

        logger.info(f"[STEP 5] Prompt constructed ({template_source} template) - Total prompt length: {len(full_prompt_text)} characters")
        logger.debug(f"Full prompt:\n{full_prompt_text}")

        # Create retrieval QA chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.vectorstore.as_retriever(search_kwargs={"k": k}),
            return_source_documents=True,
            chain_type_kwargs={"prompt": custom_prompt}
        )

        # Step 6: LLM request start
        logger.info(f"[STEP 6] Sending request to LLM - Provider: {self.llm_provider} | Model: {self.llm_model}")
        llm_start = time.time()

        # Get answer
        result = qa_chain({"query": question})
        end_time = time.time()

        # Calculate durations
        total_duration_ms = int((end_time - start_time) * 1000)
        llm_duration_ms = int((end_time - llm_start) * 1000)

        # Step 7: LLM response received
        logger.info(f"[STEP 7] LLM response received - Duration: {llm_duration_ms}ms")
        logger.debug(f"Response: {result['result']}")
        logger.info(f"Response preview: {result['result'][:150]}...")

        # Step 8: Database logging
        if self.enable_logging:
            try:
                logger.info(f"[STEP 8] Logging to database - Collection: {self.collection_name}")

                # Log query to query_history
                self.db.log_query(
                    collection_name=self.collection_name,
                    query=question,
                    k=k,
                    results_count=len(result["source_documents"]),
                    duration_ms=total_duration_ms
                )
                logger.debug("  ✓ Logged to query_history table")

                # Build full prompt with context for logging (reusing from Step 5)
                # Log prompt/response to prompts table
                self.db.save_prompt(
                    prompt=full_prompt_text,
                    response=result["result"],
                    model=f"{self.llm_provider}/{self.llm_model}",
                    tokens_used=None,  # LangChain doesn't provide this easily
                    duration_ms=llm_duration_ms,
                    metadata={
                        "collection": self.collection_name,
                        "session_id": self.session_id,
                        "k": k,
                        "sources_count": len(result["source_documents"])
                    }
                )
                logger.debug("  ✓ Logged to prompts table")

                # Save context if session_id is provided
                if self.session_id:
                    # Update session activity
                    self.db.update_session_activity(self.session_id)

                    # Save the query context
                    context_summary = f"Query: {question}\nSources retrieved: {len(result['source_documents'])}"
                    self.db.save_context(
                        session_id=self.session_id,
                        context=context_summary,
                        metadata={
                            "collection": self.collection_name,
                            "k": k,
                            "duration_ms": total_duration_ms
                        }
                    )
                    logger.debug(f"  ✓ Logged to contexts table (session: {self.session_id})")

                logger.info(f"[STEP 8] Database logging complete")

            except Exception as e:
                logger.error(f"[STEP 8] Failed to log query to database: {e}")

        # Step 9: Request complete
        logger.info(f"[STEP 9] Request complete - Total duration: {total_duration_ms}ms (Retrieval: {retrieval_duration_ms}ms, LLM: {llm_duration_ms}ms)")
        logger.info("=" * 80)

        return {
            "question": question,
            "answer": result["result"],
            "source_documents": result["source_documents"],
            "duration_ms": total_duration_ms
        }

    def chat(self, question: str, k: int = 4) -> str:
        """Simple chat interface that returns just the answer"""
        result = self.query(question, k=k)
        return result["answer"]


class SimpleRAG:
    """Simplified RAG interface for quick usage"""

    def __init__(
        self,
        store_type: str = "chroma",
        collection_name: str = "default",
        embedding_type: str = "huggingface",
        llm_model: str = "gemini-2.0-flash",
        llm_provider: str = "gemini",
        session_id: Optional[str] = None,
        db: Optional[AppDatabase] = None,
        enable_logging: bool = True
    ):
        self.collection_name = collection_name
        self.session_id = session_id

        # Initialize vector store
        self.vector_store = get_vector_store(
            store_type=store_type,
            collection_name=collection_name,
            embedding_type=embedding_type
        )

        # Initialize RAG pipeline
        self.rag = RAGPipeline(
            vector_store=self.vector_store,
            llm_model=llm_model,
            llm_provider=llm_provider,
            collection_name=collection_name,
            session_id=session_id,
            db=db,
            enable_logging=enable_logging
        )

    def add_file(self, file_path: str) -> None:
        """Add a document file to the knowledge base"""
        self.rag.add_documents_from_file(file_path)

    def add_texts(self, texts: List[str], metadatas: Optional[List[Dict]] = None) -> None:
        """Add text strings to the knowledge base"""
        self.rag.add_documents_from_text(texts, metadatas)

    def ask(self, question: str, k: int = 4) -> str:
        """Ask a question and get an answer"""
        return self.rag.chat(question, k=k)

    def ask_detailed(self, question: str, k: int = 4) -> Dict[str, Any]:
        """Ask a question and get detailed results including sources"""
        return self.rag.query(question, k=k)
