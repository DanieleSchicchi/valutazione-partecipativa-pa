from pydantic import BaseModel, ConfigDict
from typing import Optional

class DepartmentBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    email_contact: Optional[str] = None
    email: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    campaign_id: Optional[int] = None  # If passed, also associates with this campaign

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    email_contact: Optional[str] = None
    email: Optional[str] = None

class DepartmentResponse(DepartmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    referents_count: Optional[int] = 0

class DepartmentImportItemResult(BaseModel):
    row: int
    code: str
    name: str
    status: str  # "CREATO", "AGGIORNATO", "IGNORATO", "ERRORE"
    message: Optional[str] = None

class DepartmentImportResult(BaseModel):
    total_processed: int
    total_rows: Optional[int] = None
    created_count: int
    updated_count: int
    error_count: int
    errors_count: Optional[int] = None
    errors: list[str] = []
    details: list[DepartmentImportItemResult] = []

class CampaignDepartmentItem(BaseModel):
    department_id: int
    id: Optional[int] = None
    code: str
    name: str
    email_contact: Optional[str] = None
    email: Optional[str] = None
    description: Optional[str] = None
    is_participating: bool = True
    evaluation_id: Optional[int] = None
    status: Optional[str] = None  # "NON_AVVIATA", "IN_CORSO", "COMPLETATA", "TRASMESSO"
    progress_percentage: Optional[int] = 0
    service_name: Optional[str] = ""
    is_service_confirmed: Optional[bool] = False
    referents_count: Optional[int] = 0
    can_remove: Optional[bool] = False

class CampaignDepartmentsResponse(BaseModel):
    campaign_id: int
    campaign_year: int
    participating_count: int
    available_count: int
    participating: list[CampaignDepartmentItem] = []
    available: list[CampaignDepartmentItem] = []

class AddDepartmentToCampaignRequest(BaseModel):
    department_id: int
