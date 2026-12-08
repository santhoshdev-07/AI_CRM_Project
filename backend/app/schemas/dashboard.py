from pydantic import BaseModel


class DashboardResponse(BaseModel):
    total_leads: int

    new_leads: int
    qualified_leads: int
    proposal_sent: int
    won_leads: int
    lost_leads: int

    total_followups: int
    pending_followups: int
    completed_followups: int
    overdue_followups: int

    pipeline_value: float
    conversion_rate: float
