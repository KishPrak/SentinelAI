"""Database storage state node for the mental health assessment workflow."""

import logging
import json
from schema.agent_state import AgentState
from database.new_database.utils.crud_message_incidents import create_message_incident

logger = logging.getLogger(__name__)

async def store_incident(state: AgentState) -> AgentState:
    logger.info("[NODE: store_incident] Starting database storage")
    
    try:
        hr_report = state.get("hr_report", {})
        content_to_store = {
            "text": state.get("raw_message", ""),
            "filter_category": state.get("filter_category"),
            "filter_severity": state.get("filter_severity"),
            "ai_analysis": hr_report.get("response", "")
        }

        recommendations_list = hr_report.get("recommendations", [])
        recommendation_str = json.dumps(recommendations_list) if recommendations_list else None

        incident = create_message_incident(
            company_id=state["company_id"],
            user_id=state["user_id"],
            source=state["source"],
            sent_at=state["sent_at"],
            content_raw=content_to_store,
            conversation_id=state.get("conversation_id"),
            recommendation=recommendation_str
        )

        logger.info(f"[NODE: store_incident] Successfully stored incident {incident.message_id}")
        
    except Exception as e:
        logger.error(f"[NODE: store_incident] Failed to store incident: {e}", exc_info=True)
        raise e

    return state