from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.datetime_utils import utc_now
from app.core.config import settings
from app.db.session import get_db
from app.db.models import SupportTicket, BugReport, User, Department, ActivityLog
from app.schemas.support import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    BugReportCreate,
    BugReportUpdate,
    BugReportResponse
)
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()

def build_ticket_response(t: SupportTicket) -> TicketResponse:
    dept_name = t.department.name if t.department else None
    dept_code = t.department.code if t.department else None
    resolved_by_name = t.resolved_by.full_name if t.resolved_by else None
    return TicketResponse(
        id=t.id,
        department_id=t.department_id,
        department_name=dept_name,
        department_code=dept_code,
        user_id=t.user_id,
        user_name=t.user.full_name if t.user else "Utente",
        user_role=t.user.role if t.user else "REFERENTE",
        category=t.category,
        priority=t.priority,
        phase_number=t.phase_number,
        title=t.title,
        description=t.description,
        contact_email=t.contact_email or (t.user.email if t.user else None),
        contact_phone=t.contact_phone or (t.user.phone if t.user else None),
        status=t.status,
        resolution_notes=t.resolution_notes,
        resolved_at=t.resolved_at,
        resolved_by_name=resolved_by_name,
        created_at=t.created_at
    )

@router.post("/tickets", response_model=TicketResponse)
def create_ticket(
    ticket_in: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dept_id = ticket_in.department_id or current_user.department_id
    if dept_id:
        dept = db.query(Department).filter(Department.id == dept_id).first()
        if not dept:
            dept_id = None

    ticket = SupportTicket(
        department_id=dept_id,
        user_id=current_user.id,
        category=ticket_in.category.upper(),
        priority=ticket_in.priority.upper(),
        phase_number=ticket_in.phase_number,
        title=ticket_in.title.strip(),
        description=ticket_in.description.strip(),
        contact_email=ticket_in.contact_email or current_user.email,
        contact_phone=ticket_in.contact_phone or current_user.phone,
        status="APERTA",
        created_at=utc_now()
    )
    db.add(ticket)
    db.flush()

    # Log activity
    log = ActivityLog(
        department_name=ticket.department.name if ticket.department else settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="SEGNALAZIONE_PROBLEMA",
        description=f"Aperta nuova segnalazione #{ticket.id} [{ticket.category}]: '{ticket.title}'",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ticket)

    return build_ticket_response(ticket)

@router.get("/tickets", response_model=List[TicketResponse])
def get_tickets(
    status_filter: Optional[str] = Query(None),
    category_filter: Optional[str] = Query(None),
    department_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(SupportTicket).outerjoin(Department)

    # If not coordinator, user can only see own tickets or tickets for their department
    if current_user.role != "COORDINATORE":
        if current_user.department_id:
            query = query.filter(
                (SupportTicket.user_id == current_user.id) | 
                (SupportTicket.department_id == current_user.department_id)
            )
        else:
            query = query.filter(SupportTicket.user_id == current_user.id)
    else:
        # Coordinator can filter by department
        if department_id:
            query = query.filter(SupportTicket.department_id == department_id)

    if status_filter:
        query = query.filter(SupportTicket.status == status_filter.upper())
    if category_filter:
        query = query.filter(SupportTicket.category == category_filter.upper())

    tickets = query.order_by(SupportTicket.created_at.desc()).all()
    return [build_ticket_response(t) for t in tickets]

@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Segnalazione non trovata")

    if current_user.role != "COORDINATORE" and ticket.user_id != current_user.id and ticket.department_id != current_user.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per visualizzare questa segnalazione")

    return build_ticket_response(ticket)

@router.put("/tickets/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Segnalazione non trovata")

    # Author can edit or cancel if open; Coordinator can manage all
    if current_user.role != "COORDINATORE" and ticket.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per aggiornare questa segnalazione")

    if payload.status:
        st = payload.status.upper()
        ticket.status = st
        if st == "RISOLTA":
            ticket.resolved_at = utc_now()
            ticket.resolved_by_id = current_user.id
        elif st in ["APERTA", "IN_GESTIONE"]:
            ticket.resolved_at = None
            ticket.resolved_by_id = None

    if payload.priority:
        ticket.priority = payload.priority.upper()

    if payload.resolution_notes is not None:
        ticket.resolution_notes = payload.resolution_notes.strip()

    db.commit()
    db.refresh(ticket)
    return build_ticket_response(ticket)

@router.delete("/tickets/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    ticket = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Segnalazione non trovata")

    db.delete(ticket)
    db.commit()
    return {"success": True, "detail": "Segnalazione eliminata con successo"}


# -------------------------------------------------------------
# PLATFORM BUG REPORTS (SEPARATE FROM DEPARTMENT HELPDESK)
# -------------------------------------------------------------

def build_bug_response(b: BugReport) -> BugReportResponse:
    return BugReportResponse(
        id=b.id,
        user_id=b.user_id,
        user_name=b.user.full_name if b.user else "Utente",
        user_role=b.user.role if b.user else "REFERENTE",
        title=b.title,
        description=b.description,
        page_url=b.page_url,
        severity=b.severity,
        browser_info=b.browser_info,
        status=b.status,
        developer_notes=b.developer_notes,
        resolved_at=b.resolved_at,
        created_at=b.created_at
    )


@router.post("/bugs", response_model=BugReportResponse)
def create_bug_report(
    bug_in: BugReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not bug_in.title or not bug_in.title.strip():
        raise HTTPException(status_code=400, detail="Il titolo del bug è obbligatorio")
    if not bug_in.description or not bug_in.description.strip():
        raise HTTPException(status_code=400, detail="La descrizione del bug è obbligatoria")

    bug = BugReport(
        user_id=current_user.id,
        title=bug_in.title.strip(),
        description=bug_in.description.strip(),
        page_url=bug_in.page_url.strip() if bug_in.page_url else None,
        severity=(bug_in.severity or "MEDIA").upper(),
        browser_info=bug_in.browser_info.strip()[:250] if bug_in.browser_info else None,
        status="SEGNALATO",
        created_at=utc_now()
    )
    db.add(bug)
    db.commit()
    db.refresh(bug)
    return build_bug_response(bug)


@router.get("/bugs", response_model=List[BugReportResponse])
def get_bug_reports(
    status_filter: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(BugReport)
    if current_user.role != "COORDINATORE":
        query = query.filter(BugReport.user_id == current_user.id)
    if status_filter:
        query = query.filter(BugReport.status == status_filter.upper())
    bugs = query.order_by(BugReport.created_at.desc()).all()
    return [build_bug_response(b) for b in bugs]


@router.put("/bugs/{bug_id}", response_model=BugReportResponse)
def update_bug_report(
    bug_id: int,
    payload: BugReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    bug = db.query(BugReport).filter(BugReport.id == bug_id).first()
    if not bug:
        raise HTTPException(status_code=404, detail="Segnalazione bug non trovata")

    if payload.status:
        st = payload.status.upper()
        bug.status = st
        if st == "RISOLTO":
            bug.resolved_at = utc_now()
        else:
            bug.resolved_at = None

    if payload.developer_notes is not None:
        bug.developer_notes = payload.developer_notes.strip()

    db.commit()
    db.refresh(bug)
    return build_bug_response(bug)


@router.delete("/bugs/{bug_id}")
def delete_bug_report(
    bug_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    bug = db.query(BugReport).filter(BugReport.id == bug_id).first()
    if not bug:
        raise HTTPException(status_code=404, detail="Segnalazione bug non trovata")

    db.delete(bug)
    db.commit()
    return {"success": True, "detail": "Segnalazione bug eliminata con successo"}
