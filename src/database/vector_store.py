"""
ClimateGenie Vector Store Module
Handles embedding generation and vector search using ChromaDB and Granite
"""

from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from loguru import logger
import numpy as np

try:
    from ibm_watsonx_ai.foundation_models import Embeddings
    from ibm_watsonx_ai.metanames import EmbedTextParamsMetaNames as EmbedParams
    WATSONX_AVAILABLE = True
except ImportError:
    logger.warning("IBM Watsonx AI not installed. Install with: pip install ibm-watsonx-ai")
    WATSONX_AVAILABLE = False

from config.settings import get_settings


class GraniteEmbeddings:
    """Generate embeddings using IBM Granite models"""
    
    def __init__(self):
        self.settings = get_settings()
        self.model = None
        
        if WATSONX_AVAILABLE:
            try:
                credentials = {
                    "url": self.settings.watsonx_url,
                    "apikey": self.settings.watsonx_api_key
                }
                
                self.model = Embeddings(
                    model_id=self.settings.granite_embedding_model,
                    credentials=credentials,
                    project_id=self.settings.watsonx_project_id
                )
                logger.info("Granite embeddings initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Granite embeddings: {str(e)}")
                raise
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        if not self.model:
            raise RuntimeError("Embeddings model not initialized")
        
        try:
            # Truncate text if too long (model limit is typically 512 tokens)
            max_chars = 2000  # Approximate token limit
            if len(text) > max_chars:
                text = text[:max_chars]
            
            result = self.model.embed_documents([text])
            return result[0]
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        if not self.model:
            raise RuntimeError("Embeddings model not initialized")
        
        try:
            # Truncate texts if needed
            max_chars = 2000
            truncated_texts = [t[:max_chars] if len(t) > max_chars else t for t in texts]
            
            # Batch processing
            batch_size = 10  # Process in batches to avoid API limits
            all_embeddings = []
            
            for i in range(0, len(truncated_texts), batch_size):
                batch = truncated_texts[i:i + batch_size]
                embeddings = self.model.embed_documents(batch)
                all_embeddings.extend(embeddings)
                logger.info(f"Embedded batch {i//batch_size + 1}/{(len(truncated_texts)-1)//batch_size + 1}")
            
            return all_embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise


class VectorStore:
    """Manage vector storage and semantic search using ChromaDB"""
    
    def __init__(self):
        self.settings = get_settings()
        self.embeddings = GraniteEmbeddings()
        self.client = None
        self.collection = None
        
        self._initialize_chroma()
    
    def _initialize_chroma(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Create persistent ChromaDB client
            self.client = chromadb.PersistentClient(
                path=self.settings.chroma_persist_dir,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.settings.chroma_collection_name,
                metadata={"description": "Climate adaptation documents and knowledge"}
            )
            
            logger.info(f"ChromaDB initialized. Collection: {self.settings.chroma_collection_name}")
            logger.info(f"Current document count: {self.collection.count()}")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {str(e)}")
            raise
    
    def add_documents(
        self,
        chunks: List[Dict[str, Any]],
        batch_size: int = 100
    ) -> int:
        """
        Add document chunks to vector store
        
        Args:
            chunks: List of document chunks with text and metadata
            batch_size: Number of chunks to process at once
            
        Returns:
            Number of chunks successfully added
        """
        logger.info(f"Adding {len(chunks)} document chunks to vector store...")
        
        total_added = 0
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            
            try:
                # Extract texts and IDs
                texts = [chunk["text"] for chunk in batch]
                ids = [chunk["chunk_id"] for chunk in batch]
                metadatas = [chunk["metadata"] for chunk in batch]
                
                # Generate embeddings
                logger.info(f"Generating embeddings for batch {i//batch_size + 1}...")
                embeddings = self.embeddings.embed_texts(texts)
                
                # Add to ChromaDB
                self.collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    documents=texts,
                    metadatas=metadatas
                )
                
                total_added += len(batch)
                logger.info(f"Added batch {i//batch_size + 1}/{(len(chunks)-1)//batch_size + 1} ({total_added}/{len(chunks)})")
                
            except Exception as e:
                logger.error(f"Error adding batch to vector store: {str(e)}")
                continue
        
        logger.info(f"Successfully added {total_added} chunks to vector store")
        return total_added
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Semantic search in vector store
        
        Args:
            query: Search query text
            n_results: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of search results with text, metadata, and relevance scores
        """
        try:
            # Generate query embedding
            query_embedding = self.embeddings.embed_text(query)
            
            # Perform search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filter_metadata,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "chunk_id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i],
                    "relevance_score": 1 / (1 + results["distances"][0][i])  # Convert distance to similarity
                })
            
            logger.info(f"Search completed. Found {len(formatted_results)} results for query: '{query[:50]}...'")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error during search: {str(e)}")
            raise
    
    def get_document_count(self) -> int:
        """Get total number of documents in vector store"""
        return self.collection.count()
    
    def reset_collection(self):
        """Delete all documents from collection (use with caution!)"""
        logger.warning("Resetting collection - all documents will be deleted!")
        self.client.delete_collection(self.settings.chroma_collection_name)
        self._initialize_chroma()
        logger.info("Collection reset complete")


class RetrievalAugmentedGeneration:
    """RAG implementation for context-aware responses"""
    
    def __init__(self):
        self.vector_store = VectorStore()
    
    def retrieve_context(
        self,
        query: str,
        n_results: int = 5,
        filter_by_type: Optional[str] = None
    ) -> tuple[List[str], List[Dict[str, Any]]]:
        """
        Retrieve relevant context for a query
        
        Args:
            query: User query
            n_results: Number of context chunks to retrieve
            filter_by_type: Optional document type filter
            
        Returns:
            Tuple of (context_texts, source_metadata)
        """
        # Build filter if document type specified
        filter_metadata = None
        if filter_by_type:
            filter_metadata = {"document_type": filter_by_type}
        
        # Search vector store
        results = self.vector_store.search(
            query=query,
            n_results=n_results,
            filter_metadata=filter_metadata
        )
        
        # Extract context texts and sources
        context_texts = [r["text"] for r in results]
        sources = [
            {
                "document": r["metadata"].get("document_name", "Unknown"),
                "type": r["metadata"].get("document_type", "Unknown"),
                "relevance": round(r["relevance_score"], 3)
            }
            for r in results
        ]
        
        return context_texts, sources
    
    def build_context_string(
        self,
        context_texts: List[str],
        max_length: int = 4000
    ) -> str:
        """
        Build formatted context string for LLM prompt
        
        Args:
            context_texts: List of context chunks
            max_length: Maximum total character length
            
        Returns:
            Formatted context string
        """
        context = "\n\n---\n\n".join(context_texts)
        
        # Truncate if too long
        if len(context) > max_length:
            context = context[:max_length] + "..."
        
        return context


def test_vector_store():
    """Test vector store functionality"""
    logger.info("Testing vector store...")
    
    # Create sample documents
    sample_docs = [
        {
            "chunk_id": "test_1",
            "text": "Climate change is causing increased drought frequency in East Africa, affecting agricultural productivity and food security.",
            "metadata": {
                "document_type": "vulnerability",
                "document_name": "East Africa Assessment",
                "region": "East Africa"
            }
        },
        {
            "chunk_id": "test_2",
            "text": "Drought-resistant crop varieties such as sorghum and millet are recommended adaptation strategies for semi-arid regions.",
            "metadata": {
                "document_type": "case_study",
                "document_name": "Adaptation Strategies",
                "region": "East Africa"
            }
        },
        {
            "chunk_id": "test_3",
            "text": "The Green Climate Fund provides financing for climate adaptation projects in developing countries, with emphasis on vulnerable communities.",
            "metadata": {
                "document_type": "funding_doc",
                "document_name": "GCF Guidelines",
                "funding_source": "GCF"
            }
        }
    ]
    
    # Initialize vector store
    store = VectorStore()
    
    # Add documents
    store.add_documents(sample_docs)
    
    # Test search
    query = "What crops are good for drought conditions in Africa?"
    results = store.search(query, n_results=2)
    
    logger.info(f"\nSearch query: {query}")
    logger.info("Results:")
    for i, result in enumerate(results, 1):
        logger.info(f"{i}. Score: {result['relevance_score']:.3f}")
        logger.info(f"   Text: {result['text'][:100]}...")
        logger.info(f"   Source: {result['metadata'].get('document_name')}")


if __name__ == "__main__":
    test_vector_store()
