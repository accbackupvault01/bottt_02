from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from app.services.vector_service import VectorService
from app.services.gemini_service import GeminiService
from app.services.session_service import SessionService
from app.models.schemas import ChatMessage, ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, vector_service: VectorService, gemini_service: GeminiService, session_service: SessionService):
        self.vector_service = vector_service
        self.gemini_service = gemini_service
        self.session_service = session_service
    
    async def process_chat_message(self, chat_request: ChatRequest) -> ChatResponse:
        """Process a chat message and generate a response"""
        try:
            # Update session activity
            await self.session_service.update_session_activity(chat_request.session_id)
            
            # Search for relevant documents
            search_results = await self.vector_service.search_documents(
                query=chat_request.message,
                n_results=5,
                min_similarity=0.3
            )
            
            context = ""
            sources = []
            is_fallback = True
            
            if search_results["success"] and search_results["results"]:
                # Build context from relevant documents
                context_parts = []
                for result in search_results["results"][:3]:  # Use top 3 results
                    context_parts.append(result["document"])
                    filename = result["metadata"]["filename"]
                    page_info = f"Page {result['metadata'].get('chunk_index', 'N/A')}"
                    source = f"{filename} ({page_info})"
                    if source not in sources:
                        sources.append(source)
                
                context = "\n\n".join(context_parts)
                is_fallback = False
                
                logger.info(f"Found {len(search_results['results'])} relevant documents for query")
            
            # Generate AI response
            if context:
                ai_response = await self.gemini_service.generate_response(
                    query=chat_request.message,
                    patient_age=chat_request.patient_age,
                    context=context
                )
            else:
                ai_response = await self.gemini_service.generate_fallback_response(
                    query=chat_request.message,
                    patient_age=chat_request.patient_age
                )
                is_fallback = True
            
            if not ai_response["success"]:
                # Fallback to a generic response if AI fails
                response_text = (
                    "I apologize, but I'm having trouble generating a response right now. "
                    "Please consult with a healthcare professional for medical advice and information."
                )
            else:
                response_text = ai_response["response"]
            
            # Create chat message record
            chat_message = ChatMessage(
                session_id=chat_request.session_id,
                user_message=chat_request.message,
                bot_response=response_text,
                patient_age=chat_request.patient_age,
                sources=sources,
                is_fallback=is_fallback
            )
            
            # Store message in session
            await self.session_service.add_message(
                session_id=chat_request.session_id,
                message_data=chat_message.dict()
            )
            
            # Return response
            return ChatResponse(
                message=response_text,
                sources=sources,
                is_fallback=is_fallback
            )
            
        except Exception as e:
            logger.error(f"Error processing chat message: {e}")
            return ChatResponse(
                message="I apologize, but I encountered an error while processing your request. Please try again or consult with a healthcare professional.",
                sources=[],
                is_fallback=True
            )
    
    async def get_chat_history(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get chat history for a session"""
        try:
            messages = await self.session_service.get_session_messages(session_id, limit)
            
            # Format messages for frontend
            formatted_messages = []
            for msg in messages:
                formatted_messages.append({
                    "id": msg.get("id"),
                    "user_message": msg.get("user_message"),
                    "bot_response": msg.get("bot_response"),
                    "sources": msg.get("sources", []),
                    "timestamp": msg.get("timestamp"),
                    "is_fallback": msg.get("is_fallback", False),
                    "patient_age": msg.get("patient_age")
                })
            
            return formatted_messages
            
        except Exception as e:
            logger.error(f"Error getting chat history: {e}")
            return []
    
    async def validate_session(self, session_id: str) -> bool:
        """Validate if a session exists and is active"""
        try:
            session_data = await self.session_service.get_session(session_id)
            return session_data is not None
        except Exception as e:
            logger.error(f"Error validating session: {e}")
            return False
    
    async def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            document_count = await self.vector_service.get_document_count()
            documents = await self.vector_service.list_documents()
            
            return {
                "total_documents": len(documents),
                "total_chunks": document_count,
                "documents": documents,
                "status": "healthy"
            }
            
        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {
                "total_documents": 0,
                "total_chunks": 0,
                "documents": [],
                "status": "error",
                "error": str(e)
            }