from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.db.models import ActivityLog, User
from app.schemas.activity import ActivityResponse
from app.api.deps import get_current_user

router = APIRouter()

@router.get("", response_model=List[ActivityResponse])
def get_activities(
    limit: int = Query(50, ge=1, le=200),
    department_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(ActivityLog)
    
    # If not coordinator, only activities relating to user's department
    if current_user.role != "COORDINATORE":
        query = query.filter(ActivityLog.department_name == current_user.department.name if current_user.department else False)
    elif department_id:
        from app.db.models import Department
        dept = db.query(Department).filter(Department.id == department_id).first()
        if dept:
            query = query.filter(ActivityLog.department_name == dept.name)

    activities = query.order_by(ActivityLog.created_at.desc()).limit(limit).all()
    return activities
