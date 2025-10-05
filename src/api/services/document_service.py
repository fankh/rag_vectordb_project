"""Document service for processing documents from various sources"""

import os
import tempfile
import requests
from bs4 import BeautifulSoup
import html2text
from typing import Dict, List, Optional, Tuple
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from ...rag_pipeline import SimpleRAG


class DocumentService:
    """Service for document processing operations"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def add_texts(
        self,
        rag: SimpleRAG,
        texts: List[str],
        metadatas: Optional[List[Dict]] = None,
        chunk_size: int = 1000
    ) -> Tuple[int, int, str]:
        """
        Add text documents to RAG
        Returns: (documents_added, estimated_chunks, message)
        """
        rag.add_texts(texts, metadatas)

        # Estimate chunks
        total_chars = sum(len(text) for text in texts)
        estimated_chunks = max(len(texts), total_chars // chunk_size)

        return len(texts), estimated_chunks, f"Added {len(texts)} text document(s)"

    def add_file(
        self,
        rag: SimpleRAG,
        file_content: bytes,
        filename: str,
        chunk_size: int = 1000
    ) -> Tuple[int, int, str]:
        """
        Add file to RAG
        Returns: (documents_added, estimated_chunks, message)
        """
        # Get file extension
        file_ext = os.path.splitext(filename)[1].lower()
        allowed_extensions = {".txt", ".pdf", ".docx", ".md"}

        if file_ext not in allowed_extensions:
            raise ValueError(f"Unsupported file type: {file_ext}. Allowed: {allowed_extensions}")

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            tmp_file.write(file_content)
            tmp_file_path = tmp_file.name

        try:
            # Add file to RAG
            rag.add_file(tmp_file_path)

            # Estimate chunks
            estimated_chunks = max(1, len(file_content) // chunk_size)

            return 1, estimated_chunks, f"Added file '{filename}'"
        finally:
            # Clean up temporary file
            try:
                os.unlink(tmp_file_path)
            except:
                pass

    def add_url(
        self,
        rag: SimpleRAG,
        url: str,
        chunk_size: int = 1000
    ) -> Tuple[int, int, str]:
        """
        Fetch URL content and add to RAG
        Returns: (documents_added, estimated_chunks, message)
        """
        # Fetch the webpage
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Parse HTML and extract text
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()

        # Convert HTML to markdown/text
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = True
        text_content = h.handle(str(soup))

        # Get page title
        title = soup.find('title').get_text() if soup.find('title') else url

        # Create document with metadata
        full_text = f"# {title}\n\nSource: {url}\n\n{text_content}"

        # Add document
        rag.add_texts([full_text], [{"source": url, "title": title}])

        # Estimate chunks
        estimated_chunks = max(1, len(full_text) // chunk_size)

        # Save as PDF for reference
        pdf_path = self._save_url_as_pdf(url, title, text_content)

        return 1, estimated_chunks, f"Added URL '{url}' (saved PDF: {pdf_path})"

    def _save_url_as_pdf(self, url: str, title: str, text_content: str) -> str:
        """Save URL content as PDF to data directory"""
        # Create safe filename from URL
        safe_filename = "".join(c if c.isalnum() else "_" for c in url[:100])
        pdf_path = os.path.join(self.data_dir, f"{safe_filename}.pdf")

        # Save as PDF using reportlab
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Add title
        story.append(Paragraph(title, styles['Title']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"Source: {url}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Add content paragraphs
        for line in text_content.split('\n'):
            line = line.strip()
            if line:
                try:
                    story.append(Paragraph(line, styles['Normal']))
                    story.append(Spacer(1, 0.1*inch))
                except:
                    # Skip lines that cause issues
                    pass

        doc.build(story)
        return pdf_path
