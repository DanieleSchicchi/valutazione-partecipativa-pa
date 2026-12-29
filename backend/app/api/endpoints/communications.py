import urllib.parse
import re
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import date

from app.core.config import settings
from app.db.session import get_db
from app.db.models import (
    CommunicationTemplate,
    User,
    Department,
    Campaign,
    Evaluation,
    EvaluationPhase,
    PHASE_TITLES,
    ActivityLog,
    utc_now
)
from app.api.endpoints.campaigns import sync_campaign_lifecycles
from app.schemas.communication import (
    CommunicationTemplateResponse,
    CommunicationTemplateCreate,
    CommunicationTemplateUpdate,
    ReferentContextItem,
    PrecompiledMessage,
    TemplatePreviewRequest,
    StructureContextItem
)
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()


def get_active_or_specified_campaign(db: Session, campaign_id: Optional[int] = None) -> Campaign:
    sync_campaign_lifecycles(db)
    if campaign_id:
        camp = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if camp:
            return camp
    
    camp = db.query(Campaign).filter(Campaign.is_active == True).order_by(Campaign.year.desc()).first()
    if not camp:
        camp = db.query(Campaign).order_by(Campaign.year.desc()).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Nessuna campagna di valutazione trovata")
    return camp


def build_variable_dict(
    user: User,
    dept: Department,
    camp: Campaign,
    evaluation: Optional[Evaluation]
) -> Dict[str, str]:
    has_service = bool(evaluation and evaluation.service_name and evaluation.service_name.strip())
    is_confirmed = bool(evaluation and getattr(evaluation, "is_service_confirmed", False))

    if is_confirmed:
        service_status = "Confermata dal Coordinamento"
    elif has_service:
        service_status = "In attesa di validazione"
    else:
        service_status = "Da comunicare (Non ancora inserita)"

    progress = f"{evaluation.progress_percentage}%" if evaluation else "0%"
    eval_status = evaluation.status if evaluation else "NON_AVVIATA"
    service_name = evaluation.service_name.strip() if has_service else "Non ancora comunicata"
    service_desc = evaluation.service_description.strip() if (evaluation and evaluation.service_description and evaluation.service_description.strip()) else "Non specificata"

    end_date_str = camp.end_date.strftime("%d/%m/%Y") if camp.end_date else "31/12"
    platform_link = settings.PLATFORM_URL

    return {
        "ente": settings.ORG_NAME,
        "nome_referente": user.full_name or "",
        "email_referente": user.email or "",
        "telefono_referente": user.phone or "Non specificato",
        "qualifica_referente": user.job_title or "Referente Valutazione Partecipativa",
        "dipartimento": dept.name if dept else "",
        "codice_struttura": dept.code if dept else "",
        "email_struttura": dept.email_contact or "Non specificata",
        "anno_campagna": str(camp.year),
        "titolo_campagna": camp.title,
        "data_termine": end_date_str,
        "prestazione_scelta": service_name,
        "descrizione_prestazione": service_desc,
        "stato_prestazione": service_status,
        "avanzamento_percentuale": progress,
        "stato_valutazione": eval_status,
        "link_piattaforma": platform_link,
    }


def replace_variables(text: str, variables: Dict[str, str]) -> str:
    if not text:
        return ""
    result = text
    for key, val in variables.items():
        pattern = re.compile(r"\{\s*" + re.escape(key) + r"\s*\}", re.IGNORECASE)
        safe_val = str(val or "")
        result = pattern.sub(lambda _m, v=safe_val: v, result)
    return result


def build_precompiled_message(
    template: Optional[CommunicationTemplate],
    user: User,
    dept: Department,
    camp: Campaign,
    evaluation: Optional[Evaluation],
    custom_subject: Optional[str] = None,
    custom_body: Optional[str] = None
) -> PrecompiledMessage:
    raw_subject = custom_subject if custom_subject is not None else (template.subject if template else "")
    raw_body = custom_body if custom_body is not None else (template.body if template else "")

    vars_dict = build_variable_dict(user, dept, camp, evaluation)
    compiled_subject = replace_variables(raw_subject, vars_dict)
    compiled_body = replace_variables(raw_body, vars_dict)

    subject_enc = urllib.parse.quote(compiled_subject)
    body_enc = urllib.parse.quote(compiled_body)
    mailto_url = f"mailto:{user.email}?subject={subject_enc}&body={body_enc}"

    return PrecompiledMessage(
        template_id=template.id if template else None,
        template_code=template.code if template else None,
        template_title=template.title if template else "Modello Personalizzato",
        recipient_user_id=user.id,
        recipient_name=user.full_name,
        recipient_email=user.email,
        recipient_phone=user.phone,
        recipient_job_title=user.job_title,
        department_id=dept.id if dept else 0,
        department_name=dept.name if dept else "",
        department_code=dept.code if dept else "",
        department_email=dept.email_contact if dept else None,
        campaign_year=camp.year,
        subject=compiled_subject,
        body=compiled_body,
        mailto_url=mailto_url,
        variables=vars_dict
    )


# -------------------------------------------------------------
# TEMPLATES CRUD
# -------------------------------------------------------------

@router.get("/templates", response_model=List[CommunicationTemplateResponse])
def get_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Restituisce l'elenco dei modelli di comunicazione/avviso predefiniti e personalizzati.
    """
    return db.query(CommunicationTemplate).order_by(
        CommunicationTemplate.is_default.desc(),
        CommunicationTemplate.id.asc()
    ).all()


@router.post("/templates", response_model=CommunicationTemplateResponse, status_code=status.HTTP_201_CREATED)
def create_template(
    template_in: CommunicationTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Crea un nuovo modello di comunicazione personalizzato direttamente dall'applicazione.
    """
    if not template_in.title or not template_in.title.strip():
        raise HTTPException(status_code=400, detail="Il titolo del modello è obbligatorio")
    if not template_in.subject or not template_in.subject.strip():
        raise HTTPException(status_code=400, detail="L'oggetto del modello è obbligatorio")
    if not template_in.body or not template_in.body.strip():
        raise HTTPException(status_code=400, detail="Il testo del corpo del modello è obbligatorio")

    new_tmpl = CommunicationTemplate(
        code=template_in.code.strip() if template_in.code else None,
        title=template_in.title.strip(),
        category=template_in.category or "GENERALE",
        subject=template_in.subject.strip(),
        body=template_in.body.strip(),
        is_default=False,
        created_by_user_id=current_user.id
    )
    db.add(new_tmpl)
    db.commit()
    db.refresh(new_tmpl)

    # Log activity
    log = ActivityLog(
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="CREAZIONE_TEMPLATE_COMUNICAZIONE",
        description=f"Creato nuovo modello di comunicazione: '{new_tmpl.title}' [ID: {new_tmpl.id}]"
    )
    db.add(log)
    db.commit()

    return new_tmpl


@router.get("/templates/{template_id}", response_model=CommunicationTemplateResponse)
def get_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    tmpl = db.query(CommunicationTemplate).filter(CommunicationTemplate.id == template_id).first()
    if not tmpl:
        raise HTTPException(status_code=404, detail="Modello non trovato")
    return tmpl


@router.put("/templates/{template_id}", response_model=CommunicationTemplateResponse)
def update_template(
    template_id: int,
    template_in: CommunicationTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Modifica un modello di comunicazione esistente.
    """
    tmpl = db.query(CommunicationTemplate).filter(CommunicationTemplate.id == template_id).first()
    if not tmpl:
        raise HTTPException(status_code=404, detail="Modello non trovato")

    if template_in.title is not None:
        tmpl.title = template_in.title.strip()
    if template_in.category is not None:
        tmpl.category = template_in.category
    if template_in.subject is not None:
        tmpl.subject = template_in.subject.strip()
    if template_in.body is not None:
        tmpl.body = template_in.body.strip()

    tmpl.updated_at = utc_now()
    db.commit()
    db.refresh(tmpl)

    # Log activity
    log = ActivityLog(
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="MODIFICA_TEMPLATE_COMUNICAZIONE",
        description=f"Aggiornato modello di comunicazione: '{tmpl.title}' [ID: {tmpl.id}]"
    )
    db.add(log)
    db.commit()

    return tmpl


@router.delete("/templates/{template_id}")
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Elimina un modello personalizzato. I modelli istituzionali di sistema predefiniti non possono essere eliminati.
    """
    tmpl = db.query(CommunicationTemplate).filter(CommunicationTemplate.id == template_id).first()
    if not tmpl:
        raise HTTPException(status_code=404, detail="Modello non trovato")
    
    if tmpl.is_default:
        raise HTTPException(
            status_code=400,
            detail="I modelli istituzionali predefiniti di sistema non possono essere eliminati."
        )

    title = tmpl.title
    db.delete(tmpl)
    db.commit()

    # Log activity
    log = ActivityLog(
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="ELIMINAZIONE_TEMPLATE_COMUNICAZIONE",
        description=f"Eliminato modello di comunicazione: '{title}' [ID: {template_id}]"
    )
    db.add(log)
    db.commit()

    return {"detail": f"Modello '{title}' eliminato con successo"}


# -------------------------------------------------------------
# REFERENTS CONTEXT & PRECOMPILED MESSAGES
# -------------------------------------------------------------

@router.get("/referents-context", response_model=List[ReferentContextItem])
def get_referents_context(
    campaign_id: Optional[int] = Query(None),
    department_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Restituisce tutti i referenti censiti con i rispettivi dati anagrafici, dipartimento
    e stato della valutazione partecipativa dell'anno in corso.
    """
    camp = get_active_or_specified_campaign(db, campaign_id)

    query = db.query(User).filter(User.role == "REFERENTE").join(Department, User.department_id == Department.id)

    if department_id:
        query = query.filter(User.department_id == department_id)

    if search:
        s = f"%{search.strip()}%"
        query = query.filter(
            (User.full_name.ilike(s)) |
            (User.email.ilike(s)) |
            (Department.name.ilike(s)) |
            (Department.code.ilike(s))
        )

    users = query.order_by(Department.name.asc(), User.full_name.asc()).all()

    # Pre-fetch evaluations for this campaign
    evals = db.query(Evaluation).filter(Evaluation.campaign_id == camp.id).all()
    eval_by_dept = {e.department_id: e for e in evals}

    result = []
    for u in users:
        ev = eval_by_dept.get(u.department_id)
        phases_map = {p.phase_number: p.status for p in ev.phases} if ev else {}
        for p_num in range(1, 6):
            if p_num not in phases_map:
                phases_map[p_num] = "NON_AVVIATA"

        result.append(ReferentContextItem(
            user_id=u.id,
            full_name=u.full_name,
            email=u.email,
            phone=u.phone,
            job_title=u.job_title,
            department_id=u.department.id,
            department_name=u.department.name,
            department_code=u.department.code,
            department_email=u.department.email_contact,
            evaluation_id=ev.id if ev else None,
            campaign_id=camp.id,
            campaign_year=camp.year,
            campaign_title=camp.title,
            campaign_end_date=camp.end_date.strftime("%d/%m/%Y") if camp.end_date else None,
            service_name=ev.service_name if ev else None,
            service_description=ev.service_description if ev else None,
            is_service_confirmed=bool(ev and getattr(ev, "is_service_confirmed", False)),
            progress_percentage=ev.progress_percentage if ev else 0,
            evaluation_status=ev.status if ev else "NON_AVVIATA",
            phases_status=phases_map
        ))

    return result


@router.get("/structures-context", response_model=List[StructureContextItem])
def get_structures_context(
    campaign_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    condition_filter: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Restituisce tutte le strutture censite con i rispettivi referenti associati
    e lo stato della valutazione partecipativa dell'anno in corso, per l'invio cumulativo per struttura.
    """
    camp = get_active_or_specified_campaign(db, campaign_id)

    query = db.query(Department)
    if search:
        s = f"%{search.strip()}%"
        query = query.filter((Department.name.ilike(s)) | (Department.code.ilike(s)))
    
    depts = query.order_by(Department.name.asc()).all()

    # Pre-fetch referents
    referents = db.query(User).filter(User.role == "REFERENTE").all()
    ref_by_dept = {}
    for r in referents:
        if r.department_id:
            ref_by_dept.setdefault(r.department_id, []).append(r)

    # Pre-fetch evaluations for this campaign
    evals = db.query(Evaluation).filter(Evaluation.campaign_id == camp.id).all()
    eval_by_dept = {e.department_id: e for e in evals}

    # Filter to participating departments for the campaign when evaluations exist
    if eval_by_dept:
        depts = [d for d in depts if d.id in eval_by_dept]

    results = []
    for d in depts:
        ev = eval_by_dept.get(d.id)
        dept_refs = ref_by_dept.get(d.id, [])

        if condition_filter == "missing_service":
            if ev and ev.service_name and ev.service_name.strip():
                continue
        elif condition_filter == "unconfirmed_service":
            if not ev or not ev.service_name or not ev.service_name.strip() or getattr(ev, "is_service_confirmed", False):
                continue
        elif condition_filter == "incomplete_phases":
            if ev and (ev.status == "COMPLETATA" or ev.is_submitted or ev.progress_percentage == 100):
                continue

        if dept_refs:
            emails = [r.email for r in dept_refs if r.email]
            names = ", ".join([r.full_name for r in dept_refs if r.full_name])
        else:
            emails = [d.email_contact] if d.email_contact else []
            names = "Ai Referenti per la Valutazione Partecipativa"

        results.append(StructureContextItem(
            department_id=d.id,
            department_name=d.name,
            department_code=d.code,
            department_email=d.email_contact,
            referents_count=len(dept_refs),
            referents=[
                {
                    "id": r.id,
                    "full_name": r.full_name,
                    "email": r.email,
                    "phone": r.phone,
                    "job_title": r.job_title
                }
                for r in dept_refs
            ],
            evaluation_id=ev.id if ev else None,
            campaign_id=camp.id,
            campaign_year=camp.year,
            campaign_title=camp.title,
            campaign_end_date=camp.end_date.strftime("%d/%m/%Y") if camp.end_date else None,
            service_name=ev.service_name if ev else None,
            service_description=ev.service_description if ev else None,
            is_service_confirmed=bool(ev and getattr(ev, "is_service_confirmed", False)),
            progress_percentage=ev.progress_percentage if ev else 0,
            evaluation_status=ev.status if ev else "NON_AVVIATA",
            recipient_emails=emails,
            recipient_names=names
        ))

    return results


@router.post("/preview", response_model=PrecompiledMessage)

def preview_communication(
    request: TemplatePreviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Genera l'anteprima precompilata del messaggio per un referente specifico con i dati dell'anno in corso.
    """
    camp = get_active_or_specified_campaign(db, request.campaign_id)
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Referente non trovato")

    dept = user.department
    if not dept:
        raise HTTPException(status_code=400, detail="Il referente non appartiene ad alcuna struttura")

    ev = db.query(Evaluation).filter(
        Evaluation.campaign_id == camp.id,
        Evaluation.department_id == dept.id
    ).first()

    template = None
    if request.template_id:
        template = db.query(CommunicationTemplate).filter(CommunicationTemplate.id == request.template_id).first()
        if not template:
            raise HTTPException(status_code=404, detail="Modello non trovato")

    return build_precompiled_message(
        template=template,
        user=user,
        dept=dept,
        camp=camp,
        evaluation=ev,
        custom_subject=request.custom_subject,
        custom_body=request.custom_body
    )


@router.get("/precompiled-batch", response_model=List[PrecompiledMessage])
def get_precompiled_batch(
    template_id: int,
    campaign_id: Optional[int] = Query(None),
    department_id: Optional[int] = Query(None),
    user_id: Optional[int] = Query(None),
    filter_condition: Optional[str] = Query(None),  # 'all', 'missing_service', 'incomplete_phases', 'unconfirmed_service'
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Genera l'elenco dei messaggi precompilati per tutti i referenti selezionati,
    con tutti i campi (nome, email, dipartimento, stato prestazione, scadenze) già compilati.
    """
    camp = get_active_or_specified_campaign(db, campaign_id)
    template = db.query(CommunicationTemplate).filter(CommunicationTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Modello non trovato")

    query = db.query(User).filter(User.role == "REFERENTE").join(Department, User.department_id == Department.id)

    if user_id:
        query = query.filter(User.id == user_id)
    elif department_id:
        query = query.filter(User.department_id == department_id)

    users = query.order_by(Department.name.asc(), User.full_name.asc()).all()

    # Pre-fetch evaluations
    evals = db.query(Evaluation).filter(Evaluation.campaign_id == camp.id).all()
    eval_by_dept = {e.department_id: e for e in evals}

    messages = []
    for u in users:
        ev = eval_by_dept.get(u.department_id)

        # Optional filters
        if filter_condition == "missing_service":
            if ev and ev.service_name and ev.service_name.strip():
                continue
        elif filter_condition == "unconfirmed_service":
            if not ev or not ev.service_name or not ev.service_name.strip() or getattr(ev, "is_service_confirmed", False):
                continue
        elif filter_condition == "incomplete_phases":
            if ev and (ev.status == "COMPLETATA" or ev.is_submitted or ev.progress_percentage == 100):
                continue

        msg = build_precompiled_message(
            template=template,
            user=u,
            dept=u.department,
            camp=camp,
            evaluation=ev
        )
        messages.append(msg)

    return messages
