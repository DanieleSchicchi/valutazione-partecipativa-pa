from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.core.datetime_utils import utc_now
from app.core.config import settings
from app.db.session import get_db
from app.db.models import Evaluation, CoordinationNote, User, ActivityLog
from app.schemas.note import NoteResponse, NoteCreate, NoteResolveUpdate
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/{evaluation_id}/notes", response_model=List[NoteResponse])
def get_notes(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per visualizzare le note di questo dipartimento")

    notes = db.query(CoordinationNote).filter(
        CoordinationNote.evaluation_id == evaluation_id
    ).order_by(CoordinationNote.created_at.desc()).all()

    return [
        NoteResponse(
            id=n.id,
            evaluation_id=n.evaluation_id,
            phase_number=n.phase_number,
            author_id=n.author_id,
            author_name=n.author.full_name,
            author_role=n.author.role,
            content=n.content,
            is_resolved=n.is_resolved,
            created_at=n.created_at
        ) for n in notes
    ]

@router.post("/{evaluation_id}/notes", response_model=NoteResponse)
def add_note(
    evaluation_id: int,
    payload: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ev = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Pratica non trovata")

    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per inserire note per questo dipartimento")

    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Il testo della nota non può essere vuoto")

    note = CoordinationNote(
        evaluation_id=ev.id,
        phase_number=payload.phase_number,
        author_id=current_user.id,
        content=payload.content.strip(),
        is_resolved=False,
        created_at=utc_now()
    )
    db.add(note)

    # Activity log
    phase_txt = f" sulla Fase {payload.phase_number}" if payload.phase_number else ""
    actor_label = (settings.ORG_SUBTITLE or "Struttura di Coordinamento") if current_user.role == "COORDINATORE" else "Referente Struttura"
    log = ActivityLog(
        evaluation_id=ev.id,
        department_name=ev.department.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="NOTA_INSERITA",
        description=f"Nuova osservazione/nota inserita da {actor_label}{phase_txt}",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(note)

    return NoteResponse(
        id=note.id,
        evaluation_id=note.evaluation_id,
        phase_number=note.phase_number,
        author_id=note.author_id,
        author_name=current_user.full_name,
        author_role=current_user.role,
        content=note.content,
        is_resolved=note.is_resolved,
        created_at=note.created_at
    )

@router.put("/notes/{note_id}/resolve", response_model=NoteResponse)
def toggle_note_resolved(
    note_id: int,
    payload: NoteResolveUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(CoordinationNote).filter(CoordinationNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Nota non trovata")

    ev = note.evaluation
    if current_user.role != "COORDINATORE" and current_user.department_id != ev.department_id:
        raise HTTPException(status_code=403, detail="Non hai i permessi per aggiornare questa nota")

    note.is_resolved = payload.is_resolved
    db.commit()
    db.refresh(note)

    return NoteResponse(
        id=note.id,
        evaluation_id=note.evaluation_id,
        phase_number=note.phase_number,
        author_id=note.author_id,
        author_name=note.author.full_name,
        author_role=note.author.role,
        content=note.content,
        is_resolved=note.is_resolved,
        created_at=note.created_at
    )
