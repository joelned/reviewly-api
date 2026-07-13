from pydantic import BaseModel, ConfigDict
from app.models.submissions import SubmissionStatus
from datetime import datetime


class CreateSubmissionRequest(BaseModel):
    title: str
    code_content: str
    language: str
    description: str | None = None


class SubmissionResponse(BaseModel):
    id: int
    title: str
    description: str | None
    code_content: str
    language: str
    status: SubmissionStatus
    submitter_id: int
    reviewer_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
