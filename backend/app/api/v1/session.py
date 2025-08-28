from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from app.core.config import settings
from app.models.schemas import SessionCreate, SessionResponse
from app.services.session_service import SessionService

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize session service
session_service = SessionService(settings.redis_url)

@router.post("/sessions", response_model=SessionResponse)
async def create_session(session_data: SessionCreate):
    """Create a new chat session"""
    try:
        result = await session_service.create_session(session_data.user_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create session: {result.get('error', 'Unknown error')}"
            )
        
        return SessionResponse(
            session_id=result["session_id"],
            created_at=result["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to create session"
        )

@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session information"""
    try:
        session_data = await session_service.get_session(session_id)
        
        if not session_data:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        return session_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve session"
        )

@router.get("/sessions/{session_id}/messages")
async def get_session_messages(
    session_id: str,
    limit: int = Query(20, ge=1, le=100, description="Number of messages to retrieve")
):
    """Get messages for a session"""
    try:
        # Validate session exists
        session_data = await session_service.get_session(session_id)
        if not session_data:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        messages = await session_service.get_session_messages(session_id, limit)
        
        return {
            "session_id": session_id,
            "messages": messages,
            "total_messages": len(messages)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session messages: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve session messages"
        )

@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session and all its messages"""
    try:
        # Check if session exists
        session_data = await session_service.get_session(session_id)
        if not session_data:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        success = await session_service.delete_session(session_id)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete session"
            )
        
        return {
            "message": "Session deleted successfully",
            "session_id": session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete session"
        )

@router.post("/sessions/cleanup")
async def cleanup_expired_sessions():
    """Clean up expired sessions (admin endpoint)"""
    try:
        cleaned_count = await session_service.cleanup_expired_sessions()
        
        return {
            "message": f"Cleaned up {cleaned_count} expired sessions",
            "cleaned_sessions": cleaned_count
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up sessions: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to cleanup expired sessions"
        )