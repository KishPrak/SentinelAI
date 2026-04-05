"""Request schemas for API endpoints."""

from pydantic import BaseModel, Field
from typing import Union, Optional, Dict, Any, List
from datetime import datetime
import uuid

class AnalyzeRequest(BaseModel):
    message: str
    filter_category: str
    filter_severity: str
    company_id: int
    user_id: Union[int, uuid.UUID, str]
    source: str
    sent_at: datetime
    conversation_id: str
    content_raw: Optional[Dict[str, Any]] = None



class BatchAnalyzeRequest(BaseModel):
    """Request model for batch message analysis."""
    messages: List[str] = Field(..., min_length=1, max_length=200)