from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.schemas.note import NoteResponse
from app.schemas.department import DepartmentResponse
from app.schemas.attachment import AttachmentResponse

class EvaluationPhaseBase(BaseModel):
    phase_number: int
    phase_title: str
    content: str = ""
    status: str = "NON_AVVIATA"

class EvaluationPhaseUpdate(BaseModel):
    content: str
    status: str  # "NON_AVVIATA", "IN_CORSO", "COMPLETATA"

class EvaluationPhaseResponse(EvaluationPhaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evaluation_id: int
    updated_at: datetime
    updated_by_user_id: Optional[int] = None

class ServiceNameUpdate(BaseModel):
    service_name: str
    service_description: Optional[str] = ""

class FinalReportUpdate(BaseModel):
    final_report: str

class ConfirmServiceRequest(BaseModel):
    service_name: Optional[str] = None
    service_description: Optional[str] = ""

class ReopenRequest(BaseModel):
    reason: Optional[str] = None

class EvaluationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    department_id: int
    department_name: str
    department_code: str
    service_name: str
    service_description: str
    status: str
    progress_percentage: int
    is_submitted: bool = False
    submitted_at: Optional[datetime] = None
    is_service_confirmed: bool = False
    service_confirmed_at: Optional[datetime] = None
    service_confirmed_by_user_id: Optional[int] = None
    updated_at: datetime
    phases_status: dict[int, str]
    unresolved_notes_count: int
    open_tickets_count: int = 0
    total_tickets_count: int = 0

class EvaluationDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    campaign_year: Optional[int] = None
    campaign_notes_guidelines: Optional[str] = None
    department_id: int
    department: DepartmentResponse
    service_name: str
    service_description: str
    status: str
    progress_percentage: int
    final_report: Optional[str] = None
    is_submitted: bool = False
    submitted_at: Optional[datetime] = None
    submitted_by_user_id: Optional[int] = None
    is_service_confirmed: bool = False
    service_confirmed_at: Optional[datetime] = None
    service_confirmed_by_user_id: Optional[int] = None
    service_confirmed_by_user_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    phases: List[EvaluationPhaseResponse]
    notes: List[NoteResponse]
    attachments: List[AttachmentResponse] = []
