from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query, Response, Request
from sqlalchemy.orm import Session
from typing import List, Optional
import csv
import io
import re
from app.core.config import settings
from app.db.session import get_db
from app.db.models import Department, User, Campaign, Evaluation, EvaluationPhase, PHASE_TITLES, ActivityLog, utc_now
from app.schemas.department import (
    DepartmentResponse,
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentImportResult,
    DepartmentImportItemResult
)
from app.api.deps import get_current_user, require_coordinator

router = APIRouter()


def enrich_department(dept: Department, db: Session) -> DepartmentResponse:
    ref_count = db.query(User).filter(User.department_id == dept.id, User.role == "REFERENTE").count()
    return DepartmentResponse(
        id=dept.id,
        code=dept.code,
        name=dept.name,
        description=dept.description,
        email_contact=dept.email_contact,
        email=dept.email_contact,
        referents_count=ref_count
    )


def create_evaluation_for_dept(db: Session, campaign_id: int, dept_id: int):
    existing_eval = db.query(Evaluation).filter(
        Evaluation.campaign_id == campaign_id,
        Evaluation.department_id == dept_id
    ).first()
    if not existing_eval:
        eval_record = Evaluation(
            campaign_id=campaign_id,
            department_id=dept_id,
            service_name="",
            service_description="",
            status="NON_AVVIATA",
            progress_percentage=0
        )
        db.add(eval_record)
        db.flush()
        for p_num in range(1, 6):
            phase = EvaluationPhase(
                evaluation_id=eval_record.id,
                phase_number=p_num,
                phase_title=PHASE_TITLES.get(p_num, f"Fase {p_num}"),
                content="",
                status="NON_AVVIATA"
            )
            db.add(phase)


@router.get("/csv-template")
def get_csv_template(current_user: User = Depends(require_coordinator)):
    """
    Restituisce un file CSV di esempio con intestazioni standard per l'importazione
    delle strutture organizzative (Dipartimenti, Direzioni, Aree o Uffici).
    """
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow(["codice", "denominazione", "email_contatto", "descrizione"])
    writer.writerow([
        "AFFARI_GEN",
        "Dipartimento Affari Generali e Risorse Umane",
        "affarigenerali@ente.example.it",
        "Coordinamento generale, risorse umane e organizzazione"
    ])
    writer.writerow([
        "SERVIZI_CITT",
        "Direzione Servizi al Cittadino e URP",
        "servizicittadino@ente.example.it",
        "Sportelli anagrafici, relazioni con il pubblico e servizi demografici"
    ])
    writer.writerow([
        "TRANS_DIG",
        "Area Transizione Digitale e Innovazione",
        "transizionedigitale@ente.example.it",
        "Sistemi informativi, servizi online e digitalizzazione procedimenti"
    ])
    writer.writerow([
        "LAVORI_PUB",
        "Settore Lavori Pubblici e Patrimonio",
        "lavoripubblici@ente.example.it",
        "Progettazione, manutenzione infrastrutture e gestione patrimonio"
    ])

    csv_data = "\ufeff" + output.getvalue()  # Add BOM for Excel compatibility
    return Response(
        content=csv_data.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="template_strutture.csv"'}
    )


@router.get("", response_model=List[DepartmentResponse])
def get_departments(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    departments = db.query(Department).order_by(Department.name.asc()).all()
    return [enrich_department(d, db) for d in departments]


@router.get("/{id}", response_model=DepartmentResponse)
def get_department(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    dept = db.query(Department).filter(Department.id == id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Struttura non trovata")
    return enrich_department(dept, db)


@router.post("", response_model=DepartmentResponse)
def create_department(
    dept_in: DepartmentCreate,
    campaign_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    code_clean = dept_in.code.upper().strip()
    name_clean = dept_in.name.strip()

    existing = db.query(Department).filter(
        (Department.code == code_clean) | (Department.name == name_clean)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Struttura già presente con codice '{code_clean}' o denominazione specificata")

    contact_email = (dept_in.email_contact or dept_in.email or "").strip() or None
    dept = Department(
        code=code_clean,
        name=name_clean,
        description=dept_in.description.strip() if dept_in.description else None,
        email_contact=contact_email
    )
    db.add(dept)
    db.commit()
    db.refresh(dept)

    # Determine campaign association (only if explicitly requested)
    target_campaign_id = dept_in.campaign_id or campaign_id
    if target_campaign_id:
        create_evaluation_for_dept(db, target_campaign_id, dept.id)
        db.commit()

    # Log action
    log = ActivityLog(
        department_name=dept.name,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="STRUTTURA_CREATA",
        description=f"Creata nuova struttura '{dept.name}' [Cod. {dept.code}]",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    return enrich_department(dept, db)


@router.put("/{id}", response_model=DepartmentResponse)
def update_department(
    id: int,
    dept_in: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    dept = db.query(Department).filter(Department.id == id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Struttura non trovata")

    if dept_in.name is not None and dept_in.name.strip():
        dept.name = dept_in.name.strip()
    if dept_in.description is not None:
        dept.description = dept_in.description.strip()
    email_val = dept_in.email_contact if dept_in.email_contact is not None else dept_in.email
    if email_val is not None:
        dept.email_contact = email_val.strip() if email_val.strip() else None

    db.commit()
    db.refresh(dept)
    return enrich_department(dept, db)


_CODE_STOPWORDS = {
    "DIPART", "DIPARTIMENTO", "DIREZIONE", "GENERALE", "AREA", "SETTORE",
    "SERVIZIO", "UFFICIO", "SPECIALE", "STRUTTURA", "REG", "REGIONALE",
    "DELLA", "DELLE", "DEGLI", "DEI", "DEL", "DI", "DA", "E", "ED",
    "PER", "CON", "SUL", "SULLA", "L", "D", "ALL", "ALLA", "ALLE", "AL"
}


def generate_canonical_department_code(name: str, db: Session = None) -> str:
    """Genera un codice canonico leggibile e univoco a partire dalla denominazione della struttura."""
    cleaned = re.sub(r"[^A-Z0-9\s]", " ", name.upper())
    words = [w for w in cleaned.split() if w not in _CODE_STOPWORDS]
    if not words:
        words = [w for w in cleaned.split() if len(w) > 1]
    base = "_".join(words[:3])[:20].strip("_") if words else "STRUTTURA"

    if db is None:
        return base

    candidate = base
    suffix = 2
    while db.query(Department).filter(Department.code == candidate, Department.name != name).first():
        tail = f"_{suffix}"
        candidate = f"{base[:20 - len(tail)]}{tail}"
        suffix += 1
    return candidate


def process_csv_lines(lines: List[str], db: Session, target_campaign_id: Optional[int], current_user: User) -> DepartmentImportResult:
    """
    Parses and processes CSV records for organizational departments/structures.
    Supports comma, semicolon, tab delimiters, standard column headers,
    and single-column structure lists with automatic canonical code generation.
    """
    sample = "\n".join(lines[:5])
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=";,|\t")
        delimiter = dialect.delimiter
    except Exception:
        delimiter = ";" if ";" in sample else ("," if "," in sample else "\t")

    reader = csv.reader(lines, delimiter=delimiter)
    header = None
    results: List[DepartmentImportItemResult] = []
    created_count = 0
    updated_count = 0
    error_count = 0

    col_map = {}

    for row_idx, row in enumerate(reader, start=1):
        if not row or all(c.strip() == "" for c in row):
            continue

        if header is None:
            # Map headers
            header = [c.strip().lower().replace('"', '').replace("'", '') for c in row]
            for idx, col in enumerate(header):
                if col in ("codice", "code", "cod"):
                    col_map["code"] = idx
                elif any(k in col for k in ("denominazione", "nome", "name", "dipartimento", "struttura", "strutture")):
                    col_map["name"] = idx
                elif any(k in col for k in ("email", "email_contatto", "pec", "mail", "contatto")):
                    col_map["email"] = idx
                elif any(k in col for k in ("descrizione", "description", "note", "settore")):
                    col_map["desc"] = idx

            # If single column, name is col 0
            if len(header) == 1:
                col_map["name"] = 0
            elif "name" not in col_map:
                if "code" in col_map and col_map["code"] == 0 and len(header) > 1:
                    col_map["name"] = 1
                else:
                    col_map = {"code": 0, "name": 1, "email": 2, "desc": 3}
            continue

        # Extract values
        def get_val(key):
            idx = col_map.get(key)
            if idx is not None and idx < len(row):
                return row[idx].strip()
            return ""

        name = get_val("name")
        code = get_val("code").upper()
        email = get_val("email")
        desc = get_val("desc")

        if not name and len(row) == 1:
            name = row[0].strip()

        if not name:
            error_count += 1
            results.append(DepartmentImportItemResult(
                row=row_idx,
                code="NON_SPECIFICATO",
                name="NON_SPECIFICATO",
                status="ERRORE",
                message="Denominazione della struttura non specificata"
            ))
            continue

        code_provided = bool(code)
        if not code:
            code = generate_canonical_department_code(name, db=db)

        if code_provided:
            existing = db.query(Department).filter(Department.code == code).first()
        else:
            existing = db.query(Department).filter(
                (Department.code == code) | (Department.name == name)
            ).first()

        if existing:
            # Update existing department
            if name and code_provided:
                existing.name = name
            if email:
                existing.email_contact = email
            if desc:
                existing.description = desc
            dept_obj = existing
            updated_count += 1
            status_label = "AGGIORNATO"
            msg = "Dati della struttura aggiornati con successo"
        else:
            # Create new department
            if not desc:
                desc = f"Struttura organizzativa - {name}"
            new_dept = Department(
                code=code,
                name=name,
                email_contact=email or None,
                description=desc
            )
            db.add(new_dept)
            db.flush()
            dept_obj = new_dept
            created_count += 1
            status_label = "CREATO"
            msg = "Nuova struttura inserita in anagrafica"


        # Associate with campaign if requested
        if target_campaign_id:
            create_evaluation_for_dept(db, target_campaign_id, dept_obj.id)
            msg += f" e inclusa nella campagna ID {target_campaign_id}"

        results.append(DepartmentImportItemResult(
            row=row_idx,
            code=code,
            name=name,
            status=status_label,
            message=msg
        ))

    db.commit()

    # Log action
    log = ActivityLog(
        campaign_id=target_campaign_id,
        department_name=settings.ORG_NAME,
        user_id=current_user.id,
        user_name=current_user.full_name,
        action_type="CSV_IMPORT_STRUTTURE",
        description=f"Caricamento massivo strutture da CSV: {created_count} create, {updated_count} aggiornate, {error_count} errori.",
        created_at=utc_now()
    )
    db.add(log)
    db.commit()

    return DepartmentImportResult(
        total_processed=len(results),
        total_rows=len(results),
        created_count=created_count,
        updated_count=updated_count,
        error_count=error_count,
        errors_count=error_count,
        errors=[d.message for d in results if d.status == "ERRORE" and d.message],
        details=results
    )


@router.post("/import-csv", response_model=DepartmentImportResult)
async def import_departments_csv(
    request: Request,
    file: UploadFile = File(...),
    campaign_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_coordinator)
):
    """
    Importa massivamente le strutture organizzative da un file CSV.
    Permette di specificare un'annualità/campagna per associarvi contestualmente le strutture importate.
    Accetta campaign_id sia come parametro Form che come Query parameter.
    """
    if campaign_id is None:
        q_cid = request.query_params.get("campaign_id")
        if q_cid and q_cid.strip().isdigit():
            campaign_id = int(q_cid.strip())

    content_bytes = await file.read()
    if not content_bytes:
        raise HTTPException(status_code=400, detail="Il file CSV caricato è vuoto")

    # Try utf-8, then utf-8-sig, then latin-1
    text = None
    for enc in ("utf-8-sig", "utf-8", "latin-1", "iso-8859-1"):
        try:
            text = content_bytes.decode(enc)
            break
        except Exception:
            continue

    if not text:
        raise HTTPException(status_code=400, detail="Impossibile decodificare il file CSV (codifica non supportata)")

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        raise HTTPException(status_code=400, detail="Nessuna riga valida trovata nel file CSV")

    return process_csv_lines(lines, db, campaign_id, current_user)
