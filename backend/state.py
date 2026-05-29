from typing import TypedDict, List, Optional, Annotated
import operator

class AgriState(TypedDict):

    # Field Data
    field_id: str
    crop_type: str
    health_score: float
    anomalies: List[str]

    # Treatment Plan
    treatment_required: bool
    treatment_type: Optional[str]
    agent_id: str

    # Transactional Logic
    phase: str
    inventory_reserved: bool
    hardware_ready: bool
    safe_to_proceed: bool

    # Human Interrupt
    user_approval: Optional[bool]

    # Rollback Info
    rollback_reason: Optional[str]

    # Uploaded image
    image_path: Optional[str]

    # Weather data
    weather_data: dict
    city: str

    # AI structured output
    analysis: dict

    # Logs (Annotated with operator.add to act as a LangGraph Reducer)
    logs: Annotated[List[str], operator.add]