from fastapi import APIRouter, HTTPException, Query
from typing import List
import logging

from app.core.config import settings
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chat_service import ChatService
from app.services.vector_service import VectorService
from app.services.gemini_service import GeminiService
from app.services.session_service import SessionService
from app.utils.validators import InputValidator, SecurityValidator

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
vector_service = VectorService(settings.chroma_persist_directory)
gemini_service = GeminiService(settings.gemini_api_key)
session_service = SessionService(settings.redis_url)
chat_service = ChatService(vector_service, gemini_service, session_service)

@router.post("/chat", response_model=ChatResponse)
async def chat(chat_request: ChatRequest):
    """Process a chat message and return AI response"""
    try:
        # Validate message content
        message_validation = InputValidator.validate_message_content(chat_request.message)
        if not message_validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid message: {', '.join(message_validation['errors'])}"
            )
        
        # Security validation
        security_check = SecurityValidator.validate_content_security(chat_request.message)
        if not security_check["safe"]:
            logger.warning(f"Security issue detected in message: {security_check['issues']}")
            raise HTTPException(
                status_code=400,
                detail="Message contains potentially harmful content"
            )
        
        # Validate session ID
        session_validation = InputValidator.validate_session_id(chat_request.session_id)
        if not session_validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid session ID: {', '.join(session_validation['errors'])}"
            )
        
        # Validate patient age if provided
        if chat_request.patient_age is not None:
            age_validation = InputValidator.validate_patient_age(chat_request.patient_age)
            if not age_validation["valid"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid patient age: {', '.join(age_validation['errors'])}"
                )
        
        # Validate session
        is_valid_session = await chat_service.validate_session(chat_request.session_id)
        if not is_valid_session:
            raise HTTPException(
                status_code=404,
                detail="Session not found. Please create a new session."
            )
        
        # Process the chat message
        response = await chat_service.process_chat_message(chat_request)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to process chat message"
        )

@router.get("/chat/{session_id}/history")
async def get_chat_history(
    session_id: str,
    limit: int = Query(20, ge=1, le=100, description="Number of messages to retrieve")
):
    """Get chat history for a session"""
    try:
        # Validate session
        is_valid_session = await chat_service.validate_session(session_id)
        if not is_valid_session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        history = await chat_service.get_chat_history(session_id, limit)
        
        return {
            "session_id": session_id,
            "messages": history,
            "total_messages": len(history)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve chat history"
        )

@router.get("/system/stats")
async def get_system_stats():
    """Get system statistics and health information"""
    try:
        stats = await chat_service.get_system_stats()
        
        # Add API key validation status
        api_key_valid = gemini_service.validate_api_key()
        stats["gemini_api_status"] = "connected" if api_key_valid else "disconnected"
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve system statistics"
        )

@router.post("/system/validate")
async def validate_system():
    """Validate system components and configuration"""
    try:
        validation_results = {
            "gemini_api": False,
            "vector_database": False,
            "session_storage": False,
            "overall_status": "unhealthy"
        }
        
        # Test Gemini API
        try:
            validation_results["gemini_api"] = gemini_service.validate_api_key()
        except Exception as e:
            logger.error(f"Gemini API validation failed: {e}")
        
        # Test Vector Database
        try:
            count = await vector_service.get_document_count()
            validation_results["vector_database"] = True
        except Exception as e:
            logger.error(f"Vector database validation failed: {e}")
        
        # Test Session Storage
        try:
            test_session = await session_service.create_session()
            if test_session["success"]:
                await session_service.delete_session(test_session["session_id"])
                validation_results["session_storage"] = True
        except Exception as e:
            logger.error(f"Session storage validation failed: {e}")
        
        # Overall status
        if all(validation_results[key] for key in ["gemini_api", "vector_database", "session_storage"]):
            validation_results["overall_status"] = "healthy"
        
        return validation_results
        
    except Exception as e:
        logger.error(f"Error validating system: {e}")
        raise HTTPException(
            status_code=500,
            detail="System validation failed"
        )