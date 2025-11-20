from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CaseCreate(BaseModel):
    title: str
    description: str
    suspect_ips: Optional[list[str]] = []
    priority: str = "medium"  # low, medium, high, critical


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    suspect_ips: Optional[list[str]] = None
    priority: Optional[str] = None


class CaseResponse(BaseModel):
    case_id: str
    title: str
    description: str
    status: str
    priority: str
    suspect_ips: list[str]
    created_by: str
    created_at: datetime
    updated_at: datetime
    analysis_count: int
    correlation_count: int
