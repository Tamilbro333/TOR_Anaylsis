from pydantic import BaseModel
from typing import Optional


class ReportRequest(BaseModel):
    case_id: str
    format: str = "pdf"  # pdf, json, csv
    include_pcaps: bool = False
    include_ml_predictions: bool = True


class ReportResponse(BaseModel):
    report_id: str
    case_id: str
    format: str
    status: str
    file_path: str
