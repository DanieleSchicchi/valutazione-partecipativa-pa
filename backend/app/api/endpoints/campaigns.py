from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, datetime
from app.core.datetime_utils import utc_now
from app.core.config import settings
from app.db.session import get_db
from app.db.models import Campaign, Department, Evaluation, EvaluationPhase, PHASE_TITLES, User, ActivityLog
from app.schemas.campaign import CampaignResponse, CampaignCreate, CampaignUpdate, CampaignGuidelinesUpdate
from app.schemas.department import CampaignDepartmentsResponse, CampaignDepartmentItem, AddDepartmentToCampaignRequest
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()


def sync_campaign_lifecycles(db: Session):
    """
    Applica tassativamente le regole istituzionali di vigenza:
    1. Passato il 31/12 (today > end_date), l'annualità si chiude automaticamente (is_active = False).
    2. Solo un anno può essere in corso contemporaneamente (unicità assoluta di is_active = True).
    """
    today = date.today()
    changed = False

    # 1. Chiusura automatica delle annualità con termine scaduto (dopo il 31/12)
    expired_active = db.query(Campaign).filter(
        Campaign.end_date < today,
        Campaign.is_active == True
    ).all()
    for camp in expired_active:
        camp.is_active = False
        changed = True

    # 2. Garanzia di unicità: solo un anno può essere in corso
    active_camps = db.query(Campaign).filter(Campaign.is_active == True).order_by(Campaign.year.desc()).all()
    if len(active_camps) > 1:
        # Se più di una risulta marcata attiva per incongruenza, mantieni attiva solo quella dell'anno solare corrente non scaduta
        preferred = next((c for c in active_camps if c.year == today.year and c.end_date >= today), None)
        if not preferred:
            preferred = active_camps[0]
        for c in active_camps:
            if c.id != preferred.id:
                c.is_active = False
                changed = True

    if changed:
        db.commit()


def is_campaign_empty(camp: Campaign, db: Session) -> bool:
    evals = camp.evaluations or []
    if not evals:
        return True

    for ev in evals:
        if ev.service_name and ev.service_name.strip():
            return False
        if ev.service_description and ev.service_description.strip():
            return False
        if getattr(ev, "is_service_confirmed", False):
            return False
        if getattr(ev, "is_submitted", False):
            return False
        if ev.status != "NON_AVVIATA":
            return False
        if (ev.progress_percentage or 0) > 0:
            return False
        if ev.notes and len(ev.notes) > 0:
            return False
        if ev.attachments and len(ev.attachments) > 0:
            return False
        if ev.phases:
            for p in ev.phases:
                if (p.content and p.content.strip()) or p.status != "NON_AVVIATA":
                    return False
    return True


def enrich_campaign(camp: Campaign, db: Session, total_departments: Optional[int] = None) -> dict:
    today = date.today()
    evals = camp.evaluations or []
    count = len(evals)
    if total_departments is None:
        total_departments = db.query(Department).count()
    completed = sum(1 for e in evals if e.status == "COMPLETATA" or e.is_submitted)
    avg_p = round(sum(e.progress_percentage or 0 for e in evals) / count, 1) if count > 0 else 0.0
    is_exp = bool(camp.end_date and camp.end_date < today)
    is_susp = bool(getattr(camp, "is_suspended", False))

    if is_susp:
        status_label = "SOSPESA"
    elif camp.is_active:
        status_label = "IN_CORSO"
    elif is_exp:
        status_label = "CHIUSA_TERMINE"  # Chiusa automaticamente per scadenza del 31/12
    elif camp.start_date and camp.start_date > today:
        status_label = "PROGRAMMATA"
    else:
        status_label = "CHIUSA"

    return {
        "id": camp.id,
        "year": camp.year,
        "title": camp.title,
        "description": camp.description,
        "start_date": camp.start_date,
        "end_date": camp.end_date,
        "is_active": camp.is_active,
        "is_suspended": is_susp,
        "evaluations_count": count,
        "total_departments": total_departments,
        "completed_evaluations_count": completed,
        "average_progress": avg_p,
        "is_expired": is_exp,
        "is_empty": is_campaign_empty(camp, db),
        "status_label": status_label,
        "notes_guidelines": camp.notes_guidelines,
    }


@router.get("", response_model=List[CampaignResponse])
def get_campaigns(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sync_campaign_lifecycles(db)
    total_depts = db.query(Department).count()
    campaigns = db.query(Campaign).order_by(Campaign.year.desc()).all()
    return [enrich_campaign(c, db, total_departments=total_depts) for c in campaigns]


@router.get("/active", response_model=CampaignResponse)
def get_active_campaign(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sync_campaign_lifecycles(db)
    campaign = db.query(Campaign).filter(Campaign.is_active == True).order_by(Campaign.year.desc()).first()
    if not campaign:
        campaign = db.query(Campaign).order_by(Campaign.year.desc()).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Nessuna campagna di valutazione trovata")
    return enrich_campaign(campaign, db)


@router.post("", response_model=CampaignResponse)
def create_campaign(
    campaign_in: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    sync_campaign_lifecycles(db)

    # Regola istituzionale: l'unico anno consentito di scelta deve essere quello immediatamente
    # successivo all'ultima annualità in corso o terminata (max_year + 1)
    max_year = db.query(func.max(Campaign.year)).scalar()
    if max_year is not None and campaign_in.year != max_year + 1:
        raise HTTPException(
            status_code=400,
            detail=f"L'unico anno consentito per la nuova annualità è il {max_year + 1} (successivo all'ultima annualità presente {max_year})."
        )

    existing = db.query(Campaign).filter(Campaign.year == campaign_in.year).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Campagna per l'anno {campaign_in.year} già presente")

    today = date.today()
    start_d = campaign_in.start_date or date(campaign_in.year, 1, 1)
    end_d = campaign_in.end_date or date(campaign_in.year, 12, 31)

    if start_d > end_d:
        raise HTTPException(
            status_code=400,
            detail="La data di inizio del ciclo non può essere successiva alla data di fine."
        )

    start_fmt = start_d.strftime("%d/%m/%Y")
    end_fmt = end_d.strftime("%d/%m/%Y")

    # Se l'utente richiede che sia attiva, ma il termine di fine è già trascorso, non è consentito attivarla
    if campaign_in.is_active and end_d < today:
        raise HTTPException(
            status_code=400,
            detail=f"Impossibile attivare l'annualità {campaign_in.year}: il termine del {end_fmt} è già trascorso."
        )

    if campaign_in.is_active:
        # Solo un anno può essere in corso: disattiva tassativamente tutte le altre
        db.query(Campaign).filter(Campaign.is_active == True).update({"is_active": False})

    camp_title = campaign_in.title or f"Valutazione Partecipativa {campaign_in.year} - {settings.ORG_NAME}"
    camp_desc = campaign_in.description or f"Ciclo annuale di valutazione partecipativa dal {start_fmt} al {end_fmt}"

    campaign = Campaign(
        year=campaign_in.year,
        title=camp_title,
        description=camp_desc,
        start_date=start_d,
        end_date=end_d,
        is_active=campaign_in.is_active,
        notes_guidelines=campaign_in.notes_guidelines
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    # Initialize evaluations for departments based on department_ids or inherit_departments
    departments_to_init = []
    if campaign_in.department_ids is not None:
        departments_to_init = db.query(Department).filter(Department.id.in_(campaign_in.department_ids)).all()
    elif campaign_in.inherit_departments:
        # Trova la precedente annualità cronologica (l'anno immediatamente inferiore)
        prev_camp = db.query(Campaign).filter(Campaign.year < campaign.year).order_by(Campaign.year.desc()).first()
        if prev_camp:
            prev_evals = db.query(Evaluation).filter(Evaluation.campaign_id == prev_camp.id).all()
            prev_dept_ids = [e.department_id for e in prev_evals]
            if prev_dept_ids:
                departments_to_init = db.query(Department).filter(Department.id.in_(prev_dept_ids)).all()

        # Se non c'è una campagna precedente o non ha strutture associate, usa tutte le strutture censite
        if not departments_to_init:
            departments_to_init = db.query(Department).all()
    else:
        # Il coordinamento ha scelto di non ereditare automaticamente: configurazione manuale o da CSV
        departments_to_init = []

    for dept in departments_to_init:
        evaluation = Evaluation(
            campaign_id=campaign.id,
            department_id=dept.id,
            service_name="",
            service_description="",
            status="NON_AVVIATA",
            progress_percentage=0
        )
        db.add(evaluation)
        db.flush()

        for phase_num in range(1, 6):
            phase = EvaluationPhase(
                evaluation_id=evaluation.id,
                phase_number=phase_num,
                phase_title=PHASE_TITLES.get(phase_num, f"Fase {phase_num}"),
                content="",
                status="NON_AVVIATA"
            )
            db.add(phase)

    # Log action
    log = ActivityLog(
        campaign_id=campaign.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="NUOVA_ANNUALITA",
        description=f"Inizializzata annualità {campaign.year} ({start_fmt} - {end_fmt}). "
                    f"Stato: {'APERTA / IN CORSO' if campaign.is_active else 'PROGRAMMATA'}. Generate le schede per {len(departments_to_init)} strutture.",
        created_at=utc_now()
    )
    db.add(log)

    db.commit()
    db.refresh(campaign)
    return enrich_campaign(campaign, db)


@router.post("/{id}/activate", response_model=CampaignResponse)
def activate_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Apertura manuale della valutazione partecipativa per una specifica annualità.
    Applica la regola di unicità: qualsiasi altro anno in corso viene disattivato.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    today = date.today()
    if camp.end_date < today:
        raise HTTPException(
            status_code=400,
            detail=f"Impossibile aprire l'annualità {camp.year}: il termine del {camp.end_date.strftime('%d/%m/%Y')} è già scaduto. Proroga prima la data di fine se desideri riaprirla."
        )

    # Disattiva ogni altra campagna per garantire che solo UN anno sia in corso
    db.query(Campaign).filter(Campaign.id != camp.id, Campaign.is_active == True).update({"is_active": False, "is_suspended": False})
    camp.is_active = True
    camp.is_suspended = False

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="APERTURA_ANNUALITA",
        description=f"Apertura manuale della Valutazione Partecipativa per l'annualità {camp.year}. "
                    f"Qualsiasi altra annualità è stata automaticamente archiviata.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.post("/{id}/deactivate", response_model=CampaignResponse)
def deactivate_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Chiusura manuale della valutazione partecipativa per un'annualità.
    Le schede dipartimentali passano definitivamente in sola consultazione.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    camp.is_active = False
    camp.is_suspended = False

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="CHIUSURA_ANNUALITA",
        description=f"Chiusura manuale della Valutazione Partecipativa per l'annualità {camp.year}. "
                    f"L'annualità è ora trasferita in archivio storico in modalità sola consultazione.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.post("/{id}/suspend", response_model=CampaignResponse)
def suspend_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Pone l'annualità in stato di SOSPENSIONE temporanea.
    Le schede dipartimentali vengono temporaneamente congelate in sola consultazione.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    if not camp.is_active:
        raise HTTPException(status_code=400, detail="Solo un'annualità attualmente aperta e in corso può essere posta in sospensione.")

    camp.is_suspended = True

    part_count = len(camp.evaluations or [])
    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="SOSPENSIONE_ANNUALITA",
        description=f"Posta in SOSPENSIONE la Valutazione Partecipativa per l'annualità {camp.year}. Le schede delle {part_count} strutture partecipanti sono temporaneamente bloccate in sola consultazione.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.post("/{id}/resume", response_model=CampaignResponse)
def resume_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Revoca la sospensione e ripristina la piena operatività per l'annualità.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    today = date.today()
    if camp.end_date < today:
        raise HTTPException(
            status_code=400,
            detail=f"Impossibile riattivare l'annualità {camp.year}: il termine del {camp.end_date.strftime('%d/%m/%Y')} è già scaduto. Proroga prima la data di fine."
        )

    # Disattiva ogni altra campagna per garantire l'unicità dell'anno in corso
    db.query(Campaign).filter(Campaign.id != camp.id, Campaign.is_active == True).update({"is_active": False, "is_suspended": False})

    camp.is_active = True
    camp.is_suspended = False

    part_count = len(camp.evaluations or [])
    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="RIATTIVAZIONE_ANNUALITA",
        description=f"Revocata la sospensione per l'annualità {camp.year}. Ripristinata la piena operatività per tutte le {part_count} strutture partecipanti.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.put("/{id}", response_model=CampaignResponse)
def update_campaign(
    id: int,
    payload: CampaignUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Consente alla Struttura di Coordinamento di personalizzare le date di inizio e fine
    (nonché titolo e descrizione) di un'annualità di valutazione partecipativa.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    old_start = camp.start_date
    old_end = camp.end_date
    new_start = payload.start_date if payload.start_date is not None else camp.start_date
    new_end = payload.end_date if payload.end_date is not None else camp.end_date

    if new_start > new_end:
        raise HTTPException(
            status_code=400,
            detail="La data di inizio del ciclo non può essere successiva alla data di fine."
        )

    today = date.today()
    if camp.is_active and new_end < today:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Impossibile impostare la data di fine al {new_end.strftime('%d/%m/%Y')} su un'annualità attiva "
                f"perché è già trascorsa. Chiudi prima l'annualità oppure imposta una data pari o successiva a oggi."
            )
        )

    camp.start_date = new_start
    camp.end_date = new_end
    if payload.title is not None and payload.title.strip():
        camp.title = payload.title.strip()
    if payload.description is not None:
        camp.description = payload.description.strip()

    old_period = f"{old_start.strftime('%d/%m/%Y')} - {old_end.strftime('%d/%m/%Y')}"
    new_period = f"{new_start.strftime('%d/%m/%Y')} - {new_end.strftime('%d/%m/%Y')}"

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="MODIFICA_DATE_ANNUALITA",
        description=f"Aggiornato periodo di vigenza dell'annualità {camp.year}: da ({old_period}) a ({new_period}).",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.put("/{id}/guidelines", response_model=CampaignResponse)
def update_campaign_guidelines(
    id: int,
    payload: CampaignGuidelinesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Aggiornamento delle Raccomandazioni Metodologiche del Coordinamento per l'annualità.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    camp.notes_guidelines = payload.notes_guidelines

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="AGGIORNAMENTO_RACCOMANDAZIONI",
        description=f"Aggiornate le raccomandazioni metodologiche del Coordinamento per l'annualità {camp.year}.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()
    db.refresh(camp)
    return enrich_campaign(camp, db)


@router.delete("/{id}")
def delete_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Cancellazione di un'annualità vuota da parte della Struttura di Coordinamento.
    Consentita esclusivamente se l'annualità non contiene attività, dati o schede avviate.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    if not is_campaign_empty(camp, db):
        raise HTTPException(
            status_code=400,
            detail=f"Impossibile eliminare l'annualità {camp.year}: contiene già schede avviate, dati o attività registrate dalle strutture. È consentito eliminare solo annualità vuote."
        )

    camp_year = camp.year
    was_active = camp.is_active

    # Log action
    log = ActivityLog(
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="CANCELLAZIONE_ANNUALITA",
        description=f"Cancellata l'annualità vuota {camp_year} da parte della Struttura di Coordinamento.",
        created_at=utc_now()
    )
    db.add(log)

    db.delete(camp)
    db.commit()

    if was_active:
        today = date.today()
        # Find candidate campaign for current or recent solar year not expired
        candidate = db.query(Campaign).filter(
            Campaign.end_date >= today
        ).order_by(Campaign.year.desc()).first()
        if candidate:
            candidate.is_active = True
            db.commit()
        sync_campaign_lifecycles(db)

    return {
        "success": True,
        "message": f"Annualità {camp_year} eliminata con successo."
    }


@router.get("/audit-logs")
def get_campaign_audit_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Restituisce lo storico delle operazioni di controllo e gestione delle annualità.
    """
    actions = [
        "NUOVA_ANNUALITA",
        "APERTURA_ANNUALITA",
        "CHIUSURA_ANNUALITA",
        "SOSPENSIONE_ANNUALITA",
        "RIATTIVAZIONE_ANNUALITA",
        "MODIFICA_DATE_ANNUALITA",
        "CANCELLAZIONE_ANNUALITA"
    ]
    logs = db.query(ActivityLog).filter(
        ActivityLog.action_type.in_(actions)
    ).order_by(ActivityLog.created_at.desc()).limit(50).all()

    return [
        {
            "id": l.id,
            "action_type": l.action_type,
            "user_name": l.user_name,
            "description": l.description,
            "created_at": l.created_at.isoformat() if l.created_at else None
        }
        for l in logs
    ]


@router.get("/{id}/departments", response_model=CampaignDepartmentsResponse)
def get_campaign_departments(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Restituisce l'elenco delle strutture che compongono il perimetro dell'annualità
    e quelle censite in anagrafica ma attualmente non incluse (disponibili per l'assegnazione).
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    all_departments = db.query(Department).order_by(Department.name.asc()).all()
    evals = db.query(Evaluation).filter(Evaluation.campaign_id == id).all()
    eval_by_dept = {e.department_id: e for e in evals}

    participating = []
    available = []

    for dept in all_departments:
        ref_count = db.query(User).filter(User.department_id == dept.id, User.role == "REFERENTE").count()
        ev = eval_by_dept.get(dept.id)
        if ev:
            can_remove = (
                not ev.is_submitted and
                ev.status == "NON_AVVIATA" and
                (ev.progress_percentage or 0) == 0 and
                not ev.service_name
            )
            participating.append(CampaignDepartmentItem(
                department_id=dept.id,
                id=dept.id,
                code=dept.code,
                name=dept.name,
                email_contact=dept.email_contact,
                email=dept.email_contact,
                description=dept.description,
                is_participating=True,
                evaluation_id=ev.id,
                status=ev.status,
                progress_percentage=ev.progress_percentage or 0,
                service_name=ev.service_name or "",
                is_service_confirmed=ev.is_service_confirmed or False,
                referents_count=ref_count,
                can_remove=can_remove
            ))
        else:
            available.append(CampaignDepartmentItem(
                department_id=dept.id,
                id=dept.id,
                code=dept.code,
                name=dept.name,
                email_contact=dept.email_contact,
                email=dept.email_contact,
                description=dept.description,
                is_participating=False,
                evaluation_id=None,
                status=None,
                progress_percentage=0,
                service_name="",
                is_service_confirmed=False,
                referents_count=ref_count,
                can_remove=False
            ))

    return CampaignDepartmentsResponse(
        campaign_id=camp.id,
        campaign_year=camp.year,
        participating_count=len(participating),
        available_count=len(available),
        participating=participating,
        available=available
    )


@router.post("/{id}/copy-from-previous")
def copy_departments_from_previous_campaign(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Importa le strutture partecipanti dall'annualità precedente nel ciclo selezionato.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    prev_camp = db.query(Campaign).filter(Campaign.year < camp.year).order_by(Campaign.year.desc()).first()
    if not prev_camp:
        raise HTTPException(status_code=400, detail="Nessuna annualità precedente trovata per ereditare le strutture.")

    prev_evals = db.query(Evaluation).filter(Evaluation.campaign_id == prev_camp.id).all()
    if not prev_evals:
        raise HTTPException(status_code=400, detail=f"L'annualità precedente ({prev_camp.year}) non ha strutture associate.")

    current_evals = db.query(Evaluation).filter(Evaluation.campaign_id == camp.id).all()
    current_dept_ids = set(e.department_id for e in current_evals)

    added_count = 0
    for p_ev in prev_evals:
        if p_ev.department_id not in current_dept_ids:
            new_eval = Evaluation(
                campaign_id=camp.id,
                department_id=p_ev.department_id,
                service_name="",
                service_description="",
                status="NON_AVVIATA",
                progress_percentage=0
            )
            db.add(new_eval)
            db.flush()
            for phase_num in range(1, 6):
                phase = EvaluationPhase(
                    evaluation_id=new_eval.id,
                    phase_number=phase_num,
                    phase_title=PHASE_TITLES.get(phase_num, f"Fase {phase_num}"),
                    content="",
                    status="NON_AVVIATA"
                )
                db.add(phase)
            current_dept_ids.add(p_ev.department_id)
            added_count += 1

    db.commit()

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="IMPORT_PERIMETRO_ANNUALE",
        description=f"Importato perimetro strutture dall'annualità {prev_camp.year} all'annualità {camp.year}: aggiunte {added_count} strutture.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    return {
        "success": True,
        "detail": f"Importate con successo {added_count} strutture dall'annualità {prev_camp.year}.",
        "message": f"Importate con successo {added_count} strutture dall'annualità {prev_camp.year}.",
        "added_count": added_count,
        "copied_count": added_count,
        "total_participating": len(current_dept_ids),
        "source_campaign_year": prev_camp.year
    }


@router.post("/{id}/departments")
def add_department_to_campaign(
    id: int,
    payload: AddDepartmentToCampaignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Include manualmente una struttura censita nel perimetro di una specifica annualità.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    dept = db.query(Department).filter(Department.id == payload.department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Struttura non trovata")

    existing = db.query(Evaluation).filter(
        Evaluation.campaign_id == camp.id,
        Evaluation.department_id == dept.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"La struttura '{dept.name}' è già inclusa nel perimetro dell'annualità {camp.year}")

    new_eval = Evaluation(
        campaign_id=camp.id,
        department_id=dept.id,
        service_name="",
        service_description="",
        status="NON_AVVIATA",
        progress_percentage=0
    )
    db.add(new_eval)
    db.flush()
    for phase_num in range(1, 6):
        phase = EvaluationPhase(
            evaluation_id=new_eval.id,
            phase_number=phase_num,
            phase_title=PHASE_TITLES.get(phase_num, f"Fase {phase_num}"),
            content="",
            status="NON_AVVIATA"
        )
        db.add(phase)

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=dept.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="STRUTTURA_AGGIUNTA_CAMPAGNA",
        description=f"Inclusa struttura '{dept.name}' [Cod. {dept.code}] nel perimetro dell'annualità {camp.year}",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    return {
        "success": True,
        "department_id": dept.id,
        "evaluation_id": new_eval.id,
        "message": f"Struttura '{dept.name}' inclusa con successo nell'annualità {camp.year}."
    }


@router.delete("/{id}/departments/{dept_id}")
def remove_department_from_campaign(
    id: int,
    dept_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Esclude una struttura dal perimetro annuale, purché non abbia già avviato le fasi.
    """
    camp = db.query(Campaign).filter(Campaign.id == id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Annualità non trovata")

    dept = db.query(Department).filter(Department.id == dept_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Struttura non trovata")

    ev = db.query(Evaluation).filter(
        Evaluation.campaign_id == camp.id,
        Evaluation.department_id == dept.id
    ).first()
    if not ev:
        raise HTTPException(status_code=404, detail="La struttura non partecipa a questa annualità")

    # Safety check
    has_phase_content = db.query(EvaluationPhase).filter(
        EvaluationPhase.evaluation_id == ev.id,
        EvaluationPhase.content != ""
    ).first() is not None

    if ev.is_submitted or ev.status not in ("NON_AVVIATA", None) or (ev.service_name and ev.service_name.strip()) or has_phase_content:
        raise HTTPException(
            status_code=400,
            detail=f"Impossibile escludere '{dept.name}': la struttura ha già avviato il procedimento o inserito dati nella valutazione partecipativa per l'anno {camp.year}."
        )

    db.delete(ev)
    db.commit()

    log = ActivityLog(
        campaign_id=camp.id,
        department_name=dept.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="STRUTTURA_ESCLUSA_CAMPAGNA",
        description=f"Esclusa struttura '{dept.name}' dal perimetro dell'annualità {camp.year}",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    return {
        "success": True,
        "message": f"Struttura '{dept.name}' esclusa con successo dal perimetro dell'annualità {camp.year}."
    }

