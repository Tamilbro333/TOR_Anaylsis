from fastapi import APIRouter, Depends, HTTPException
from typing import Optional

from app.core.security import get_current_user
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.services.traffic_analyzer import TrafficAnalyzer

router = APIRouter()


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_traffic(
    request: AnalysisRequest,
    current_user: str = Depends(get_current_user)
):
    """
    Analyze PCAP file for TOR traffic
    """
    analyzer = TrafficAnalyzer()
    
    try:
        result = await analyzer.analyze_pcap(
            file_path=request.file_path,
            use_ml=request.use_ml_classification
        )
        
        return {
            "analysis_id": result["analysis_id"],
            "status": "completed",
            "results": result["results"],
            "statistics": result["statistics"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/results/{analysis_id}")
async def get_analysis_results(
    analysis_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get results of a completed analysis
    """
    analyzer = TrafficAnalyzer()
    results = await analyzer.get_results(analysis_id)
    
    if not results:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return results


@router.get("/statistics/{analysis_id}")
async def get_analysis_statistics(
    analysis_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get detailed statistics for an analysis
    """
    analyzer = TrafficAnalyzer()
    stats = await analyzer.get_statistics(analysis_id)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return stats
