from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, EmailStr

class ContactInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    role: str | None = Field(default=None, max_length=120)

class ContactResponse(ContactInput):
    id: int
    lead_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class NoteInput(BaseModel):
    body: str = Field(min_length=1, max_length=10000)

class NoteResponse(NoteInput):
    id: int
    lead_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ActivityResponse(BaseModel):
    id: int
    lead_id: int
    kind: str
    message: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class EmailRequest(BaseModel):
    purpose: str = Field(min_length=2, max_length=300)
    tone: str = Field(default="professional", max_length=50)

class EmailDraft(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=10000)

class LeadScore(BaseModel):
    score: int = Field(ge=0, le=100)
    priority: str
    explanation: str
    factors: list[str]
    disclaimer: str = "This is an explainable prioritization aid, not a guaranteed prediction."
