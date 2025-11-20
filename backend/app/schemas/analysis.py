from pydantic import BaseModel
from typing import Dict, List, Optional


class AnalysisRequest(BaseModel):
    file_path: str
    use_ml_classification: bool = True


class AnalysisResponse(BaseModel):
    analysis_id: str
    status: str
    results: Dict
    statistics: Dict


class TrafficStatistics(BaseModel):
    total_packets: int
    tor_packets: int
    non_tor_packets: int
    unique_ips: int
    duration_seconds: float
    protocols: Dict[str, int]
