from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.follow_up import (
    FollowUpPriority,
    FollowUpStatus,
)


class FollowUpCreate(BaseModel):
    lead_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=200)
    description: str | None = None
    due_date: datetime
    priority: FollowUpPriority = FollowUpPriority.MEDIUM
    status: FollowUpStatus = FollowUpStatus.PENDING


class FollowUpUpdate(BaseModel):
    lead_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )
    description: str | None = None
    due_date: datetime | None = None
    priority: FollowUpPriority | None = None
    status: FollowUpStatus | None = None

    @field_validator("lead_id", "title", "due_date", "priority", "status")
    @classmethod
    def required_values_cannot_be_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class LeadBasicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    company_name: str | None = None


class FollowUpResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lead_id: int
    title: str
    description: str | None
    due_date: datetime
    priority: FollowUpPriority
    status: FollowUpStatus
    created_at: datetime
    updated_at: datetime

    lead: LeadBasicResponse


class FollowUpSummary(BaseModel):
    total: int
    pending: int
    in_progress: int
    completed: int
    overdue: int
    progress_percentage: float
