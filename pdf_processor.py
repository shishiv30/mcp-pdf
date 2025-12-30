"""PDF processing module: PDF → Text → Chunks."""
import re
from typing import List, Dict, Optional
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


class PDFProcessor:
    """Process PDF documents into structured chunks."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize PDF processor.
        
        Args:
            chunk_size: Size of each text chunk
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", ". ", " ", ""]
        )
    
    def extract_text(self, pdf_path: str) -> str:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        text_content = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    text_content.append(f"--- Page {page_num} ---\n{text}")
        
        return "\n\n".join(text_content)
    
    def detect_chapters(self, text: str) -> List[Dict[str, any]]:
        """
        Detect chapters/sections in the text.
        
        Args:
            text: Full text content
            
        Returns:
            List of chapter dictionaries with title and content
        """
        chapters = []
        
        # Common chapter patterns
        patterns = [
            r'^第[一二三四五六七八九十\d]+章[：:]\s*(.+?)$',
            r'^Chapter\s+\d+[：:]\s*(.+?)$',
            r'^第[一二三四五六七八九十\d]+节[：:]\s*(.+?)$',
            r'^Section\s+\d+[：:]\s*(.+?)$',
            r'^(\d+\.\s+[^\n]+)$',
            r'^([A-Z][^\n]{0,100})$',  # All caps titles
        ]
        
        lines = text.split('\n')
        current_chapter = {"title": "Introduction", "content": []}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line matches a chapter pattern
            is_chapter = False
            for pattern in patterns:
                match = re.match(pattern, line, re.MULTILINE)
                if match:
                    # Save previous chapter
                    if current_chapter["content"]:
                        chapters.append({
                            "title": current_chapter["title"],
                            "content": "\n".join(current_chapter["content"])
                        })
                    
                    # Start new chapter
                    current_chapter = {
                        "title": match.group(1) if match.groups() else line,
                        "content": []
                    }
                    is_chapter = True
                    break
            
            if not is_chapter:
                current_chapter["content"].append(line)
        
        # Add last chapter
        if current_chapter["content"]:
            chapters.append({
                "title": current_chapter["title"],
                "content": "\n".join(current_chapter["content"])
            })
        
        return chapters if chapters else [{"title": "Full Document", "content": text}]
    
    def split_into_chunks(self, text: str, metadata: Optional[Dict] = None) -> List[Document]:
        """
        Split text into chunks for embedding.
        
        Args:
            text: Text content to split
            metadata: Optional metadata to attach to chunks
            
        Returns:
            List of Document objects
        """
        # First detect chapters
        chapters = self.detect_chapters(text)
        
        all_chunks = []
        for chapter_idx, chapter in enumerate(chapters):
            # Split chapter content into chunks
            chunks = self.text_splitter.create_documents(
                [chapter["content"]],
                metadatas=[{
                    "chapter_title": chapter["title"],
                    "chapter_index": chapter_idx,
                    **(metadata or {})
                }]
            )
            all_chunks.extend(chunks)
        
        return all_chunks
    
    def process_pdf(self, pdf_path: str, metadata: Optional[Dict] = None) -> List[Document]:
        """
        Complete PDF processing pipeline.
        
        Args:
            pdf_path: Path to PDF file
            metadata: Optional metadata to attach to chunks
            
        Returns:
            List of Document objects ready for embedding
        """
        # Step 1: Extract text
        text = self.extract_text(pdf_path)
        
        # Step 2: Split into chunks with chapter detection
        chunks = self.split_into_chunks(text, metadata)
        
        # Add PDF path to metadata
        for chunk in chunks:
            chunk.metadata["pdf_path"] = pdf_path
            chunk.metadata["chunk_id"] = f"{pdf_path}_{chunks.index(chunk)}"
        
        return chunks

