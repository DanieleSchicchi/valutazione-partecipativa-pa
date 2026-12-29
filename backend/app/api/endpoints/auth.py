from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.db.models import (
    User,
    Department,
    CoordinationNote,
    SupportTicket,
    EvaluationAttachment,
    ActivityLog,
    Evaluation,
    EvaluationPhase,
    BugReport,
    CommunicationTemplate
)
from app.core.security import verify_password, create_access_token, get_password_hash
from app.core.rate_limit import login_limiter
from app.schemas.auth import LoginRequest, TokenResponse, UserResponse, UserCreate, UserUpdate
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()

def build_user_response(user: User) -> UserResponse:
    dept_name = user.department.name if user.department else None
    dept_code = user.department.code if user.department else None
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        phone=user.phone,
        job_title=user.job_title,
        department_id=user.department_id,
        department_name=dept_name,
        department_code=dept_code,
        is_active=user.is_active
    )

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, http_request: Request, db: Session = Depends(get_db)):
    # Rate limit check per IP e per email
    client_ip = http_request.client.host if http_request.client else "unknown"
    rate_limit_key = f"{client_ip}:{request.email.strip().lower()}"
    login_limiter.check(rate_limit_key)

    user = db.query(User).filter(User.email.ilike(request.email.strip())).first()
    if not user or not verify_password(request.password, user.hashed_password):
        login_limiter.record_failure(rate_limit_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o password non corretti"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account utente disabilitato"
        )
    
    # Successo: azzera i tentativi falliti per questo client
    login_limiter.record_success(rate_limit_key)
    
    access_token = create_access_token(
        subject=user.id,
        role=user.role,
        department_id=user.department_id
    )

    dept_name = user.department.name if user.department else None

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        phone=user.phone,
        job_title=user.job_title,
        department_id=user.department_id,
        department_name=dept_name
    )

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return build_user_response(current_user)

@router.get("/users", response_model=List[UserResponse])
def get_users(
    department_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(User).outerjoin(Department)

    if department_id:
        query = query.filter(User.department_id == department_id)
    if role:
        query = query.filter(User.role == role)
    if search:
        s = f"%{search.strip()}%"
        query = query.filter(
            (User.full_name.ilike(s)) |
            (User.email.ilike(s)) |
            (User.phone.ilike(s)) |
            (User.job_title.ilike(s)) |
            (Department.name.ilike(s)) |
            (Department.code.ilike(s))
        )

    users = query.order_by(Department.name.asc(), User.full_name.asc()).all()
    return [build_user_response(u) for u in users]

@router.post("/users", response_model=UserResponse)
def create_user(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    existing = db.query(User).filter(User.email.ilike(user_in.email.strip())).first()
    if existing:
        raise HTTPException(status_code=400, detail="Esiste già un utente registrato con questa email")

    if user_in.department_id:
        dept = db.query(Department).filter(Department.id == user_in.department_id).first()
        if not dept:
            raise HTTPException(status_code=404, detail="Dipartimento non trovato")

    new_user = User(
        email=user_in.email.strip().lower(),
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name.strip(),
        role=user_in.role.upper(),
        phone=user_in.phone.strip() if user_in.phone else None,
        job_title=user_in.job_title.strip() if user_in.job_title else None,
        department_id=user_in.department_id,
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return build_user_response(new_user)

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Utente non trovato")

    if user_in.email and user_in.email.strip().lower() != target.email:
        existing = db.query(User).filter(User.email.ilike(user_in.email.strip())).first()
        if existing:
            raise HTTPException(status_code=400, detail="Esiste già un utente con questa email")
        target.email = user_in.email.strip().lower()

    if user_in.full_name is not None:
        target.full_name = user_in.full_name.strip()
    if user_in.phone is not None:
        target.phone = user_in.phone.strip()
    if user_in.job_title is not None:
        target.job_title = user_in.job_title.strip()
    if user_in.department_id is not None:
        target.department_id = user_in.department_id
    if user_in.is_active is not None:
        target.is_active = user_in.is_active
    if user_in.password:
        target.hashed_password = get_password_hash(user_in.password)

    db.commit()
    db.refresh(target)
    return build_user_response(target)

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Utente non trovato")
    if target.id == current_user.id:
        raise HTTPException(status_code=400, detail="Non puoi eliminare il tuo stesso account coordinatore")

    # Check non-nullable audit/historical references
    has_notes = db.query(CoordinationNote).filter(CoordinationNote.author_id == target.id).first() is not None
    has_tickets = db.query(SupportTicket).filter(SupportTicket.user_id == target.id).first() is not None
    has_attachments = db.query(EvaluationAttachment).filter(EvaluationAttachment.uploaded_by_user_id == target.id).first() is not None
    has_bugs = db.query(BugReport).filter(BugReport.user_id == target.id).first() is not None

    if has_notes or has_tickets or has_attachments or has_bugs:
        raise HTTPException(
            status_code=400,
            detail="Impossibile eliminare definitivamente il referente perché ha già registrato note, segnalazioni o allegati in piattaforma. Usa l'opzione 'Disattiva' per bloccarne l'accesso conservando lo storico."
        )

    # Nullify optional references
    db.query(ActivityLog).filter(ActivityLog.user_id == target.id).update({"user_id": None})
    db.query(Evaluation).filter(Evaluation.submitted_by_user_id == target.id).update({"submitted_by_user_id": None})
    db.query(Evaluation).filter(Evaluation.service_confirmed_by_user_id == target.id).update({"service_confirmed_by_user_id": None})
    db.query(EvaluationPhase).filter(EvaluationPhase.updated_by_user_id == target.id).update({"updated_by_user_id": None})
    db.query(SupportTicket).filter(SupportTicket.resolved_by_id == target.id).update({"resolved_by_id": None})
    db.query(CommunicationTemplate).filter(CommunicationTemplate.created_by_user_id == target.id).update({"created_by_user_id": None})

    db.delete(target)
    db.commit()
    return {"success": True, "detail": "Referente eliminato con successo"}
