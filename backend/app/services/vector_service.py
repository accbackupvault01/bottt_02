import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import logging
import uuid

logger = logging.getLogger(__name__)

class VectorService:
    def __init__(self, persist_directory: str):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection_name = "healthcare_documents"
        self.collection = self._get_or_create_collection()
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def _get_or_create_collection(self):
        """Get or create the document collection"""
        try:
            return self.client.get_collection(name=self.collection_name)
        except Exception:
            return self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Healthcare document embeddings"}
            )
    
    async def add_document_chunks(self, file_id: str, filename: str, chunks: List[str]) -> Dict[str, Any]:
        """Add document chunks to the vector database"""
        try:
            if not chunks:
                return {"success": False, "error": "No chunks to add"}
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(chunks).tolist()
            
            # Create unique IDs for each chunk
            chunk_ids = [f"{file_id}_chunk_{i}" for i in range(len(chunks))]
            
            # Create metadata for each chunk
            metadatas = [
                {
                    "file_id": file_id,
                    "filename": filename,
                    "chunk_index": i,
                    "chunk_length": len(chunk)
                }
                for i, chunk in enumerate(chunks)
            ]
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            logger.info(f"Added {len(chunks)} chunks for file {filename}")
            return {
                "success": True,
                "chunks_added": len(chunks),
                "file_id": file_id
            }
            
        except Exception as e:
            logger.error(f"Error adding document chunks: {e}")
            return {"success": False, "error": str(e)}
    
    async def search_documents(self, query: str, n_results: int = 5, min_similarity: float = 0.3) -> Dict[str, Any]:
        """Search for relevant document chunks"""
        try:
            if not query.strip():
                return {"success": False, "error": "Empty query"}
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()
            
            # Search the collection
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            if not results["documents"] or not results["documents"][0]:
                return {
                    "success": True,
                    "results": [],
                    "message": "No relevant documents found"
                }
            
            # Process results
            processed_results = []
            for i, (doc, metadata, distance) in enumerate(zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )):
                # Convert distance to similarity score (lower distance = higher similarity)
                similarity = 1 - distance
                
                if similarity >= min_similarity:
                    processed_results.append({
                        "document": doc,
                        "metadata": metadata,
                        "similarity": similarity,
                        "rank": i + 1
                    })
            
            return {
                "success": True,
                "results": processed_results,
                "total_found": len(processed_results)
            }
            
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_document_count(self) -> int:
        """Get the total number of document chunks in the database"""
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Error getting document count: {e}")
            return 0
    
    async def delete_document(self, file_id: str) -> Dict[str, Any]:
        """Delete all chunks for a specific document"""
        try:
            # Get all chunk IDs for this file
            results = self.collection.get(
                where={"file_id": file_id},
                include=["metadatas"]
            )
            
            if not results["ids"]:
                return {"success": False, "error": "Document not found"}
            
            # Delete all chunks for this file
            self.collection.delete(ids=results["ids"])
            
            return {
                "success": True,
                "chunks_deleted": len(results["ids"]),
                "file_id": file_id
            }
            
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return {"success": False, "error": str(e)}
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the database"""
        try:
            results = self.collection.get(include=["metadatas"])
            
            # Group by file_id to get unique documents
            documents = {}
            for metadata in results["metadatas"]:
                file_id = metadata["file_id"]
                if file_id not in documents:
                    documents[file_id] = {
                        "file_id": file_id,
                        "filename": metadata["filename"],
                        "chunk_count": 0
                    }
                documents[file_id]["chunk_count"] += 1
            
            return list(documents.values())
            
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            return []