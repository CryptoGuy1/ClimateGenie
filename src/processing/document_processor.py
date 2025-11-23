"""
ClimateGenie Document Processing Module
Handles PDF extraction, chunking, and embedding generation using Docling
"""

import os
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import hashlib
from loguru import logger

# Document processing
try:
    from docling.document_converter import DocumentConverter
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
except ImportError:
    logger.warning("Docling not installed. Install with: pip install docling")
    DocumentConverter = None

from config.settings import get_settings


class DocumentProcessor:
    """Process documents using Docling and prepare for vectorization"""
    
    def __init__(self):
        self.settings = get_settings()
        self.converter = None
        if DocumentConverter:
            # Configure Docling with optimized settings
            pipeline_options = PdfPipelineOptions()
            pipeline_options.do_table_structure = True  # Extract tables
            pipeline_options.do_ocr = False  # Skip OCR for speed (enable if needed)
            
            self.converter = DocumentConverter(
                allowed_formats=[InputFormat.PDF, InputFormat.DOCX],
                pipeline_options=pipeline_options
            )
    
    def process_document(
        self, 
        file_path: str,
        document_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a single document and extract structured content
        
        Args:
            file_path: Path to the document file
            document_type: Type of document (ipcc_report, nap, funding_doc, etc.)
            metadata: Additional metadata to attach
            
        Returns:
            Dict containing processed document data
        """
        try:
            logger.info(f"Processing document: {file_path}")
            
            if not self.converter:
                raise RuntimeError("Docling is not properly installed")
            
            # Convert document
            result = self.converter.convert(file_path)
            
            # Extract content
            doc_data = {
                "file_path": file_path,
                "file_name": os.path.basename(file_path),
                "document_id": self._generate_doc_id(file_path),
                "document_type": document_type or "unknown",
                "processed_at": datetime.utcnow().isoformat(),
                "metadata": metadata or {},
                "content": []
            }
            
            # Process pages and extract text
            full_text = []
            for page_num, page in enumerate(result.document.pages, 1):
                page_text = page.text
                full_text.append(page_text)
                
                # Store page-level content
                doc_data["content"].append({
                    "page_number": page_num,
                    "text": page_text,
                    "tables": self._extract_tables(page),
                    "figures": self._extract_figures(page)
                })
            
            # Store full document text
            doc_data["full_text"] = "\n\n".join(full_text)
            doc_data["page_count"] = len(result.document.pages)
            doc_data["word_count"] = len(doc_data["full_text"].split())
            
            # Extract metadata from document if available
            if hasattr(result.document, 'metadata'):
                doc_data["metadata"].update({
                    "title": getattr(result.document.metadata, 'title', ''),
                    "author": getattr(result.document.metadata, 'author', ''),
                    "creation_date": getattr(result.document.metadata, 'creation_date', '')
                })
            
            logger.info(f"Successfully processed: {file_path} ({doc_data['page_count']} pages, {doc_data['word_count']} words)")
            return doc_data
            
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            raise
    
    def _extract_tables(self, page) -> List[Dict[str, Any]]:
        """Extract tables from a page"""
        tables = []
        if hasattr(page, 'tables'):
            for table in page.tables:
                tables.append({
                    "data": table.data if hasattr(table, 'data') else [],
                    "caption": table.caption if hasattr(table, 'caption') else ""
                })
        return tables
    
    def _extract_figures(self, page) -> List[Dict[str, Any]]:
        """Extract figures/images from a page"""
        figures = []
        if hasattr(page, 'figures'):
            for fig in page.figures:
                figures.append({
                    "caption": fig.caption if hasattr(fig, 'caption') else "",
                    "bbox": fig.bbox if hasattr(fig, 'bbox') else None
                })
        return figures
    
    def _generate_doc_id(self, file_path: str) -> str:
        """Generate unique document ID based on file path"""
        return hashlib.md5(file_path.encode()).hexdigest()
    
    def chunk_document(
        self,
        document_data: Dict[str, Any],
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunk document into smaller pieces for embedding
        
        Args:
            document_data: Processed document data
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of chunks with metadata
        """
        chunk_size = chunk_size or self.settings.chunk_size
        chunk_overlap = chunk_overlap or self.settings.chunk_overlap
        
        full_text = document_data["full_text"]
        chunks = []
        
        # Simple chunking by character count with overlap
        start = 0
        chunk_index = 0
        
        while start < len(full_text):
            end = start + chunk_size
            chunk_text = full_text[start:end]
            
            # Try to break at sentence boundaries
            if end < len(full_text):
                # Look for sentence ending in last 100 chars
                last_period = chunk_text.rfind('. ')
                if last_period > chunk_size - 200:
                    end = start + last_period + 2
                    chunk_text = full_text[start:end]
            
            chunks.append({
                "chunk_id": f"{document_data['document_id']}_chunk_{chunk_index}",
                "document_id": document_data["document_id"],
                "document_name": document_data["file_name"],
                "chunk_index": chunk_index,
                "text": chunk_text.strip(),
                "char_start": start,
                "char_end": end,
                "metadata": {
                    **document_data["metadata"],
                    "document_type": document_data["document_type"],
                    "source_file": document_data["file_path"]
                }
            })
            
            # Move start position with overlap
            start = end - chunk_overlap
            chunk_index += 1
        
        logger.info(f"Created {len(chunks)} chunks from document: {document_data['file_name']}")
        return chunks


class DocumentLoader:
    """Load and manage document processing workflows"""
    
    def __init__(self):
        self.processor = DocumentProcessor()
        self.settings = get_settings()
    
    def process_directory(
        self,
        directory_path: str,
        document_type: Optional[str] = None,
        recursive: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Process all documents in a directory
        
        Args:
            directory_path: Path to directory containing documents
            document_type: Default document type for all files
            recursive: Whether to process subdirectories
            
        Returns:
            List of processed documents
        """
        path = Path(directory_path)
        if not path.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        # Find all PDF and DOCX files
        if recursive:
            pdf_files = list(path.rglob("*.pdf"))
            docx_files = list(path.rglob("*.docx"))
        else:
            pdf_files = list(path.glob("*.pdf"))
            docx_files = list(path.glob("*.docx"))
        
        all_files = pdf_files + docx_files
        logger.info(f"Found {len(all_files)} documents in {directory_path}")
        
        processed_docs = []
        for file_path in all_files:
            try:
                doc_data = self.processor.process_document(
                    str(file_path),
                    document_type=document_type
                )
                processed_docs.append(doc_data)
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {str(e)}")
                continue
        
        logger.info(f"Successfully processed {len(processed_docs)}/{len(all_files)} documents")
        return processed_docs
    
    def process_and_chunk(
        self,
        file_path: str,
        document_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Process a document and return chunks ready for embedding
        
        Args:
            file_path: Path to document
            document_type: Type of document
            metadata: Additional metadata
            
        Returns:
            List of document chunks
        """
        doc_data = self.processor.process_document(file_path, document_type, metadata)
        chunks = self.processor.chunk_document(doc_data)
        return chunks


def test_document_processing():
    """Test document processing functionality"""
    logger.info("Testing document processing...")
    
    # Check if test documents exist
    test_dir = Path("data/raw")
    if not test_dir.exists():
        logger.warning("No test documents found in data/raw/")
        return
    
    loader = DocumentLoader()
    
    # Process a single document if available
    pdf_files = list(test_dir.glob("*.pdf"))
    if pdf_files:
        test_file = str(pdf_files[0])
        logger.info(f"Processing test file: {test_file}")
        
        chunks = loader.process_and_chunk(test_file, document_type="test")
        logger.info(f"Generated {len(chunks)} chunks")
        logger.info(f"Sample chunk: {chunks[0]['text'][:200]}...")
    else:
        logger.info("No PDF files found for testing")


if __name__ == "__main__":
    test_document_processing()
