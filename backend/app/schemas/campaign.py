from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date

class CampaignBase(BaseModel):
    year: int
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: bool = True
    is_suspended: bool = False
    notes_guidelines: Optional[str] = None

class CampaignCreate(CampaignBase):
    inherit_departments: bool = True  # If true, copies participating departments from previous year
    department_ids: Optional[list[int]] = None  # Explicit list of department IDs to include in the campaign
    notes_guidelines: Optional[str] = None  # Optional coordinator guidance notes for the campaign

class CampaignGuidelinesUpdate(BaseModel):
    notes_guidelines: Optional[str] = None

class CampaignUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

class CampaignResponse(CampaignBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evaluations_count: Optional[int] = 0
    total_departments: Optional[int] = 0
    completed_evaluations_count: Optional[int] = 0
    average_progress: Optional[float] = 0.0
    is_expired: Optional[bool] = False
    is_empty: Optional[bool] = False
    status_label: Optional[str] = "CHIUSA"
