from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class CorrelationRequest(BaseModel):
    analysis_id: str
    confidence_threshold: float = 0.8
    time_window_ms: int = 100


class CorrelationMatch(BaseModel):
    entry_node: str
    exit_node: str
    confidence: float
    timestamp: datetime
    packet_correlation_count: int


class CorrelationResponse(BaseModel):
    correlation_id: str
    analysis_id: str
    correlations: List[CorrelationMatch]
    total_matches: int
    high_confidence_count: int


class CircuitPath(BaseModel):
    guard_node: str
    middle_node: Optional[str]
    exit_node: str
    confidence: float
    session_id: Optional[str]
