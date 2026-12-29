from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class NoteCreate(BaseModel):
    content: str
    phase_number: Optional[int] = None

class NoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evaluation_id: int
    phase_number: Optional[int] = None
    author_id: int
    author_name: str
    author_role: str
    content: str
    is_resolved: bool
    created_at: datetime

class NoteResolveUpdate(BaseModel):
    is_resolved: bool
