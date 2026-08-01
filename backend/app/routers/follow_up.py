from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.follow_up import (
    FollowUp,
    FollowUpPriority,
    FollowUpStatus,
)
from app.models.lead import Lead
from app.schemas.follow_up import (
    FollowUpCreate,
    FollowUpResponse,
    FollowUpSummary,
    FollowUpUpdate,
)


router = APIRouter(
    prefix="/api/follow-ups",
    tags=["Follow-ups"],
)

@router.post("")
def create_follow_up(
    follow_up_data: FollowUpCreate,
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, follow_up_data.lead_id)
    
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found.",
        )
    
    new_follow_up = FollowUp(
        lead_id = follow_up_data.lead_id,
        title = follow_up_data.title,
        description = follow_up_data.description,
        due_date = follow_up_data.due_date,
        priority = follow_up_data.priority,
        status = follow_up_data.status,
    )
    
    db.add(new_follow_up)
    db.commit()
    db.refresh(new_follow_up)
    
   
    return (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(FollowUp.id == new_follow_up.id)
        .first()
    )   
    
    
@router.get(
    "",
    response_model=list[FollowUpResponse],
)
def get_follow_ups(
    follow_up_status: FollowUpStatus | None = Query(
        default=None,
        alias="status",
    ),
    priority: FollowUpPriority | None = None,
    lead_id: int | None = Query(default=None, gt=0),
    overdue: bool = False,
    db: Session = Depends(get_db),
):
    query = (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
    )

    if follow_up_status is not None:
        query = query.filter(
            FollowUp.status == follow_up_status
        )

    if priority is not None:
        query = query.filter(
            FollowUp.priority == priority
        )

    if lead_id is not None:
        query = query.filter(
            FollowUp.lead_id == lead_id
        )

    if overdue:
        current_time = datetime.now(timezone.utc)

        query = query.filter(
            FollowUp.due_date < current_time,
            FollowUp.status != FollowUpStatus.COMPLETED,
        )

    return query.order_by(FollowUp.due_date.asc()).all()    

@router.get(
    "/summary",
    response_model=FollowUpSummary,
)
def get_follow_up_summary(
    db: Session = Depends(get_db),
):
    current_time = datetime.now(timezone.utc)

    total = db.scalar(
        select(func.count(FollowUp.id))
    ) or 0

    pending = db.scalar(
        select(func.count(FollowUp.id)).where(
            FollowUp.status == FollowUpStatus.PENDING
        )
    ) or 0

    in_progress = db.scalar(
        select(func.count(FollowUp.id)).where(
            FollowUp.status == FollowUpStatus.IN_PROGRESS
        )
    ) or 0

    completed = db.scalar(
        select(func.count(FollowUp.id)).where(
            FollowUp.status == FollowUpStatus.COMPLETED
        )
    ) or 0

    overdue = db.scalar(
        select(func.count(FollowUp.id)).where(
            FollowUp.due_date < current_time,
            FollowUp.status != FollowUpStatus.COMPLETED,
        )
    ) or 0

    progress_percentage = (
        round((completed / total) * 100, 2)
        if total > 0
        else 0
    )

    return {
        "total": total,
        "pending": pending,
        "in_progress": in_progress,
        "completed": completed,
        "overdue": overdue,
        "progress_percentage": progress_percentage,
    }
   
@router.get(
    "/overdue",
    response_model=list[FollowUpResponse],
)
def get_overdue_follow_ups(
    db: Session = Depends(get_db),
):
    current_time = datetime.now(timezone.utc)

    return (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(
            FollowUp.due_date < current_time,
            FollowUp.status != FollowUpStatus.COMPLETED,
        )
        .order_by(FollowUp.due_date.asc())
        .all()
    )   
    
@router.get(
    "/{follow_up_id}",
    response_model=FollowUpResponse,
)
def get_follow_up(
    follow_up_id: int,
    db: Session = Depends(get_db),
):
    follow_up = (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(FollowUp.id == follow_up_id)
        .first()
    )

    if follow_up is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Follow-up not found",
        )

    return follow_up  

@router.patch(
    "/{follow_up_id}",
    response_model=FollowUpResponse,
)
def update_follow_up(
    follow_up_id: int,
    follow_up_data: FollowUpUpdate,
    db: Session = Depends(get_db),
):
    follow_up = db.get(FollowUp, follow_up_id)

    if follow_up is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Follow-up not found",
        )

    update_data = follow_up_data.model_dump(
        exclude_unset=True
    )

    if "lead_id" in update_data:
        lead = db.get(Lead, update_data["lead_id"])

        if lead is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found",
            )

    for field, value in update_data.items():
        setattr(follow_up, field, value)

    db.commit()
    db.refresh(follow_up)

    return (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(FollowUp.id == follow_up.id)
        .first()
    )
    
@router.patch(
    "/{follow_up_id}/complete",
    response_model=FollowUpResponse,
)
def complete_follow_up(
    follow_up_id: int,
    db: Session = Depends(get_db),
):
    follow_up = db.get(FollowUp, follow_up_id)

    if follow_up is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Follow-up not found",
        )

    follow_up.status = FollowUpStatus.COMPLETED

    db.commit()
    db.refresh(follow_up)

    return (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(FollowUp.id == follow_up.id)
        .first()
    )    
  
@router.delete(
    "/{follow_up_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_follow_up(
    follow_up_id: int,
    db: Session = Depends(get_db),
):
    follow_up = db.get(FollowUp, follow_up_id)

    if follow_up is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Follow-up not found",
        )

    db.delete(follow_up)
    db.commit()

    return None    

@router.get(
    "/{lead_id}/follow-ups",
    response_model=list[FollowUpResponse],
)
def get_lead_follow_ups(
    lead_id: int,
    db: Session = Depends(get_db),
):
    lead = db.get(Lead, lead_id)

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return (
        db.query(FollowUp)
        .options(joinedload(FollowUp.lead))
        .filter(FollowUp.lead_id == lead_id)
        .order_by(FollowUp.due_date.asc())
        .all()
    )

  
    
    