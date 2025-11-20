from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CaptureRequest(BaseModel):
    interface: str = "eth0"
    filter_expression: str = "tcp port 9001 or tcp port 9030"
    duration: Optional[int] = None  # seconds, None = until stopped


class CaptureResponse(BaseModel):
    capture_id: str
    status: str
    message: str


class CaptureStatus(BaseModel):
    capture_id: str
    status: str
    start_time: datetime
    packets_captured: int
    file_size_bytes: Optional[int]
    file_path: Optional[str]
