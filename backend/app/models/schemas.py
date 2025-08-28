from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    user_message: str = Field(..., min_length=1, max_length=1000)
    bot_response: str
    patient_age: Optional[int] = Field(None, ge=0, le=150)
    sources: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    is_fallback: bool = False

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    session_id: str
    patient_age: Optional[int] = Field(None, ge=0, le=150)
    
    @validator('message')
    def validate_message(cls, v):
        if not v.strip():
            raise ValueError('Message cannot be empty')
        return v.strip()

class ChatResponse(BaseModel):
    message: str
    sources: List[str] = Field(default_factory=list)
    is_fallback: bool = False
    disclaimer: str = "This chatbot provides general information only and should not replace professional medical advice. Always consult with a healthcare provider for medical concerns."

class SessionCreate(BaseModel):
    user_id: Optional[str] = None

class SessionResponse(BaseModel):
    session_id: str
    created_at: datetime
    message_count: int = 0

class PDFUploadResponse(BaseModel):
    filename: str
    file_id: str
    pages_processed: int
    chunks_created: int
    message: str

class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    version: str = "1.0.0"

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)