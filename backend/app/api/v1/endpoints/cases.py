from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.core.security import get_current_user
from app.schemas.case import CaseCreate, CaseUpdate, CaseResponse
from app.services.case_management import CaseManagementService

router = APIRouter()


@router.post("/", response_model=CaseResponse)
async def create_case(
    case: CaseCreate,
    current_user: str = Depends(get_current_user)
):
    """
    Create a new investigation case
    """
    service = CaseManagementService()
    new_case = await service.create_case(case, current_user)
    
    return new_case


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get case details by ID
    """
    service = CaseManagementService()
    case = await service.get_case(case_id)
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return case


@router.get("/", response_model=List[CaseResponse])
async def list_cases(
    status: str = None,
    current_user: str = Depends(get_current_user)
):
    """
    List all cases for current user
    """
    service = CaseManagementService()
    cases = await service.list_cases(current_user, status)
    
    return cases


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: str,
    case_update: CaseUpdate,
    current_user: str = Depends(get_current_user)
):
    """
    Update case information
    """
    service = CaseManagementService()
    updated_case = await service.update_case(case_id, case_update)
    
    if not updated_case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return updated_case


@router.delete("/{case_id}")
async def delete_case(
    case_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Delete a case
    """
    service = CaseManagementService()
    success = await service.delete_case(case_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return {"message": "Case deleted successfully"}
