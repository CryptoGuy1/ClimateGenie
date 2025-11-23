#!/usr/bin/env python3
"""
Document Processing Script
Process climate documents and add them to the vector store
"""

import sys
from pathlib import Path
import argparse
from loguru import logger

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.processing.document_processor import DocumentLoader, DocumentProcessor
from src.database.vector_store import VectorStore


def process_directory(
    directory: str,
    document_type: str = None,
    recursive: bool = True
):
    """
    Process all documents in a directory
    
    Args:
        directory: Path to directory containing documents
        document_type: Type of documents (ipcc_report, nap, funding_doc, etc.)
        recursive: Whether to process subdirectories
    """
    logger.info(f"Processing documents in: {directory}")
    logger.info(f"Document type: {document_type or 'auto-detect'}")
    logger.info(f"Recursive: {recursive}")
    logger.info("")
    
    # Initialize loader and vector store
    loader = DocumentLoader()
    vector_store = VectorStore()
    
    try:
        # Process documents
        logger.info("Step 1: Processing documents with Docling...")
        processed_docs = loader.process_directory(
            directory,
            document_type=document_type,
            recursive=recursive
        )
        
        if not processed_docs:
            logger.warning("No documents were processed")
            return
        
        logger.info(f"Successfully processed {len(processed_docs)} documents")
        logger.info("")
        
        # Chunk documents
        logger.info("Step 2: Chunking documents...")
        all_chunks = []
        
        for doc in processed_docs:
            chunks = loader.processor.chunk_document(doc)
            all_chunks.extend(chunks)
            logger.info(f"  {doc['file_name']}: {len(chunks)} chunks")
        
        logger.info(f"Total chunks: {len(all_chunks)}")
        logger.info("")
        
        # Add to vector store
        logger.info("Step 3: Adding to vector store...")
        added_count = vector_store.add_documents(all_chunks)
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("✓ Processing Complete!")
        logger.info("=" * 60)
        logger.info(f"Documents processed: {len(processed_docs)}")
        logger.info(f"Chunks created: {len(all_chunks)}")
        logger.info(f"Chunks added to vector store: {added_count}")
        logger.info(f"Total documents in store: {vector_store.get_document_count()}")
        logger.info("")
        
    except Exception as e:
        logger.error(f"Error during processing: {str(e)}")
        raise


def process_single_file(
    file_path: str,
    document_type: str = None
):
    """
    Process a single document file
    
    Args:
        file_path: Path to document file
        document_type: Type of document
    """
    logger.info(f"Processing file: {file_path}")
    logger.info(f"Document type: {document_type or 'auto-detect'}")
    logger.info("")
    
    loader = DocumentLoader()
    vector_store = VectorStore()
    
    try:
        # Process and chunk
        logger.info("Processing document...")
        chunks = loader.process_and_chunk(
            file_path,
            document_type=document_type
        )
        
        logger.info(f"Created {len(chunks)} chunks")
        logger.info("")
        
        # Add to vector store
        logger.info("Adding to vector store...")
        added_count = vector_store.add_documents(chunks)
        
        logger.info("")
        logger.info("✓ File processed successfully!")
        logger.info(f"Chunks added: {added_count}")
        logger.info(f"Total documents in store: {vector_store.get_document_count()}")
        logger.info("")
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        raise


def list_documents():
    """List current documents in vector store"""
    vector_store = VectorStore()
    count = vector_store.get_document_count()
    
    logger.info(f"Total documents in vector store: {count}")


def reset_vector_store():
    """Reset the vector store (CAUTION: Deletes all data)"""
    logger.warning("⚠️  WARNING: This will delete ALL documents from the vector store!")
    response = input("Are you sure? Type 'YES' to confirm: ")
    
    if response == "YES":
        vector_store = VectorStore()
        vector_store.reset_collection()
        logger.info("✓ Vector store reset complete")
    else:
        logger.info("Reset cancelled")


def main():
    parser = argparse.ArgumentParser(
        description="Process climate documents for ClimateGenie"
    )
    
    parser.add_argument(
        "path",
        nargs="?",
        help="Path to file or directory to process"
    )
    
    parser.add_argument(
        "--type",
        choices=[
            "ipcc_report",
            "nap",
            "funding_doc",
            "vulnerability",
            "case_study",
            "scientific_paper",
            "policy_doc"
        ],
        help="Document type"
    )
    
    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Don't process subdirectories"
    )
    
    parser.add_argument(
        "--list",
        action="store_true",
        help="List current documents in vector store"
    )
    
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset vector store (WARNING: Deletes all data)"
    )
    
    args = parser.parse_args()
    
    try:
        if args.list:
            list_documents()
        
        elif args.reset:
            reset_vector_store()
        
        elif args.path:
            path = Path(args.path)
            
            if not path.exists():
                logger.error(f"Path not found: {args.path}")
                sys.exit(1)
            
            if path.is_file():
                process_single_file(
                    str(path),
                    document_type=args.type
                )
            else:
                process_directory(
                    str(path),
                    document_type=args.type,
                    recursive=not args.no_recursive
                )
        
        else:
            # Default: process data/raw/
            default_path = project_root / "data" / "raw"
            if default_path.exists():
                logger.info("No path specified, processing data/raw/")
                process_directory(
                    str(default_path),
                    recursive=True
                )
            else:
                parser.print_help()
        
    except KeyboardInterrupt:
        logger.info("\nProcessing cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Processing failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
