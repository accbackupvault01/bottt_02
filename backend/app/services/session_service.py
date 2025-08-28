import redis
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

class SessionService:
    def __init__(self, redis_url: str):
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            # Test connection
            self.redis_client.ping()
            logger.info("Connected to Redis successfully")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Using in-memory storage.")
            self.redis_client = None
            self._memory_store = {}
    
    def _get_session_key(self, session_id: str) -> str:
        return f"session:{session_id}"
    
    def _get_messages_key(self, session_id: str) -> str:
        return f"messages:{session_id}"
    
    async def create_session(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """Create a new chat session"""
        try:
            session_id = str(uuid.uuid4())
            session_data = {
                "session_id": session_id,
                "user_id": user_id,
                "created_at": datetime.utcnow().isoformat(),
                "last_activity": datetime.utcnow().isoformat(),
                "message_count": 0
            }
            
            if self.redis_client:
                # Store in Redis with 24-hour expiration
                self.redis_client.setex(
                    self._get_session_key(session_id),
                    timedelta(hours=24),
                    json.dumps(session_data)
                )
            else:
                # Store in memory
                self._memory_store[self._get_session_key(session_id)] = session_data
            
            return {
                "success": True,
                "session_id": session_id,
                "created_at": session_data["created_at"]
            }
            
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        try:
            session_key = self._get_session_key(session_id)
            
            if self.redis_client:
                session_data = self.redis_client.get(session_key)
                if session_data:
                    return json.loads(session_data)
            else:
                return self._memory_store.get(session_key)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting session {session_id}: {e}")
            return None
    
    async def update_session_activity(self, session_id: str) -> bool:
        """Update session last activity timestamp"""
        try:
            session_data = await self.get_session(session_id)
            if not session_data:
                return False
            
            session_data["last_activity"] = datetime.utcnow().isoformat()
            session_key = self._get_session_key(session_id)
            
            if self.redis_client:
                self.redis_client.setex(
                    session_key,
                    timedelta(hours=24),
                    json.dumps(session_data)
                )
            else:
                self._memory_store[session_key] = session_data
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating session activity: {e}")
            return False
    
    async def add_message(self, session_id: str, message_data: Dict[str, Any]) -> bool:
        """Add a message to the session"""
        try:
            # Update session message count
            session_data = await self.get_session(session_id)
            if not session_data:
                return False
            
            session_data["message_count"] += 1
            session_data["last_activity"] = datetime.utcnow().isoformat()
            
            # Store updated session data
            session_key = self._get_session_key(session_id)
            messages_key = self._get_messages_key(session_id)
            
            if self.redis_client:
                # Update session
                self.redis_client.setex(
                    session_key,
                    timedelta(hours=24),
                    json.dumps(session_data)
                )
                
                # Add message to list
                self.redis_client.lpush(messages_key, json.dumps(message_data))
                self.redis_client.expire(messages_key, timedelta(hours=24))
            else:
                # Update in memory
                self._memory_store[session_key] = session_data
                if messages_key not in self._memory_store:
                    self._memory_store[messages_key] = []
                self._memory_store[messages_key].insert(0, message_data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error adding message to session: {e}")
            return False
    
    async def get_session_messages(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get messages for a session"""
        try:
            messages_key = self._get_messages_key(session_id)
            
            if self.redis_client:
                message_strings = self.redis_client.lrange(messages_key, 0, limit - 1)
                messages = [json.loads(msg) for msg in message_strings]
            else:
                messages = self._memory_store.get(messages_key, [])[:limit]
            
            # Sort by timestamp (newest first)
            messages.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            return messages
            
        except Exception as e:
            logger.error(f"Error getting session messages: {e}")
            return []
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a session and its messages"""
        try:
            session_key = self._get_session_key(session_id)
            messages_key = self._get_messages_key(session_id)
            
            if self.redis_client:
                self.redis_client.delete(session_key, messages_key)
            else:
                self._memory_store.pop(session_key, None)
                self._memory_store.pop(messages_key, None)
            
            return True
            
        except Exception as e:
            logger.error(f"Error deleting session: {e}")
            return False
    
    async def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions (only for memory storage)"""
        if self.redis_client:
            return 0  # Redis handles expiration automatically
        
        try:
            expired_count = 0
            current_time = datetime.utcnow()
            keys_to_delete = []
            
            for key, data in self._memory_store.items():
                if key.startswith("session:") and isinstance(data, dict):
                    created_at = datetime.fromisoformat(data.get("created_at", ""))
                    if current_time - created_at > timedelta(hours=24):
                        session_id = data["session_id"]
                        keys_to_delete.extend([
                            self._get_session_key(session_id),
                            self._get_messages_key(session_id)
                        ])
                        expired_count += 1
            
            for key in keys_to_delete:
                self._memory_store.pop(key, None)
            
            return expired_count
            
        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {e}")
            return 0