from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ComplaintCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    description: str = Field(..., min_length=10, max_length=1500)
    category: str = Field(..., min_length=2, max_length=50)
    priority: str = Field("Medium")
    reported_by: str = Field(..., min_length=2, max_length=100)
    reporter_email: str = Field(..., min_length=5, max_length=120)


class AssignmentUpdate(BaseModel):
    assigned_to: str = Field(..., min_length=2, max_length=100)


class StatusUpdate(BaseModel):
    status: str


class ProgressUpdate(BaseModel):
    message: str = Field(..., min_length=2, max_length=500)
    updated_by: str = Field(..., min_length=2, max_length=100)


class ProgressItem(BaseModel):
    message: str
    updated_by: str
    created_at: datetime


class ComplaintOut(BaseModel):
    id: str
    title: str
    description: str
    category: str
    priority: str
    reported_by: str
    reporter_email: str
    status: str
    assigned_to: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    updates: List[ProgressItem] = []
