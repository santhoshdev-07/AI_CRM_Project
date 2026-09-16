from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead
from app.models.follow_up import FollowUp, FollowUpStatus
from app.schemas.dashboard import DashboardResponse


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "",
    response_model=DashboardResponse,
)
def get_dashboard(
    db: Session = Depends(get_db),
):

    # -------------------------
    # LEAD STATISTICS
    # -------------------------

    total_leads = (
        db.query(func.count(Lead.id))
        .scalar()
        or 0
    )

    new_leads = (
        db.query(func.count(Lead.id))
        .filter(Lead.stage == "NEW")
        .scalar()
        or 0
    )

    qualified_leads = (
        db.query(func.count(Lead.id))
        .filter(Lead.stage == "QUALIFIED")
        .scalar()
        or 0
    )

    proposal_sent = (
        db.query(func.count(Lead.id))
        .filter(Lead.stage == "PROPOSAL")
        .scalar()
        or 0
    )

    won_leads = (
        db.query(func.count(Lead.id))
        .filter(Lead.stage == "WON")
        .scalar()
        or 0
    )

    lost_leads = (
        db.query(func.count(Lead.id))
        .filter(Lead.stage == "LOST")
        .scalar()
        or 0
    )

    # -------------------------
    # FOLLOW-UP STATISTICS
    # -------------------------

    total_followups = (
        db.query(func.count(FollowUp.id))
        .scalar()
        or 0
    )

    pending_followups = (
        db.query(func.count(FollowUp.id))
        .filter(
            FollowUp.status == FollowUpStatus.PENDING
        )
        .scalar()
        or 0
    )

    completed_followups = (
        db.query(func.count(FollowUp.id))
        .filter(
            FollowUp.status == FollowUpStatus.COMPLETED
        )
        .scalar()
        or 0
    )

    # -------------------------
    # OVERDUE FOLLOW-UPS
    # -------------------------

    current_time = datetime.now(timezone.utc)

    overdue_followups = (
        db.query(func.count(FollowUp.id))
        .filter(
            FollowUp.due_date < current_time,
            FollowUp.status != FollowUpStatus.COMPLETED,
        )
        .scalar()
        or 0
    )

    # -------------------------
    # PIPELINE VALUE
    # -------------------------

    pipeline_value = (
        db.query(func.sum(Lead.deal_value))
        .scalar()
        or 0
    )

    # -------------------------
    # RESPONSE
    # -------------------------

    return {
        "total_leads": total_leads,

        "new_leads": new_leads,
        "qualified_leads": qualified_leads,
        "proposal_sent": proposal_sent,
        "won_leads": won_leads,
        "lost_leads": lost_leads,

        "total_followups": total_followups,
        "pending_followups": pending_followups,
        "completed_followups": completed_followups,
        "overdue_followups": overdue_followups,

        "pipeline_value": pipeline_value,
    }