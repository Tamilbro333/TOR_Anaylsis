from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.core.security import get_current_user
from app.services.tor_relay_service import TorRelayService

router = APIRouter()


@router.get("/list")
async def list_relays(
    relay_type: Optional[str] = Query(None, regex="^(guard|middle|exit)$"),
    country: Optional[str] = None,
    limit: int = Query(100, le=1000),
    current_user: str = Depends(get_current_user)
):
    """
    List TOR relays with optional filtering
    """
    service = TorRelayService()
    relays = await service.get_relays(
        relay_type=relay_type,
        country=country,
        limit=limit
    )
    
    return {
        "relays": relays,
        "total": len(relays)
    }


@router.get("/{fingerprint}")
async def get_relay_details(
    fingerprint: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get detailed information about a specific relay
    """
    service = TorRelayService()
    relay = await service.get_relay_by_fingerprint(fingerprint)
    
    return relay


@router.post("/update")
async def update_relay_directory(
    current_user: str = Depends(get_current_user)
):
    """
    Update relay directory from TOR metrics API
    """
    service = TorRelayService()
    result = await service.update_relay_directory()
    
    return {
        "status": "success",
        "relays_updated": result["count"],
        "timestamp": result["timestamp"]
    }
