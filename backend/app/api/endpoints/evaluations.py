import os
import uuid
import re
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response, UploadFile, File, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.datetime_utils import utc_now
from app.core.config import settings
from app.db.session import get_db
from app.db.models import Evaluation, EvaluationPhase, EvaluationAttachment, User, Campaign, Department, ActivityLog, CoordinationNote, SupportTicket, PHASE_TITLES
from app.schemas.evaluation import (
    EvaluationSummary,
    EvaluationDetailResponse,
    EvaluationPhaseResponse,
    EvaluationPhaseUpdate,
    ServiceNameUpdate,
    ConfirmServiceRequest,
    FinalReportUpdate,
    ReopenRequest
)
from app.schemas.note import NoteResponse
from app.schemas.attachment import AttachmentResponse
from app.api.deps import get_current_user, require_coordinator
from app.services.pdf_generator import build_pa_final_report_text, generate_evaluation_pdf_bytes

router = APIRouter()

@router.get("", response_model=List[EvaluationSummary])
def get_evaluations(
    campaign_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Evaluation).join(Department).join(Campaign)

    if campaign_id:
        query = query.filter(Evaluation.campaign_id == campaign_id)
    else:
        # Default to active campaign
        active_campaign = db.query(Campaign).filter(Campaign.is_active == True).first()
        if active_campaign:
            query = query.filter(Evaluation.campaign_id == active_campaign.id)

    # If user is REFERENTE, restrict to their department
    if current_user.role != "COORDINATORE":
        if not current_user.department_id:
            raise HTTPException(status_code=403, detail="L'utente non appartiene ad alcun dipartimento")
        query = query.filter(Evaluation.department_id == current_user.department_id)

    if status_filter:
        query = query.filter(Evaluation.status == status_filter)

    evaluations = query.order_by(Department.name.asc()).all()

    # Pre-fetch ticket counts per department
    all_tickets = db.query(SupportTicket.department_id, SupportTicket.status).filter(
        SupportTicket.department_id.isnot(None)
    ).all()
    open_tickets_by_dept = {}
    total_tickets_by_dept = {}
    for dept_id, t_status in all_tickets:
        total_tickets_by_dept[dept_id] = total_tickets_by_dept.get(dept_id, 0) + 1
        if t_status != "RISOLTA":
            open_tickets_by_dept[dept_id] = open_tickets_by_dept.get(dept_id, 0) + 1

    results = []
    for ev in evaluations:
        phases_map = {p.phase_number: p.status for p in ev.phases}
        # ensure all 1..5 present
        for i in range(1, 6):
            if i not in phases_map:
                phases_map[i] = "NON_AVVIATA"
        
        unresolved_notes = db.query(CoordinationNote).filter(
            CoordinationNote.evaluation_id == ev.id,
            CoordinationNote.is_resolved == False
        ).count()

        results.append(EvaluationSummary(
            id=ev.id,
            campaign_id=ev.campaign_id,
            department_id=ev.department_id,
            department_name=ev.department.name,
            department_code=ev.department.code,
            service_name=ev.service_name or "",
            service_description=ev.service_description or "",
            status=ev.status,
            progress_percentage=ev.progress_percentage,
            is_submitted=ev.is_submitted or False,
            submitted_at=ev.submitted_at,
            is_service_confirmed=ev.is_service_confirmed or False,
            service_confirmed_at=ev.service_confirmed_at,
            service_confirmed_by_user_id=ev.service_confirmed_by_user_id,
            updated_at=ev.updated_at or ev.created_at,
            phases_status=phases_map,
            unresolved_notes_count=unresolved_notes,
            open_tickets_count=open_tickets_by_dept.get(ev.department_id, 0),
            total_tickets_count=total_tickets_by_dept.get(ev.department_id, 0)
        ))

    return results

@router.get("/{id}", response_model=EvaluationDetailResponse)
def get_evaluation_detail(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica di valutazione non trovata")

    # Authorization
    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per visualizzare questo dipartimento")

    # Order notes
    notes_list = []
    for n in ev.notes:
        notes_list.append(NoteResponse(
            id=n.id,
            evaluation_id=n.evaluation_id,
            phase_number=n.phase_number,
            author_id=n.author_id,
            author_name=n.author.full_name,
            author_role=n.author.role,
            content=n.content,
            is_resolved=n.is_resolved,
            created_at=n.created_at
        ))

    # Attachments
    attachments_list = []
    for a in (ev.attachments or []):
        attachments_list.append(AttachmentResponse(
            id=a.id,
            evaluation_id=a.evaluation_id,
            phase_number=a.phase_number,
            filename=a.filename,
            original_filename=a.original_filename,
            file_size=a.file_size,
            content_type=a.content_type,
            uploaded_by_user_id=a.uploaded_by_user_id,
            uploaded_by_user_name=a.uploaded_by.full_name if a.uploaded_by else "Utente",
            created_at=a.created_at
        ))

    confirmed_by_name = ev.service_confirmed_by.full_name if ev.service_confirmed_by else None

    return EvaluationDetailResponse(
        id=ev.id,
        campaign_id=ev.campaign_id,
        campaign_year=ev.campaign.year if ev.campaign else None,
        campaign_notes_guidelines=ev.campaign.notes_guidelines if ev.campaign else None,
        department_id=ev.department_id,
        department=ev.department,
        service_name=ev.service_name or "",
        service_description=ev.service_description or "",
        status=ev.status,
        progress_percentage=ev.progress_percentage,
        final_report=ev.final_report,
        is_submitted=ev.is_submitted or False,
        submitted_at=ev.submitted_at,
        submitted_by_user_id=ev.submitted_by_user_id,
        is_service_confirmed=ev.is_service_confirmed or False,
        service_confirmed_at=ev.service_confirmed_at,
        service_confirmed_by_user_id=ev.service_confirmed_by_user_id,
        service_confirmed_by_user_name=confirmed_by_name,
        created_at=ev.created_at,
        updated_at=ev.updated_at,
        phases=ev.phases,
        notes=notes_list,
        attachments=attachments_list
    )

@router.put("/{id}/service-name")
def update_service_name(
    id: int,
    payload: ServiceNameUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per modificare questa scheda")

    # Check if suspended
    if getattr(ev.campaign, "is_suspended", False):
        raise HTTPException(
            status_code=400,
            detail=f"La valutazione partecipativa per l'annualità {ev.campaign.year} è temporaneamente SOSPESA dalla Struttura di Coordinamento."
        )

    # Check if historical archive (inactive campaign)
    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità selezionata appartiene all'archivio storico ed è in sola consultazione.")

    # Check if submitted
    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La valutazione per l'annualità corrente è già stata trasmessa e chiusa. Richiedere la riapertura alla Struttura di Coordinamento.")

    # Check if crystallized/confirmed
    if ev.is_service_confirmed and current_user.role != "COORDINATORE":
        raise HTTPException(
            status_code=400,
            detail="La prestazione erogata è stata confermata e cristallizzata. Solo la Struttura di Coordinamento può apportare modifiche o rettifiche."
        )

    ev.service_name = payload.service_name.strip()
    if payload.service_description is not None:
        ev.service_description = payload.service_description.strip()
    ev.updated_at = utc_now()
    ev.recalculate_progress()

    action_type = "PRESTAZIONE_RETTIFICATA_COORDINAMENTO" if ev.is_service_confirmed else "PRESTAZIONE_AGGIORNATA"
    description = (
        f"Rettificata prestazione erogata dal Coordinamento: '{ev.service_name}'"
        if ev.is_service_confirmed
        else f"Aggiornata prestazione erogata: '{ev.service_name}'"
    )

    # Log activity
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type=action_type,
        description=description,
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "service_name": ev.service_name,
        "service_description": ev.service_description,
        "is_service_confirmed": ev.is_service_confirmed,
        "progress_percentage": ev.progress_percentage,
        "status": ev.status
    }

@router.post("/{id}/confirm-service")
def confirm_service(
    id: int,
    payload: Optional[ConfirmServiceRequest] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per questa operazione")

    if getattr(ev.campaign, "is_suspended", False):
        raise HTTPException(
            status_code=400,
            detail=f"La valutazione partecipativa per l'annualità {ev.campaign.year} è temporaneamente SOSPESA dalla Struttura di Coordinamento."
        )

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità selezionata appartiene all'archivio storico ed è in sola consultazione.")

    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La valutazione per l'annualità corrente è già stata trasmessa e chiusa.")

    # Update service name and description if passed in payload
    if payload:
        if payload.service_name is not None and payload.service_name.strip():
            ev.service_name = payload.service_name.strip()
        if payload.service_description is not None:
            ev.service_description = payload.service_description.strip()

    if not ev.service_name or not ev.service_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Specificare la denominazione della prestazione erogata prima di confermarla."
        )

    ev.is_service_confirmed = True
    ev.service_confirmed_at = utc_now()
    ev.service_confirmed_by_user_id = current_user.id
    ev.updated_at = utc_now()

    # In Phase 1, if status is NON_AVVIATA, transition it to IN_CORSO or COMPLETATA
    phase1 = next((p for p in ev.phases if p.phase_number == 1), None)
    if phase1 and phase1.status == "NON_AVVIATA":
        phase1.status = "COMPLETATA"
        phase1.updated_at = utc_now()
        phase1.updated_by_user_id = current_user.id
        if not phase1.content or not phase1.content.strip():
            phase1.content = f"Prestazione confermata e cristallizzata: «{ev.service_name}»."
            if ev.service_description:
                phase1.content += f"\nUfficio/Servizio competente: {ev.service_description}."

    ev.recalculate_progress()

    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="PRESTAZIONE_CRISTALLIZZATA",
        description=f"Cristallizzata e confermata prestazione erogata: '{ev.service_name}'",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "is_service_confirmed": ev.is_service_confirmed,
        "service_confirmed_at": ev.service_confirmed_at,
        "service_confirmed_by_user_name": current_user.full_name,
        "service_name": ev.service_name,
        "service_description": ev.service_description,
        "progress_percentage": ev.progress_percentage,
        "status": ev.status
    }

@router.post("/{id}/unlock-service")
def unlock_service(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    ev.is_service_confirmed = False
    ev.service_confirmed_at = None
    ev.service_confirmed_by_user_id = None
    ev.updated_at = utc_now()

    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="PRESTAZIONE_SBLOCCATA_COORDINAMENTO",
        description=f"La Struttura di Coordinamento ha sbloccato la prestazione erogata per {ev.department.name}",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "is_service_confirmed": False,
        "message": "Prestazione sbloccata con successo. I referenti possono apportare modifiche."
    }

@router.put("/{id}/phases/{phase_number}", response_model=EvaluationPhaseResponse)
def update_phase(
    id: int,
    phase_number: int,
    payload: EvaluationPhaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if phase_number < 1 or phase_number > 5:
        raise HTTPException(status_code=400, detail="Numero fase non valido (deve essere tra 1 e 5)")

    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per modificare questa scheda")

    # Check if suspended
    if getattr(ev.campaign, "is_suspended", False):
        raise HTTPException(
            status_code=400,
            detail=f"La valutazione partecipativa per l'annualità {ev.campaign.year} è temporaneamente SOSPESA dalla Struttura di Coordinamento."
        )

    # Check if historical archive (inactive campaign)
    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità selezionata appartiene all'archivio storico ed è in sola consultazione.")

    # Check if submitted
    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La valutazione per l'annualità corrente è già stata trasmessa e chiusa. Richiedere la riapertura alla Struttura di Coordinamento.")

    phase = db.query(EvaluationPhase).filter(
        EvaluationPhase.evaluation_id == ev.id,
        EvaluationPhase.phase_number == phase_number
    ).first()

    if not phase:
        raise HTTPException(status_code=404, detail="Fase non trovata")

    old_status = phase.status
    phase.content = payload.content
    phase.status = payload.status
    phase.updated_at = utc_now()
    phase.updated_by_user_id = current_user.id

    ev.updated_at = utc_now()
    ev.recalculate_progress()

    status_labels = {
        "NON_AVVIATA": "Non avviata",
        "IN_CORSO": "In corso",
        "COMPLETATA": "Completata"
    }

    desc = f"Fase {phase_number} ({phase.phase_title}) aggiornata. Stato: {status_labels.get(phase.status, phase.status)}"
    if old_status != phase.status:
        desc += f" (da {status_labels.get(old_status, old_status)})"

    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="FASE_AGGIORNATA",
        description=desc,
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(phase)
    db.refresh(ev)

    return phase

@router.post("/{id}/generate-final-report")
def generate_final_report(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per questa operazione")

    referents = db.query(User).filter(
        User.department_id == ev.department_id,
        User.role == "REFERENTE",
        User.is_active == True
    ).all()

    generated_text = build_pa_final_report_text(ev, referents=referents)
    ev.final_report = generated_text
    ev.updated_at = utc_now()
    db.commit()
    db.refresh(ev)

    return {"final_report": generated_text}


@router.get("/{id}/pdf")
def download_evaluation_pdf(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per scaricare questo documento")

    referents = db.query(User).filter(
        User.department_id == ev.department_id,
        User.role == "REFERENTE",
        User.is_active == True
    ).all()

    # Keep stored PA final report synchronized when generating PDF
    if ev.campaign and ev.campaign.is_active and not ev.is_submitted:
        ev.final_report = build_pa_final_report_text(ev, referents=referents)
        db.commit()
        db.refresh(ev)

    pdf_bytes = generate_evaluation_pdf_bytes(ev, referents=referents)
    dept_code = ev.department.code if ev.department else f"DIP_{ev.department_id}"
    year = ev.campaign.year if ev.campaign else datetime.now().year
    filename = f"Relazione_Finale_Valutazione_Partecipativa_{dept_code}_{year}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )

@router.put("/{id}/final-report")
def update_final_report(
    id: int,
    payload: FinalReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per questa operazione")

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità selezionata appartiene all'archivio storico ed è in sola consultazione.")

    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La pratica è già stata trasmessa e chiusa.")

    ev.final_report = payload.final_report
    ev.updated_at = utc_now()
    db.commit()
    db.refresh(ev)

    return {"success": True, "final_report": ev.final_report}

@router.post("/{id}/submit")
def submit_evaluation(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per trasmettere questa valutazione")

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità appartiene all'archivio storico.")

    if ev.is_submitted:
        raise HTTPException(status_code=400, detail="La valutazione è già stata trasmessa.")

    if not ev.service_name or not ev.service_name.strip():
        raise HTTPException(status_code=400, detail="È necessario indicare la prestazione erogata prima di trasmettere la relazione finale.")

    # If final report is empty, generate it automatically
    if not ev.final_report or not ev.final_report.strip():
        generate_final_report(id=ev.id, db=db, current_user=current_user)
        db.refresh(ev)

    ev.is_submitted = True
    ev.submitted_at = utc_now()
    ev.submitted_by_user_id = current_user.id
    ev.status = "TRASMESSO"
    ev.progress_percentage = 100
    ev.updated_at = utc_now()

    # Log activity
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="RELAZIONE_TRASMESSA",
        description=f"Relazione finale annualità {ev.campaign.year} trasmessa formalmente. Valutazione partecipativa chiusa per il dipartimento.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "status": ev.status,
        "is_submitted": ev.is_submitted,
        "submitted_at": ev.submitted_at
    }

@router.post("/{id}/reopen")
def reopen_evaluation(
    id: int,
    payload: ReopenRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="Non è possibile riaprire pratiche dell'archivio storico di annualità passate.")

    if not ev.is_submitted:
        raise HTTPException(status_code=400, detail="La pratica non è attualmente chiusa/trasmessa.")

    ev.is_submitted = False
    ev.submitted_at = None
    ev.submitted_by_user_id = None
    ev.recalculate_progress()
    ev.updated_at = utc_now()

    # If reason provided, add coordination note
    if payload.reason and payload.reason.strip():
        note = CoordinationNote(
            evaluation_id=ev.id,
            author_id=current_user.id,
            content=f"Riapertura pratica su richiesta: {payload.reason.strip()}",
            is_resolved=False,
            created_at=utc_now()
        )
        db.add(note)

    # Activity log
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="PRATICA_RIAPERTA",
        description=f"Pratica riaperta dalla Struttura di Coordinamento per consentire modifiche{f': {payload.reason.strip()}' if payload.reason else ''}.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "status": ev.status,
        "is_submitted": ev.is_submitted,
        "progress_percentage": ev.progress_percentage
    }


@router.get("/{id}/phases/{phase_number}/attachments", response_model=List[AttachmentResponse])
def get_phase_attachments(
    id: int,
    phase_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per visualizzare questa pratica")

    attachments = db.query(EvaluationAttachment).filter(
        EvaluationAttachment.evaluation_id == id,
        EvaluationAttachment.phase_number == phase_number
    ).order_by(EvaluationAttachment.created_at.desc()).all()

    return [
        AttachmentResponse(
            id=a.id,
            evaluation_id=a.evaluation_id,
            phase_number=a.phase_number,
            filename=a.filename,
            original_filename=a.original_filename,
            file_size=a.file_size,
            content_type=a.content_type,
            uploaded_by_user_id=a.uploaded_by_user_id,
            uploaded_by_user_name=a.uploaded_by.full_name if a.uploaded_by else "Utente",
            created_at=a.created_at
        ) for a in attachments
    ]


@router.post("/{id}/phases/{phase_number}/attachments", response_model=AttachmentResponse)
async def upload_phase_attachment(
    id: int,
    phase_number: int,
    file: UploadFile = File(...),
    http_request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if phase_number < 1 or phase_number > 5:
        raise HTTPException(status_code=400, detail="Numero fase non valido (deve essere tra 1 e 5)")

    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per caricare allegati per questo dipartimento")

    if getattr(ev.campaign, "is_suspended", False):
        raise HTTPException(status_code=400, detail="La valutazione è temporaneamente SOSPESA.")

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità appartiene all'archivio storico ed è in sola consultazione.")

    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La valutazione è già stata trasmessa e chiusa.")

    # Validate file extension
    original_name = file.filename or "documento"
    _, ext = os.path.splitext(original_name)
    ext_lower = ext.lower()
    if ext_lower not in settings.ALLOWED_ATTACHMENT_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato file '{ext_lower}' non consentito. Formati ammessi: {', '.join(settings.ALLOWED_ATTACHMENT_EXTENSIONS)}"
        )

    # Read and check size
    contents = await file.read()
    file_size = len(contents)
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"Il file supera la dimensione massima consentita di {settings.MAX_UPLOAD_SIZE_MB} MB."
        )

    # Sanitize and create unique file path
    safe_base = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', os.path.basename(original_name))
    unique_filename = f"eval_{ev.id}_fase_{phase_number}_{uuid.uuid4().hex[:8]}_{safe_base}"
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    stored_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    with open(stored_path, "wb") as f:
        f.write(contents)

    attachment = EvaluationAttachment(
        evaluation_id=ev.id,
        phase_number=phase_number,
        file_path=stored_path,
        filename=unique_filename,
        original_filename=original_name,
        file_size=file_size,
        content_type=file.content_type or "application/octet-stream",
        uploaded_by_user_id=current_user.id,
        created_at=utc_now()
    )
    db.add(attachment)
    db.flush()

    # Log activity
    ip_addr = http_request.client.host if http_request and http_request.client else None
    user_agent = http_request.headers.get("user-agent")[:250] if http_request and http_request.headers.get("user-agent") else None
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="ALLEGATO_CARICATO",
        description=f"Caricato allegato probatorio per la Fase {phase_number}: '{original_name}' ({round(file_size / 1024, 1)} KB)",
        ip_address=ip_addr,
        user_agent=user_agent,
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(attachment)

    return AttachmentResponse(
        id=attachment.id,
        evaluation_id=attachment.evaluation_id,
        phase_number=attachment.phase_number,
        filename=attachment.filename,
        original_filename=attachment.original_filename,
        file_size=attachment.file_size,
        content_type=attachment.content_type,
        uploaded_by_user_id=attachment.uploaded_by_user_id,
        uploaded_by_user_name=current_user.full_name,
        created_at=attachment.created_at
    )


@router.get("/{id}/attachments/{attachment_id}/download")
@router.get("/{id}/phases/{phase_number}/attachments/{attachment_id}/download")
def download_phase_attachment(
    id: int,
    attachment_id: int,
    phase_number: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per scaricare questo documento")

    att = db.query(EvaluationAttachment).filter(
        EvaluationAttachment.id == attachment_id,
        EvaluationAttachment.evaluation_id == id
    ).first()
    if not att:
        raise HTTPException(status_code=404, detail="Allegato non trovato")

    if not os.path.exists(att.file_path):
        raise HTTPException(status_code=404, detail="File fisico non trovato sul server")

    return FileResponse(
        path=att.file_path,
        filename=att.original_filename,
        media_type=att.content_type
    )


@router.delete("/{id}/attachments/{attachment_id}")
@router.delete("/{id}/phases/{phase_number}/attachments/{attachment_id}")
def delete_phase_attachment(
    id: int,
    attachment_id: int,
    phase_number: int = None,
    http_request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per eliminare questo documento")

    if getattr(ev.campaign, "is_suspended", False):
        raise HTTPException(status_code=400, detail="La valutazione è temporaneamente SOSPESA.")

    if not ev.campaign.is_active:
        raise HTTPException(status_code=400, detail="L'annualità appartiene all'archivio storico ed è in sola consultazione.")

    if ev.is_submitted and current_user.role != "COORDINATORE":
        raise HTTPException(status_code=400, detail="La valutazione è già stata trasmessa e chiusa.")

    att = db.query(EvaluationAttachment).filter(
        EvaluationAttachment.id == attachment_id,
        EvaluationAttachment.evaluation_id == id
    ).first()
    if not att:
        raise HTTPException(status_code=404, detail="Allegato non trovato")

    # Author or Coordinator can delete
    if current_user.role != "COORDINATORE" and att.uploaded_by_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Solo l'autore o il Coordinamento possono rimuovere questo allegato")

    filename = att.original_filename
    phase_num = att.phase_number
    file_path = att.file_path

    db.delete(att)

    # Activity log
    ip_addr = http_request.client.host if http_request and http_request.client else None
    user_agent = http_request.headers.get("user-agent")[:250] if http_request and http_request.headers.get("user-agent") else None
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="ALLEGATO_ELIMINATO",
        description=f"Rimosso allegato probatorio dalla Fase {phase_num}: '{filename}'",
        ip_address=ip_addr,
        user_agent=user_agent,
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    # Remove physical file if exists
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass

    return {"success": True, "detail": "Allegato rimosso con successo"}
