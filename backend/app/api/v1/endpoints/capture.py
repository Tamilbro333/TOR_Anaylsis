from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
import os

from app.core.security import get_current_user
from app.schemas.capture import CaptureRequest, CaptureResponse, CaptureStatus
from app.services.packet_capture import PacketCaptureService
from app.core.config import settings

router = APIRouter()


@router.post("/start", response_model=CaptureResponse)
async def start_capture(
    request: CaptureRequest,
    current_user: str = Depends(get_current_user)
):
    """
    Start live packet capture
    """
    service = PacketCaptureService()
    capture_id = await service.start_capture(
        interface=request.interface,
        filter_expression=request.filter_expression,
        duration=request.duration,
        user_id=current_user
    )
    
    return {
        "capture_id": capture_id,
        "status": "started",
        "message": "Packet capture started successfully"
    }


@router.post("/stop/{capture_id}")
async def stop_capture(
    capture_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Stop active packet capture
    """
    service = PacketCaptureService()
    result = await service.stop_capture(capture_id)
    
    return {
        "capture_id": capture_id,
        "status": "stopped",
        "packets_captured": result.get("packet_count", 0),
        "file_path": result.get("file_path")
    }


@router.get("/status/{capture_id}", response_model=CaptureStatus)
async def get_capture_status(
    capture_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get status of a capture session
    """
    service = PacketCaptureService()
    status = await service.get_status(capture_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Capture session not found")
    
    return status


@router.post("/upload")
async def upload_pcap(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    """
    Upload PCAP file for analysis
    """
    # Validate file extension
    if not file.filename.endswith(('.pcap', '.pcapng')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Only .pcap and .pcapng files are allowed"
        )
    
    # Save file
    file_path = os.path.join(settings.PCAP_STORAGE_PATH, file.filename)
    os.makedirs(settings.PCAP_STORAGE_PATH, exist_ok=True)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {
        "filename": file.filename,
        "file_path": file_path,
        "size_bytes": len(content),
        "message": "File uploaded successfully"
    }


@router.get("/list")
async def list_captures(
    current_user: str = Depends(get_current_user)
):
    """
    List all capture sessions for current user
    """
    service = PacketCaptureService()
    captures = await service.list_user_captures(current_user)
    
    return {
        "captures": captures,
        "total": len(captures)
    }
