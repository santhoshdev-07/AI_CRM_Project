from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead    
from app.schemas.lead import LeadCreate, LeadResponse, LeadUpdate, LeadStageUpdate

router = APIRouter(
    prefix = "/api/leads",
    tags = ["Leads"]
)

@router.post(
    "",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
)

def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
):
    lead = Lead(**lead_data.model_dump())
    db.add(lead)
    
    try:
        db.commit()
        db.refresh(lead)    
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead with this email already exists.",
        )
    return lead  

@router.get(
    "",
    response_model=list[LeadResponse],
)
def get_all_leads(
    db: Session = Depends(get_db),
):
    statement = select(Lead).order_by(Lead.created_at.desc())
    lead = db.scalars(statement).all()
    
    return lead

@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found.",
        )

    return lead

@router.patch(
    "/{lead_id}",
    response_model=LeadResponse,
)
def update_lead(
    lead_id: int,
    lead_data: LeadUpdate,  
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found.",
        )
    uopdate_data = lead_data.model_dump(exclude_unset=True)
    
    for field, value in uopdate_data.items():
        setattr(lead, field, value)  
      
    try:
        db.commit()
        db.refresh(lead)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead with this email already exists.",
        )
    return lead    

@router.delete(
    "/{lead_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)          
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found.",
        )
    db.delete(lead)
    db.commit()    
    
@router.patch(
    "/{lead_id}/stage",
    response_model=LeadResponse,
)       
def update_lead_stage(
    lead_id: int,
    stage_data: LeadStageUpdate,
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)
    
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found.",
        )
    lead.stage = stage_data.stage
    
    db.commit()
    db.refresh(lead)
    return lead    