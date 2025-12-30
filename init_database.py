"""Initialize database from PDF document."""
import sys
from pathlib import Path
from typing import Optional
from pdf_processor import PDFProcessor
from embedding_service import EmbeddingService
from opensearch_client import OpenSearchClient
from config import Config


def init_database(pdf_path: Optional[str] = None):
    """
    Initialize AI-ready database from PDF.
    
    Pipeline:
    1. PDF → Text
    2. 分章节 + 分段 + Chunk
    3. 生成 Embedding
    4. 写入 OpenSearch
    
    Args:
        pdf_path: Path to PDF file (uses config if not provided)
    """
    pdf_path = pdf_path or Config.PDF_PATH or "./data.pdf"
    
    # Convert relative path to absolute if needed
    pdf_path = str(Path(pdf_path).resolve())
    
    if not Path(pdf_path).exists():
        raise ValueError(f"PDF file not found: {pdf_path}")
    
    print(f"📄 Processing PDF: {pdf_path}")
    
    # Step 1 & 2: PDF → Text → Chunks
    print("📝 Extracting text and creating chunks...")
    processor = PDFProcessor(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP
    )
    chunks = processor.process_pdf(pdf_path)
    print(f"✅ Created {len(chunks)} chunks")
    
    # Step 3: Generate Embeddings
    print("🔢 Generating embeddings...")
    embedding_service = EmbeddingService()
    
    texts = [chunk.page_content for chunk in chunks]
    
    # Batch processing to handle rate limits and quota
    batch_size = 50  # Process 50 chunks at a time
    embeddings = []
    
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(texts) + batch_size - 1) // batch_size
        
        print(f"   Processing batch {batch_num}/{total_batches} ({len(batch_texts)} chunks)...")
        try:
            batch_embeddings = embedding_service.generate_embeddings_batch(batch_texts)
            embeddings.extend(batch_embeddings)
            print(f"   ✅ Batch {batch_num} completed")
        except Exception as e:
            print(f"   ❌ Error in batch {batch_num}: {e}")
            print(f"   ⚠️  You can retry later - processed {len(embeddings)}/{len(texts)} chunks so far")
            raise
    
    print(f"✅ Generated {len(embeddings)} embeddings")
    
    # Prepare documents for indexing
    documents = []
    for chunk, embedding in zip(chunks, embeddings):
        documents.append({
            "chunk_id": chunk.metadata.get("chunk_id"),
            "text": chunk.page_content,
            "embedding": embedding,
            "metadata": chunk.metadata
        })
    
    # Step 4: Write to OpenSearch
    print("💾 Writing to OpenSearch...")
    opensearch_client = OpenSearchClient()
    success = opensearch_client.index_documents(documents)
    
    if success:
        print("✅ Successfully indexed all documents")
        stats = opensearch_client.get_index_stats()
        print(f"📊 Index stats: {stats['document_count']} documents in index '{stats['index_name']}'")
    else:
        print("⚠️ Some documents failed to index")
    
    return success


if __name__ == "__main__":
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        init_database(pdf_path)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

