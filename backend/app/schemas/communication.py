from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


class CommunicationTemplateBase(BaseModel):
    title: str
    category: Optional[str] = "GENERALE"  # FASE_1, FASE_5, SCADENZE, GENERALE
    subject: str
    body: str


class CommunicationTemplateCreate(CommunicationTemplateBase):
    code: Optional[str] = None


class CommunicationTemplateUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None


class CommunicationTemplateResponse(CommunicationTemplateBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: Optional[str] = None
    is_default: bool = False
    created_by_user_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ReferentContextItem(BaseModel):
    user_id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    job_title: Optional[str] = None
    department_id: int
    department_name: str
    department_code: str
    department_email: Optional[str] = None
    # Evaluation context for current campaign
    evaluation_id: Optional[int] = None
    campaign_id: Optional[int] = None
    campaign_year: Optional[int] = None
    campaign_title: Optional[str] = None
    campaign_end_date: Optional[str] = None
    service_name: Optional[str] = None
    service_description: Optional[str] = None
    is_service_confirmed: bool = False
    progress_percentage: int = 0
    evaluation_status: str = "NON_AVVIATA"
    phases_status: Dict[int, str] = {}


class PrecompiledMessage(BaseModel):
    template_id: Optional[int] = None
    template_code: Optional[str] = None
    template_title: str
    recipient_user_id: int
    recipient_name: str
    recipient_email: str
    recipient_phone: Optional[str] = None
    recipient_job_title: Optional[str] = None
    department_id: int
    department_name: str
    department_code: str
    department_email: Optional[str] = None
    campaign_year: int
    subject: str
    body: str
    mailto_url: str
    variables: Dict[str, str]


class TemplatePreviewRequest(BaseModel):
    template_id: Optional[int] = None
    custom_subject: Optional[str] = None
    custom_body: Optional[str] = None
    user_id: Optional[int] = None
    department_id: Optional[int] = None
    campaign_id: Optional[int] = None


class StructureContextItem(BaseModel):
    department_id: int
    department_name: str
    department_code: str
    department_email: Optional[str] = None
    referents_count: int = 0
    referents: List[Dict[str, Any]] = []
    evaluation_id: Optional[int] = None
    campaign_id: Optional[int] = None
    campaign_year: Optional[int] = None
    campaign_title: Optional[str] = None
    campaign_end_date: Optional[str] = None
    service_name: Optional[str] = None
    service_description: Optional[str] = None
    is_service_confirmed: bool = False
    progress_percentage: int = 0
    evaluation_status: str = "NON_AVVIATA"
    recipient_emails: List[str] = []
    recipient_names: str = ""

