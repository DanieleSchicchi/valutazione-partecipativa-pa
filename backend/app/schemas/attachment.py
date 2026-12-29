from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evaluation_id: int
    phase_number: int
    filename: str
    original_filename: str
    file_size: int
    content_type: str
    uploaded_by_user_id: int
    uploaded_by_user_name: Optional[str] = None
    created_at: datetime
