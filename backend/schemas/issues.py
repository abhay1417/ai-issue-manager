from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class IssueCreate(BaseModel):
    source: str
    description: str
    website_id: Optional[int] = None

class IssueResponse(BaseModel):
    id: int
    ticket_id: str
    source: str
    description: str
    category: Optional[str]
    priority: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
