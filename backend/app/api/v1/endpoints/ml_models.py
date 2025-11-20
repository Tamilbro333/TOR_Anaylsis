from fastapi import APIRouter, Depends

from app.core.security import get_current_user

router = APIRouter()


@router.post("/classify")
async def classify_traffic(
    pcap_path: str,
    current_user: str = Depends(get_current_user)
):
    """
    Classify traffic using ML model
    """
    # TODO: Implement ML classification
    return {
        "message": "ML classification - To be implemented",
        "pcap_path": pcap_path
    }


@router.get("/models")
async def list_models(
    current_user: str = Depends(get_current_user)
):
    """
    List available ML models
    """
    # TODO: Implement model listing
    return {
        "models": [
            {
                "name": "LSTM TOR Classifier",
                "version": "1.0",
                "accuracy": 0.92,
                "status": "active"
            }
        ]
    }


@router.get("/performance/{model_id}")
async def get_model_performance(
    model_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get ML model performance metrics
    """
    # TODO: Implement performance metrics
    return {
        "message": "Model performance metrics - To be implemented",
        "model_id": model_id
    }
