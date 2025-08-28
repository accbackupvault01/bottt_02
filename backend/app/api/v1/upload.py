from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List
import logging

from app.core.config import settings
from app.models.schemas import PDFUploadResponse, ErrorResponse
from app.services.pdf_service import PDFService
from app.services.vector_service import VectorService
from app.utils.validators import InputValidator
from app.core.security import sanitize_filename, validate_file_type

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
pdf_service = PDFService(settings.upload_dir)
vector_service = VectorService(settings.chroma_persist_directory)

@router.post("/upload-pdf", response_model=PDFUploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process a PDF file for the knowledge base"""
    
    # Get file size
    file_content = await file.read()
    file_size = len(file_content)
    
    # Validate file upload
    validation_result = InputValidator.validate_file_upload(
        file.filename, 
        file_size, 
        settings.max_file_size
    )
    if not validation_result["valid"]:
        raise HTTPException(
            status_code=400,
            detail=f"File validation failed: {', '.join(validation_result['errors'])}"
        )
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.filename)
    
    # Validate file type
    if not validate_file_type(safe_filename, ['pdf']):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    
    try:
        
        # Validate file
        validation_result = pdf_service.validate_pdf_file(file_content, settings.max_file_size)
        if not validation_result["valid"]:
            raise HTTPException(
                status_code=400,
                detail=validation_result["error"]
            )
        
        # Extract text from PDF
        extraction_result = await pdf_service.extract_text_from_pdf(file_content, file.filename)
        
        if not extraction_result["success"]:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from PDF: {extraction_result.get('error', 'Unknown error')}"
            )
        
        # Chunk the text
        chunks = pdf_service.chunk_text(extraction_result["full_text"])
        
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text content found in the PDF file"
            )
        
        # Add chunks to vector database
        vector_result = await vector_service.add_document_chunks(
            file_id=extraction_result["file_id"],
            filename=file.filename,
            chunks=chunks
        )
        
        if not vector_result["success"]:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to add document to knowledge base: {vector_result.get('error', 'Unknown error')}"
            )
        
        logger.info(f"Successfully processed PDF: {file.filename}")
        
        return PDFUploadResponse(
            filename=file.filename,
            file_id=extraction_result["file_id"],
            pages_processed=extraction_result["pages_processed"],
            chunks_created=len(chunks),
            message=f"Successfully processed {file.filename} with {len(chunks)} text chunks"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing PDF upload: {e}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing the PDF"
        )

@router.get("/documents")
async def list_documents():
    """List all documents in the knowledge base"""
    try:
        documents = await vector_service.list_documents()
        total_chunks = await vector_service.get_document_count()
        
        return {
            "documents": documents,
            "total_documents": len(documents),
            "total_chunks": total_chunks
        }
        
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve document list"
        )

@router.delete("/documents/{file_id}")
async def delete_document(file_id: str):
    """Delete a document from the knowledge base"""
    try:
        result = await vector_service.delete_document(file_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=404,
                detail=result.get("error", "Document not found")
            )
        
        return {
            "message": f"Successfully deleted document with {result['chunks_deleted']} chunks",
            "file_id": file_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )

@router.post("/search")
async def search_documents(query: str, limit: int = 5):
    """Search documents in the knowledge base"""
    try:
        # Validate search query
        query_validation = InputValidator.validate_search_query(query)
        if not query_validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid search query: {', '.join(query_validation['errors'])}"
            )
        
        # Use sanitized query
        sanitized_query = query_validation["sanitized_query"]
        
        results = await vector_service.search_documents(sanitized_query, n_results=limit)
        
        if not results["success"]:
            raise HTTPException(
                status_code=500,
                detail=results.get("error", "Search failed")
            )
        
        return {
            "query": query,
            "results": results["results"],
            "total_found": results.get("total_found", 0)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(
            status_code=500,
            detail="Search operation failed"
        )