from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.lead import LeadPriority, LeadStage


class LeadBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    company_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    job_title: str | None = None
    industry: str | None = None
    source: str | None = None
    stage: LeadStage = LeadStage.NEW
    priority: LeadPriority = LeadPriority.MEDIUM
    deal_value: float = Field(default=0, ge=0)
    notes: str | None = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    company_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    job_title: str | None = None
    industry: str | None = None
    source: str | None = None
    stage: LeadStage | None = None
    priority: LeadPriority | None = None
    deal_value: float | None = Field(default=None, ge=0)
    notes: str | None = None

    @field_validator("name", "stage", "priority", "deal_value")
    @classmethod
    def required_values_cannot_be_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class LeadResponse(LeadBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class LeadStageUpdate(BaseModel):
    stage: LeadStage
