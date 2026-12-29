from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class TicketCreate(BaseModel):
    category: str = "TECNICO"  # TECNICO, METODOLOGICO, ACCESSO, ALTRO
    priority: str = "NORMALE"  # BASSA, NORMALE, URGENTE
    phase_number: Optional[int] = None
    title: str
    description: str
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    department_id: Optional[int] = None

class TicketUpdate(BaseModel):
    status: Optional[str] = None  # APERTA, IN_GESTIONE, RISOLTA
    priority: Optional[str] = None
    resolution_notes: Optional[str] = None

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: Optional[int] = None
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    user_id: int
    user_name: str
    user_role: str
    category: str
    priority: str
    phase_number: Optional[int] = None
    title: str
    description: str
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    status: str
    resolution_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by_name: Optional[str] = None
    created_at: datetime


class BugReportCreate(BaseModel):
    title: str
    description: str
    page_url: Optional[str] = None
    severity: str = "MEDIA"  # BASSA, MEDIA, ALTA, CRITICA
    browser_info: Optional[str] = None


class BugReportUpdate(BaseModel):
    status: Optional[str] = None  # SEGNALATO, IN_ANALISI, RISOLTO
    developer_notes: Optional[str] = None


class BugReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    user_name: str
    user_role: str
    title: str
    description: str
    page_url: Optional[str] = None
    severity: str
    browser_info: Optional[str] = None
    status: str
    developer_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
