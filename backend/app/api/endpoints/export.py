from fastapi import APIRouter, Depends, Response, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import csv
import io
from app.db.session import get_db
from app.db.models import Evaluation, Campaign, Department, User, EvaluationPhase
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()

@router.get("/summary")
def get_summary_metrics(
    campaign_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not campaign_id:
        active_campaign = db.query(Campaign).filter(Campaign.is_active == True).first()
        campaign_id = active_campaign.id if active_campaign else None

    if not campaign_id:
        return {
            "total_departments": 0,
            "started_departments": 0,
            "completed_departments": 0,
            "average_progress": 0,
            "phases_completed_count": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        }

    evaluations = db.query(Evaluation).filter(Evaluation.campaign_id == campaign_id).all()
    total = len(evaluations)
    if total == 0:
        return {
            "total_departments": 0,
            "started_departments": 0,
            "completed_departments": 0,
            "average_progress": 0,
            "phases_completed_count": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        }

    started = sum(1 for e in evaluations if e.status in ("IN_CORSO", "COMPLETATA") or e.progress_percentage > 0)
    completed = sum(1 for e in evaluations if e.status == "COMPLETATA" or e.progress_percentage == 100)
    avg_progress = round(sum(e.progress_percentage for e in evaluations) / total, 1)

    phases_count = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for e in evaluations:
        for p in e.phases:
            if p.status == "COMPLETATA":
                phases_count[p.phase_number] = phases_count.get(p.phase_number, 0) + 1

    return {
        "total_departments": total,
        "started_departments": started,
        "completed_departments": completed,
        "average_progress": avg_progress,
        "phases_completed_count": phases_count
    }

@router.get("/csv")
def export_evaluations_csv(
    campaign_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    if not campaign_id:
        active_campaign = db.query(Campaign).filter(Campaign.is_active == True).first()
        campaign_id = active_campaign.id if active_campaign else None

    evaluations = db.query(Evaluation).join(Department).filter(Evaluation.campaign_id == campaign_id).order_by(Department.name.asc()).all()

    output = io.StringIO()
    # Add BOM for excel utf-8 recognition
    output.write('\ufeff')
    writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_ALL)

    # Header
    writer.writerow([
        "Codice Dipartimento",
        "Nome Dipartimento",
        "Prestazione Erogata Sottoposta",
        "Descrizione Sintetica Prestazione",
        "Stato Globale",
        "Avanzamento (%)",
        "Stato Fase 1 (Scelta Prestazione)",
        "Operato Fase 1",
        "Stato Fase 2 (Mapping Stakeholders)",
        "Operato Fase 2",
        "Stato Fase 3 (Focus Group)",
        "Operato Fase 3",
        "Stato Fase 4 (Miglioramenti Criticità)",
        "Operato Fase 4",
        "Stato Fase 5 (Customer Satisfaction)",
        "Operato Fase 5",
        "Ultimo Aggiornamento"
    ])

    for ev in evaluations:
        phases_by_num = {p.phase_number: p for p in ev.phases}
        row = [
            ev.department.code,
            ev.department.name,
            ev.service_name or "Non definita",
            ev.service_description or "",
            ev.status,
            f"{ev.progress_percentage}%"
        ]
        for p_idx in range(1, 6):
            p = phases_by_num.get(p_idx)
            if p:
                row.append(p.status)
                row.append((p.content or "").replace("\r", " ").replace("\n", " "))
            else:
                row.append("NON_AVVIATA")
                row.append("")
        
        row.append(ev.updated_at.strftime("%Y-%m-%d %H:%M:%S") if ev.updated_at else "")
        writer.writerow(row)

    csv_data = output.getvalue()
    filename = f"monitoraggio_valutazione_partecipativa_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"

    return Response(
        content=csv_data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
