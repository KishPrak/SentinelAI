"""Agent state schema for LangGraph workflow."""

import uuid
from typing import TypedDict, Optional, Dict, Any
from datetime import datetime

class AgentState(TypedDict, total=False):
    """State dictionary for AI agent processing."""
    
    raw_message: str
    is_confirmed_risk: Optional[bool]
    retrieved_resources: Optional[list[dict]]
    hr_report: Optional[Dict[str, Any]]     # Contains recommendations + detailed response
    
    # Webhook Metadata for Database Storage
    company_id: int
    user_id: uuid.UUID
    source: str
    sent_at: datetime
    conversation_id: Optional[str]
    filter_category: Optional[str]
    filter_severity: Optional[str]