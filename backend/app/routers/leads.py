from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Activity, Lead, LeadStage, User
from app.schemas.lead import LeadCreate, LeadResponse, LeadUpdate, LeadStageUpdate
from app.security import get_current_user

router = APIRouter(prefix="/api/leads", tags=["Leads"])

def owned_lead(db: Session, lead_id: int, user: User) -> Lead:
    lead = db.scalar(select(Lead).where(Lead.id == lead_id, Lead.user_id == user.id))
    if lead is None: raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(data: LeadCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lead = Lead(**data.model_dump(), user_id=user.id)
    db.add(lead)
    try:
        db.flush()
        db.add(Activity(lead_id=lead.id, kind="LEAD_CREATED", message="Lead created"))
        db.commit(); db.refresh(lead)
    except IntegrityError:
        db.rollback(); raise HTTPException(status_code=400, detail="A lead with this email already exists in your account")
    return lead

@router.get("", response_model=list[LeadResponse])
def get_all_leads(q: str | None = None, stage: LeadStage | None = None, source: str | None = None,
                  offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100),
                  db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Lead).where(Lead.user_id == user.id)
    if q:
        needle = f"%{q.strip()}%"
        stmt = stmt.where(or_(Lead.name.ilike(needle), Lead.company_name.ilike(needle), Lead.email.ilike(needle)))
    if stage: stmt = stmt.where(Lead.stage == stage)
    if source: stmt = stmt.where(Lead.source == source)
    return db.scalars(stmt.order_by(Lead.created_at.desc()).offset(offset).limit(limit)).all()

@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return owned_lead(db, lead_id, user)

@router.patch("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, data: LeadUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lead = owned_lead(db, lead_id, user)
    changes = data.model_dump(exclude_unset=True)
    for field, value in changes.items(): setattr(lead, field, value)
    db.add(Activity(lead_id=lead.id, kind="LEAD_UPDATED", message="Lead details updated"))
    try: db.commit(); db.refresh(lead)
    except IntegrityError:
        db.rollback(); raise HTTPException(status_code=400, detail="A lead with this email already exists in your account")
    return lead

@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(lead_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lead = owned_lead(db, lead_id, user); db.delete(lead); db.commit()

@router.patch("/{lead_id}/stage", response_model=LeadResponse)
def update_lead_stage(lead_id: int, data: LeadStageUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lead = owned_lead(db, lead_id, user)
    old_stage = lead.stage
    lead.stage = data.stage
    if old_stage != data.stage:
        db.add(Activity(lead_id=lead.id, kind="STAGE_CHANGED", message=f"Stage changed from {old_stage.value} to {data.stage.value}"))
    db.commit(); db.refresh(lead); return lead
