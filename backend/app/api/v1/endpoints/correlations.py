from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.core.security import get_current_user
from app.schemas.correlation import CorrelationRequest, CorrelationResponse
from app.services.correlation_engine import CorrelationEngine

router = APIRouter()


@router.post("/detect", response_model=CorrelationResponse)
async def detect_correlations(
    request: CorrelationRequest,
    current_user: str = Depends(get_current_user)
):
    """
    Run correlation detection on analysis results
    """
    engine = CorrelationEngine()
    
    correlations = await engine.find_correlations(
        analysis_id=request.analysis_id,
        confidence_threshold=request.confidence_threshold,
        time_window_ms=request.time_window_ms
    )
    
    return {
        "correlation_id": correlations["id"],
        "analysis_id": request.analysis_id,
        "correlations": correlations["results"],
        "total_matches": len(correlations["results"]),
        "high_confidence_count": correlations["high_confidence_count"]
    }


@router.get("/results/{correlation_id}")
async def get_correlation_results(
    correlation_id: str,
    min_confidence: Optional[float] = Query(0.0, ge=0.0, le=1.0),
    current_user: str = Depends(get_current_user)
):
    """
    Get correlation results with optional filtering
    """
    engine = CorrelationEngine()
    results = await engine.get_results(correlation_id, min_confidence)
    
    return results


@router.get("/circuits/{correlation_id}")
async def get_circuit_paths(
    correlation_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get reconstructed circuit paths
    """
    engine = CorrelationEngine()
    circuits = await engine.reconstruct_circuits(correlation_id)
    
    return {
        "correlation_id": correlation_id,
        "circuits": circuits,
        "total_circuits": len(circuits)
    }
