import os
from datetime import date
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import engine, Base, SessionLocal
from app.db.models import (
    Campaign,
    User,
    CommunicationTemplate,
)


DEFAULT_COMMUNICATION_TEMPLATES = [
    {
        "code": "PRESTAZIONE_SCELTA",
        "title": "Comunicazione della prestazione scelta (Fase 1)",
        "category": "FASE_1",
        "subject": "[Valutazione Partecipativa {anno_campagna}] Fase 1: Comunicazione della prestazione scelta - {dipartimento}",
        "body": (
            "Gentile {nome_referente},\n"
            "in qualità di Referente per la Valutazione Partecipativa di {dipartimento} ({codice_struttura}),\n\n"
            "con la presente si ricorda che, nell'ambito del ciclo annuale di {titolo_campagna}, "
            "è necessario completare e formalizzare la Fase 1: \"Scelta della prestazione erogata da sottomettere a valutazione partecipativa\".\n\n"
            "Riepilogo stato attuale per la Sua struttura:\n"
            "• Struttura: {dipartimento}\n"
            "• Referente designato: {nome_referente} ({email_referente})\n"
            "• Prestazione indicata: {prestazione_scelta}\n"
            "• Stato validazione: {stato_prestazione}\n\n"
            "La invitiamo ad accedere tempestivamente alla piattaforma istituzionale per inserire o aggiornare la prestazione individuata "
            "e la relativa motivazione, affinché la Struttura di Coordinamento possa procedere alla prescritta validazione e consentire l'avvio delle fasi successive.\n\n"
            "Piattaforma istituzionale:\n"
            "{link_piattaforma}\n\n"
            "Cordiali saluti,\n"
            "Struttura di Coordinamento Valutazione Partecipativa\n"
            "{ente}"
        )
    },
    {
        "code": "TERMINE_ULTIMO",
        "title": "Termine ultimo per completare le 5 fasi del ciclo",
        "category": "SCADENZE",
        "subject": "[AVVISO SCADENZA] Termine ultimo completamento 5 Fasi Valutazione Partecipativa {anno_campagna} - {dipartimento}",
        "body": (
            "Gentile {nome_referente},\n"
            "in riferimento al ciclo di {titolo_campagna} per {dipartimento} ({codice_struttura}),\n\n"
            "si rammenta che il termine ultimo improrogabile per il completamento di tutte le 5 Fasi della valutazione partecipativa "
            "e la trasmissione formale della documentazione finale è fissato al:\n"
            ">>> {data_termine} <<<\n\n"
            "Stato di avanzamento registrato alla data odierna:\n"
            "• Struttura: {dipartimento}\n"
            "• Prestazione erogata: {prestazione_scelta}\n"
            "• Stato complessivo: {stato_valutazione}\n"
            "• Avanzamento iter: {avanzamento_percentuale}\n\n"
            "Si raccomanda di finalizzare con sollecitudine le fasi residue, verificare i verbali e i questionari caricati "
            "e procedere alla trasmissione formale tramite la piattaforma prima della scadenza indicata.\n\n"
            "Piattaforma istituzionale:\n"
            "{link_piattaforma}\n\n"
            "Restiamo a disposizione per qualsiasi supporto tecnico o metodologico.\n\n"
            "Distinti saluti,\n"
            "Struttura di Coordinamento Valutazione Partecipativa\n"
            "{ente}"
        )
    },
    {
        "code": "ATTIVAZIONE_QUESTIONARI",
        "title": "Attivazione dei questionari di Customer Satisfaction (Fase 5)",
        "category": "FASE_5",
        "subject": "[Valutazione Partecipativa {anno_campagna}] Avvio Fase 5: Attivazione e somministrazione questionari di Customer Satisfaction",
        "body": (
            "Gentile {nome_referente},\n"
            "per {dipartimento} ({codice_struttura}),\n\n"
            "in relazione al percorso di {titolo_campagna} incentrato sulla prestazione:\n"
            "\"{prestazione_scelta}\"\n\n"
            "si comunica l'avvio della Fase 5: \"Customer satisfaction\".\n"
            "In questa fase è necessario provvedere all'attivazione e alla somministrazione dei questionari di rilevazione "
            "della soddisfazione agli utenti e cittadini beneficiari del servizio erogato.\n\n"
            "Indicazioni operative per la Fase 5:\n"
            "1. Predisporre i questionari di gradimento (online o cartacei) secondo le linee guida dell'Ente.\n"
            "2. Raccogliere le valutazioni degli utenti garantendo il rigoroso anonimato delle risposte.\n"
            "3. Elaborare i dati raccolti, sintetizzare gli esiti nella scheda di Fase 5 e allegare il report analitico.\n\n"
            "Per registrare le evidenze e monitorare i progressi:\n"
            "{link_piattaforma}\n\n"
            "Il Coordinamento rimane a supporto per qualsiasi chiarimento metodologico sulle metriche di rilevazione.\n\n"
            "Cordiali saluti,\n"
            "Struttura di Coordinamento Valutazione Partecipativa\n"
            "{ente}"
        )
    }
]


def _run_schema_migrations() -> None:
    """Apply safe incremental SQLite column migrations for upgrades from older schemas."""
    migrations = [
        "ALTER TABLE campaigns ADD COLUMN is_suspended BOOLEAN DEFAULT 0",
        "ALTER TABLE campaigns ADD COLUMN notes_guidelines TEXT",
        "ALTER TABLE evaluations ADD COLUMN is_service_confirmed BOOLEAN DEFAULT 0",
        "ALTER TABLE evaluations ADD COLUMN service_confirmed_at DATETIME",
        "ALTER TABLE evaluations ADD COLUMN service_confirmed_by_user_id INTEGER",
        "ALTER TABLE activity_logs ADD COLUMN ip_address VARCHAR(50)",
        "ALTER TABLE activity_logs ADD COLUMN user_agent VARCHAR(255)",
        "ALTER TABLE activity_logs ADD COLUMN campaign_id INTEGER",
    ]
    with engine.connect() as conn:
        for stmt in migrations:
            try:
                conn.execute(text(stmt))
                conn.commit()
            except Exception:
                pass
        try:
            conn.execute(text("""
                UPDATE activity_logs
                SET campaign_id = (SELECT campaign_id FROM evaluations WHERE evaluations.id = activity_logs.evaluation_id)
                WHERE evaluation_id IS NOT NULL AND campaign_id IS NULL
            """))
            conn.commit()
        except Exception:
            pass


def init_db(db: Session = None):
    """
    Inizializza lo schema del database in modo pulito (senza dati operativi, strutture o referenti di esempio).
    Al primo avvio su database vuoto crea esclusivamente:
    - 1 account Coordinatore iniziale configurabile da variabili d'ambiente (ADMIN_EMAIL / ADMIN_PASSWORD)
    - 1 annualità vuota per l'anno solare corrente (priva di strutture/schede precaricate)
    - 3 modelli istituzionali di comunicazione di base
    """
    Base.metadata.create_all(bind=engine)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    _run_schema_migrations()

    close_session = False
    if db is None:
        db = SessionLocal()
        close_session = True

    try:
        # 1. Bootstrap initial Coordinator ONLY if no coordinator exists yet
        admin = db.query(User).filter(User.role == "COORDINATORE").first()
        if not admin:
            admin = User(
                email=settings.ADMIN_EMAIL.strip().lower(),
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
                full_name=settings.ADMIN_FULL_NAME.strip() or "Struttura di Coordinamento",
                role="COORDINATORE",
                department_id=None,
                phone=settings.ADMIN_PHONE.strip() or None,
                job_title=settings.ADMIN_JOB_TITLE.strip() or "Ufficio di Coordinamento Valutazione Partecipativa",
                is_active=True
            )
            db.add(admin)
            db.flush()

        # 2. Initialize an empty active campaign for the current calendar year ONLY when no campaigns exist
        if db.query(Campaign).count() == 0:
            current_year = date.today().year
            campaign_current = Campaign(
                year=current_year,
                title=f"Valutazione Partecipativa {current_year}",
                description=(
                    f"Ciclo annuale di valutazione partecipativa delle prestazioni erogate "
                    f"(1 Gennaio - 31 Dicembre {current_year})."
                ),
                start_date=date(current_year, 1, 1),
                end_date=date(current_year, 12, 31),
                is_active=True,
                is_suspended=False
            )
            db.add(campaign_current)
            db.flush()

        # 3. Ensure default institutional communication templates exist
        for tmpl_data in DEFAULT_COMMUNICATION_TEMPLATES:
            existing_tmpl = db.query(CommunicationTemplate).filter(
                CommunicationTemplate.code == tmpl_data["code"]
            ).first()
            if not existing_tmpl:
                tmpl = CommunicationTemplate(
                    code=tmpl_data["code"],
                    title=tmpl_data["title"],
                    category=tmpl_data["category"],
                    subject=tmpl_data["subject"],
                    body=tmpl_data["body"],
                    is_default=True,
                    created_by_user_id=admin.id if admin else None
                )
                db.add(tmpl)

        db.commit()
    finally:
        if close_session:
            db.close()


if __name__ == "__main__":
    init_db()
