from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    capture,
    analysis,
    correlations,
    relays,
    cases,
    forensics,
    reports,
    ml_models
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(capture.router, prefix="/capture", tags=["Packet Capture"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Traffic Analysis"])
api_router.include_router(correlations.router, prefix="/correlations", tags=["Correlation Engine"])
api_router.include_router(relays.router, prefix="/relays", tags=["TOR Relays"])
api_router.include_router(cases.router, prefix="/cases", tags=["Investigation Cases"])
api_router.include_router(forensics.router, prefix="/forensics", tags=["Forensic Analysis"])
api_router.include_router(reports.router, prefix="/reports", tags=["Report Generation"])
api_router.include_router(ml_models.router, prefix="/ml", tags=["Machine Learning"])
