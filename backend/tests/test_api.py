import io
import os
import shutil
import tempfile
import uuid
from datetime import date, datetime

# Configure an isolated temporary SQLite DB and upload directory before importing app modules
_TEST_TMP_DIR = tempfile.mkdtemp(prefix="val_part_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_TEST_TMP_DIR, 'test_valutazione.db')}"
os.environ["UPLOAD_DIR"] = os.path.join(_TEST_TMP_DIR, "attachments")
os.environ["ADMIN_EMAIL"] = "admin.test@ente.example.it"
os.environ["ADMIN_PASSWORD"] = "TestAdmin2026!"
os.environ["ORG_NAME"] = "Ente Pubblico di Test"
os.environ["ORG_EMAIL"] = "coordinamento@ente.example.it"

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.db.models import Campaign, Department, Evaluation, EvaluationPhase, PHASE_TITLES
from app.main import app

ADMIN_EMAIL = settings.ADMIN_EMAIL
ADMIN_PASSWORD = settings.ADMIN_PASSWORD
REF_PASSWORD = "ReferenteTest2026!"

client = TestClient(app)


def _login(email: str, password: str) -> dict:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture(scope="session", autouse=True)
def setup_and_teardown_test_db():
    init_db()
    yield
    shutil.rmtree(_TEST_TMP_DIR, ignore_errors=True)


def test_health_and_public_config():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    cfg_res = client.get("/api/config/public")
    assert cfg_res.status_code == 200
    cfg = cfg_res.json()
    assert cfg["org_name"] == "Ente Pubblico di Test"
    assert cfg["org_email"] == "coordinamento@ente.example.it"
    assert "SECRET_KEY" not in cfg
    assert "ADMIN_PASSWORD" not in cfg


def test_clean_bootstrap_has_no_preloaded_data():
    """Al primo avvio il DB non deve contenere strutture, referenti, schede o archivi precaricati."""
    headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    depts = client.get("/api/departments", headers=headers).json()
    assert depts == []

    evals = client.get("/api/evaluations", headers=headers).json()
    assert evals == []

    users = client.get("/api/auth/users", headers=headers).json()
    assert len(users) == 1
    assert users[0]["role"] == "COORDINATORE"
    assert users[0]["email"] == ADMIN_EMAIL

    campaigns = client.get("/api/campaigns", headers=headers).json()
    assert len(campaigns) == 1
    assert campaigns[0]["year"] == date.today().year
    assert campaigns[0]["is_active"] is True
    assert campaigns[0]["evaluations_count"] == 0

    templates = client.get("/api/communications/templates", headers=headers).json()
    assert len(templates) == 3
    for t in templates:
        assert "{ente}" in (t["body"] or "")

    # Running init_db() again must be idempotent and must not duplicate records
    init_db()
    assert len(client.get("/api/auth/users", headers=headers).json()) == 1
    assert len(client.get("/api/campaigns", headers=headers).json()) == 1


@pytest.fixture(scope="session")
def test_fixtures():
    """Crea tramite API un set minimo di strutture e referenti per i test di integrazione."""
    # Ensure clean bootstrap test has run first if executed via fixture order
    init_db()
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    active_camp = client.get("/api/campaigns/active", headers=coord_headers).json()
    camp_id = active_camp["id"]

    # Create 2 structures associated with active campaign
    dept1 = client.post(
        f"/api/departments?campaign_id={camp_id}",
        headers=coord_headers,
        json={
            "code": "SERVIZI_CITT",
            "name": "Direzione Servizi al Cittadino",
            "email_contact": "servizicittadino@ente.example.it",
            "description": "Sportelli al pubblico e servizi demografici"
        }
    ).json()

    dept2 = client.post(
        f"/api/departments?campaign_id={camp_id}",
        headers=coord_headers,
        json={
            "code": "AFFARI_GEN",
            "name": "Dipartimento Affari Generali",
            "email_contact": "affarigenerali@ente.example.it",
            "description": "Coordinamento amministrativo e risorse umane"
        }
    ).json()

    # Create 2 referents for dept1 and 1 for dept2
    ref1 = client.post(
        "/api/auth/users",
        headers=coord_headers,
        json={
            "email": "mario.rossi@ente.example.it",
            "password": REF_PASSWORD,
            "full_name": "Dott. Mario Rossi",
            "role": "REFERENTE",
            "department_id": dept1["id"],
            "phone": "000 1234561",
            "job_title": "Funzionario Direttivo"
        }
    ).json()

    ref2 = client.post(
        "/api/auth/users",
        headers=coord_headers,
        json={
            "email": "laura.bianchi@ente.example.it",
            "password": REF_PASSWORD,
            "full_name": "Dott.ssa Laura Bianchi",
            "role": "REFERENTE",
            "department_id": dept1["id"],
            "phone": "000 1234562",
            "job_title": "Istruttore Direttivo"
        }
    ).json()

    ref3 = client.post(
        "/api/auth/users",
        headers=coord_headers,
        json={
            "email": "paolo.verdi@ente.example.it",
            "password": REF_PASSWORD,
            "full_name": "Dott. Paolo Verdi",
            "role": "REFERENTE",
            "department_id": dept2["id"],
            "phone": "000 1234563",
            "job_title": "Responsabile Procedimento"
        }
    ).json()

    return {
        "campaign_id": camp_id,
        "current_year": active_camp["year"],
        "dept1": dept1,
        "dept2": dept2,
        "ref1": ref1,
        "ref2": ref2,
        "ref3": ref3,
    }


def test_login_invalid_password():
    response = client.post("/api/auth/login", json={
        "email": ADMIN_EMAIL,
        "password": "WrongPassword!"
    })
    assert response.status_code == 401


def test_get_evaluations_as_coordinator(test_fixtures):
    headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    response = client.get("/api/evaluations", headers=headers)
    assert response.status_code == 200
    evals = response.json()
    assert len(evals) >= 2
    for item in evals:
        assert "phases_status" in item
        assert "progress_percentage" in item
        assert "is_submitted" in item


def test_service_crystallization_and_phase_progress(test_fixtures):
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    evals = client.get("/api/evaluations", headers=ref_headers).json()
    assert len(evals) == 1
    eval_id = evals[0]["id"]

    # Confirm & crystallize service in Phase 1
    confirm_res = client.post(
        f"/api/evaluations/{eval_id}/confirm-service",
        headers=ref_headers,
        json={
            "service_name": "Rilascio certificati anagrafici online",
            "service_description": "Ufficio Servizi Demografici"
        }
    )
    assert confirm_res.status_code == 200
    assert confirm_res.json()["is_service_confirmed"] is True

    # Referent cannot alter crystallized service name
    locked_res = client.put(
        f"/api/evaluations/{eval_id}/service-name",
        headers=ref_headers,
        json={"service_name": "Tentativo modifica non consentita"}
    )
    assert locked_res.status_code in (400, 403)

    # Coordinator can unlock service if needed
    unlock_res = client.post(f"/api/evaluations/{eval_id}/unlock-service", headers=coord_headers)
    assert unlock_res.status_code == 200
    assert unlock_res.json()["is_service_confirmed"] is False

    # Re-confirm service
    client.post(
        f"/api/evaluations/{eval_id}/confirm-service",
        headers=ref_headers,
        json={
            "service_name": "Rilascio certificati anagrafici online",
            "service_description": "Ufficio Servizi Demografici"
        }
    )

    # Complete phases 1, 2, 3 and 4
    for p_num in (1, 2, 3, 4):
        phase_res = client.put(
            f"/api/evaluations/{eval_id}/phases/{p_num}",
            headers=ref_headers,
            json={
                "content": f"Attività dettagliata svolta per la Fase {p_num}.",
                "status": "COMPLETATA"
            }
        )
        assert phase_res.status_code == 200
        assert phase_res.json()["status"] == "COMPLETATA"

    detail = client.get(f"/api/evaluations/{eval_id}", headers=ref_headers).json()
    assert detail["progress_percentage"] == 80


def test_final_report_generation_submission_and_locking(test_fixtures):
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    evals = client.get("/api/evaluations", headers=ref_headers).json()
    eval_id = evals[0]["id"]

    # Generate final report from 5 phases
    gen_res = client.post(f"/api/evaluations/{eval_id}/generate-final-report", headers=ref_headers)
    assert gen_res.status_code == 200
    report_text = gen_res.json()["final_report"]
    assert "RELAZIONE FINALE DI VALUTAZIONE PARTECIPATIVA" in report_text
    assert "ENTE PUBBLICO DI TEST" in report_text
    assert "FASE 1:" in report_text
    assert "FASE 2:" in report_text

    # Edit final report
    custom_report = report_text + "\nNote aggiuntive del referente."
    update_res = client.put(
        f"/api/evaluations/{eval_id}/final-report",
        headers=ref_headers,
        json={"final_report": custom_report}
    )
    assert update_res.status_code == 200
    assert "Note aggiuntive" in update_res.json()["final_report"]

    # Submit final report
    submit_res = client.post(f"/api/evaluations/{eval_id}/submit", headers=ref_headers)
    assert submit_res.status_code == 200
    assert submit_res.json()["status"] == "TRASMESSO"
    assert submit_res.json()["is_submitted"] is True

    # Referent cannot modify after submission
    modify_attempt = client.put(
        f"/api/evaluations/{eval_id}/phases/1",
        headers=ref_headers,
        json={"content": "Tentativo di modifica non consentito", "status": "COMPLETATA"}
    )
    assert modify_attempt.status_code == 400
    assert "già stata trasmessa" in modify_attempt.json()["detail"]

    # Coordinator reopens evaluation
    reopen_res = client.post(
        f"/api/evaluations/{eval_id}/reopen",
        headers=coord_headers,
        json={"reason": "Richiesta integrazione sui dati di customer satisfaction"}
    )
    assert reopen_res.status_code == 200
    assert reopen_res.json()["is_submitted"] is False

    # Referent can modify again
    modify_success = client.put(
        f"/api/evaluations/{eval_id}/phases/1",
        headers=ref_headers,
        json={"content": "Operato aggiornato dopo riapertura", "status": "COMPLETATA"}
    )
    assert modify_success.status_code == 200


def test_historical_archive_read_only(test_fixtures):
    """Verifica che un'annualità chiusa in archivio storico sia rigorosamente in sola lettura."""
    past_year = test_fixtures["current_year"] - 1
    db = SessionLocal()
    try:
        past_camp = Campaign(
            year=past_year,
            title=f"Valutazione Partecipativa {past_year}",
            description="Archivio storico di test",
            start_date=date(past_year, 1, 1),
            end_date=date(past_year, 12, 31),
            is_active=False
        )
        db.add(past_camp)
        db.flush()

        ev_past = Evaluation(
            campaign_id=past_camp.id,
            department_id=test_fixtures["dept1"]["id"],
            service_name="Servizio storico archiviato",
            service_description="Ufficio competente",
            status="TRASMESSO",
            progress_percentage=100,
            is_submitted=True,
            submitted_at=datetime(past_year, 12, 20, 10, 0),
            final_report="Relazione finale storica archiviata"
        )
        db.add(ev_past)
        db.flush()
        for p_num in range(1, 6):
            db.add(EvaluationPhase(
                evaluation_id=ev_past.id,
                phase_number=p_num,
                phase_title=PHASE_TITLES[p_num],
                content=f"Contenuto storico fase {p_num}",
                status="COMPLETATA"
            ))
        db.commit()
        past_camp_id = past_camp.id
        ev_past_id = ev_past.id
    finally:
        db.close()

    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    evals_past = client.get(f"/api/evaluations?campaign_id={past_camp_id}", headers=ref_headers).json()
    assert len(evals_past) == 1
    assert evals_past[0]["is_submitted"] is True

    mod_res = client.put(
        f"/api/evaluations/{ev_past_id}/service-name",
        headers=ref_headers,
        json={"service_name": "Nuovo titolo non consentito"}
    )
    assert mod_res.status_code == 400
    assert "archivio storico" in mod_res.json()["detail"]


def test_coordination_note(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    evals = client.get("/api/evaluations", headers=coord_headers).json()
    eval_id = evals[0]["id"]

    note_res = client.post(
        f"/api/evaluations/{eval_id}/notes",
        headers=coord_headers,
        json={
            "content": "Si ricorda alla struttura di concludere la fase di mapping entro fine mese.",
            "phase_number": 2
        }
    )
    assert note_res.status_code == 200
    note_id = note_res.json()["id"]

    resolve_res = client.put(
        f"/api/evaluations/notes/{note_id}/resolve",
        headers=coord_headers,
        json={"is_resolved": True}
    )
    assert resolve_res.status_code == 200
    assert resolve_res.json()["is_resolved"] is True


def test_export_csv_and_summary(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    summary_res = client.get("/api/export/summary", headers=coord_headers)
    assert summary_res.status_code == 200
    assert summary_res.json()["total_departments"] >= 2

    res = client.get("/api/export/csv", headers=coord_headers)
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Direzione Servizi al Cittadino" in res.text


def test_referents_registry_and_multi_referent_support(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    users = client.get("/api/auth/users", headers=coord_headers).json()
    dept1_refs = [u for u in users if u["department_code"] == "SERVIZI_CITT"]
    assert len(dept1_refs) == 2

    # Search filter
    found = client.get("/api/auth/users?search=Bianchi", headers=coord_headers).json()
    assert any("Laura Bianchi" in u["full_name"] for u in found)

    # Create, update, delete a temporary referent
    new_user_res = client.post(
        "/api/auth/users",
        headers=coord_headers,
        json={
            "email": "nuovo.referente@ente.example.it",
            "password": REF_PASSWORD,
            "full_name": "Dott. Test Referente",
            "role": "REFERENTE",
            "department_id": test_fixtures["dept1"]["id"],
            "phone": "000 9999999",
            "job_title": "Collaboratore Amministrativo"
        }
    )
    assert new_user_res.status_code == 200
    user_id = new_user_res.json()["id"]

    update_res = client.put(
        f"/api/auth/users/{user_id}",
        headers=coord_headers,
        json={"phone": "000 8888888", "job_title": "Istruttore Direttivo"}
    )
    assert update_res.status_code == 200
    assert update_res.json()["phone"] == "000 8888888"

    del_res = client.delete(f"/api/auth/users/{user_id}", headers=coord_headers)
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True


def test_support_tickets_lifecycle_and_open_count(test_fixtures):
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    create_res = client.post(
        "/api/support/tickets",
        headers=ref_headers,
        json={
            "category": "TECNICO",
            "priority": "URGENTE",
            "phase_number": 5,
            "title": "Difficoltà caricamento questionari Customer Satisfaction",
            "description": "Errore di salvataggio dei risultati del questionario.",
            "contact_phone": "000 1234561"
        }
    )
    assert create_res.status_code == 200
    ticket = create_res.json()
    assert ticket["status"] == "APERTA"
    assert ticket["department_code"] == "SERVIZI_CITT"
    ticket_id = ticket["id"]

    # Check open_tickets_count in evaluations matrix
    evals = client.get("/api/evaluations", headers=coord_headers).json()
    dept1_ev = next(e for e in evals if e["department_code"] == "SERVIZI_CITT")
    assert dept1_ev["open_tickets_count"] >= 1

    # Coordinator resolves ticket
    update_res = client.put(
        f"/api/support/tickets/{ticket_id}",
        headers=coord_headers,
        json={"status": "RISOLTA", "resolution_notes": "Problema verificato e risolto."}
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "RISOLTA"
    assert update_res.json()["resolved_at"] is not None

    del_res = client.delete(f"/api/support/tickets/{ticket_id}", headers=coord_headers)
    assert del_res.status_code == 200


def test_evaluation_single_pdf_download(test_fixtures):
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    evals = client.get("/api/evaluations", headers=ref_headers).json()
    eval_id = evals[0]["id"]

    pdf_res = client.get(f"/api/evaluations/{eval_id}/pdf", headers=ref_headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert "Relazione_Finale_Valutazione_Partecipativa_" in pdf_res.headers["content-disposition"]
    assert pdf_res.content.startswith(b"%PDF-")
    assert len(pdf_res.content) > 1000


def test_create_new_annual_campaign_lifecycle(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    current_year = test_fixtures["current_year"]
    next_year = current_year + 1

    # Invalid jump (max_year + 2) must be rejected
    invalid_res = client.post(
        "/api/campaigns",
        headers=coord_headers,
        json={"year": current_year + 2, "is_active": True}
    )
    assert invalid_res.status_code == 400

    # Valid progressive year creation
    create_res = client.post(
        "/api/campaigns",
        headers=coord_headers,
        json={"year": next_year, "is_active": True}
    )
    assert create_res.status_code == 200
    camp = create_res.json()
    assert camp["year"] == next_year
    assert camp["is_active"] is True

    # Inherited evaluations initialized cleanly
    evals = client.get(f"/api/evaluations?campaign_id={camp['id']}", headers=coord_headers).json()
    assert len(evals) >= 2
    for ev in evals:
        assert ev["status"] == "NON_AVVIATA"
        assert ev["progress_percentage"] == 0

    # Previous campaign is now inactive
    c_list = client.get("/api/campaigns", headers=coord_headers).json()
    c_curr = next(c for c in c_list if c["year"] == current_year)
    assert c_curr["is_active"] is False

    # Deactivate new campaign & reactivate current year
    assert client.post(f"/api/campaigns/{camp['id']}/deactivate", headers=coord_headers).status_code == 200
    assert client.post(f"/api/campaigns/{c_curr['id']}/activate", headers=coord_headers).status_code == 200

    # Suspend & resume current year
    susp = client.post(f"/api/campaigns/{c_curr['id']}/suspend", headers=coord_headers)
    assert susp.status_code == 200
    assert susp.json()["status_label"] == "SOSPESA"

    resm = client.post(f"/api/campaigns/{c_curr['id']}/resume", headers=coord_headers)
    assert resm.status_code == 200
    assert resm.json()["status_label"] == "IN_CORSO"

    # Audit logs recorded
    audit_actions = [a["action_type"] for a in client.get("/api/campaigns/audit-logs", headers=coord_headers).json()]
    assert "SOSPENSIONE_ANNUALITA" in audit_actions
    assert "RIATTIVAZIONE_ANNUALITA" in audit_actions

    # Non-empty current campaign cannot be deleted
    del_nonempty = client.delete(f"/api/campaigns/{c_curr['id']}", headers=coord_headers)
    assert del_nonempty.status_code == 400

    # Empty next-year campaign CAN be deleted
    del_empty = client.delete(f"/api/campaigns/{camp['id']}", headers=coord_headers)
    assert del_empty.status_code == 200


def test_unknown_api_endpoint_returns_404():
    response = client.get("/api/v1/nonexistent-endpoint")
    assert response.status_code == 404


def test_login_rate_limiting():
    from app.core.rate_limit import login_limiter
    login_limiter.reset()

    test_email = "test_bruteforce@ente.example.it"
    for _ in range(5):
        res = client.post("/api/auth/login", json={
            "email": test_email,
            "password": "WrongPassword123!"
        })
        assert res.status_code == 401

    blocked_res = client.post("/api/auth/login", json={
        "email": test_email,
        "password": "WrongPassword123!"
    })
    assert blocked_res.status_code == 429
    assert "Troppi tentativi di accesso falliti" in blocked_res.json()["detail"]
    login_limiter.reset()


def test_evaluation_phase_attachments_lifecycle(test_fixtures):
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    eval_id = client.get("/api/evaluations", headers=ref_headers).json()[0]["id"]

    # Reject disallowed extension
    bad_upload = client.post(
        f"/api/evaluations/{eval_id}/phases/1/attachments",
        headers=ref_headers,
        files={"file": ("malware.exe", io.BytesIO(b"bad"), "application/x-msdownload")}
    )
    assert bad_upload.status_code == 400

    # Upload valid PDF
    sample_content = b"%PDF-1.4 Verbale tavolo tecnico di test"
    upload_res = client.post(
        f"/api/evaluations/{eval_id}/phases/1/attachments",
        headers=ref_headers,
        files={"file": ("verbale_test.pdf", io.BytesIO(sample_content), "application/pdf")}
    )
    assert upload_res.status_code == 200
    att_id = upload_res.json()["id"]

    # List, download, delete
    atts = client.get(f"/api/evaluations/{eval_id}/phases/1/attachments", headers=ref_headers).json()
    assert any(a["id"] == att_id for a in atts)

    dl = client.get(f"/api/evaluations/{eval_id}/phases/1/attachments/{att_id}/download", headers=ref_headers)
    assert dl.status_code == 200
    assert dl.content == sample_content

    del_res = client.delete(f"/api/evaluations/{eval_id}/phases/1/attachments/{att_id}", headers=ref_headers)
    assert del_res.status_code == 200


def test_departments_csv_template_and_imports(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)

    # 1. Template download
    tmpl_res = client.get("/api/departments/csv-template", headers=coord_headers)
    assert tmpl_res.status_code == 200
    assert "codice;denominazione;email_contatto;descrizione" in tmpl_res.text
    assert "ente.example.it" in tmpl_res.text

    # 2. Semicolon-delimited import
    code1 = f"TCSV_{uuid.uuid4().hex[:6].upper()}"
    code2 = f"TCSV_{uuid.uuid4().hex[:6].upper()}"
    csv_semi = (
        f"codice;denominazione;email;descrizione\n"
        f"{code1};Area Transizione Digitale;digitale@ente.example.it;Servizi online\n"
        f"{code2};Settore Politiche Giovanili;giovani@ente.example.it;Iniziative giovani\n"
    ).encode("utf-8")
    res1 = client.post(
        "/api/departments/import-csv",
        headers=coord_headers,
        files={"file": ("strutture.csv", io.BytesIO(csv_semi), "text/csv")}
    )
    assert res1.status_code == 200
    assert res1.json()["created_count"] == 2
    assert res1.json()["errors_count"] == 0

    # 3. Comma-delimited update
    csv_comma = (
        f"codice,denominazione,email,descrizione\n"
        f"{code1},Area Transizione Digitale Aggiornata,digitale.new@ente.example.it,Nuova descrizione\n"
    ).encode("utf-8")
    res2 = client.post(
        "/api/departments/import-csv",
        headers=coord_headers,
        files={"file": ("strutture_comma.csv", io.BytesIO(csv_comma), "text/csv")}
    )
    assert res2.status_code == 200
    assert res2.json()["updated_count"] == 1

    # 4. Single-column CSV with automatic generic code generation
    csv_single = (
        "Strutture\n"
        "Settore Ambiente e Verde Pubblico\n"
        "Ufficio Cultura e Biblioteche\n"
    ).encode("utf-8")
    res3 = client.post(
        "/api/departments/import-csv",
        headers=coord_headers,
        files={"file": ("elenco_strutture.csv", io.BytesIO(csv_single), "text/csv")}
    )
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["created_count"] == 2
    assert data3["error_count"] == 0
    codes = [item["code"] for item in data3["details"]]
    assert "AMBIENTE_VERDE_PUBBL" in codes[0] or "AMBIENTE" in codes[0]
    assert "CULTURA_BIBLIOTECHE" in codes[1]


def test_campaign_departments_management_and_copy_from_previous(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    camp_id = test_fixtures["campaign_id"]

    # Create standalone department
    dept_code = f"TAUT_{uuid.uuid4().hex[:6].upper()}"
    new_dept = client.post(
        "/api/departments",
        headers=coord_headers,
        json={
            "code": dept_code,
            "name": f"Struttura Autonoma {dept_code}",
            "email": "autonoma@ente.example.it",
            "description": "Struttura di test"
        }
    ).json()
    new_dept_id = new_dept["id"]

    # Add & remove from campaign perimeter
    add_res = client.post(
        f"/api/campaigns/{camp_id}/departments",
        headers=coord_headers,
        json={"department_id": new_dept_id}
    )
    assert add_res.status_code == 200

    del_res = client.delete(f"/api/campaigns/{camp_id}/departments/{new_dept_id}", headers=coord_headers)
    assert del_res.status_code == 200

    # Copy-from-previous into a new empty campaign
    camps = client.get("/api/campaigns", headers=coord_headers).json()
    next_year = max(c["year"] for c in camps) + 1
    new_camp = client.post(
        "/api/campaigns",
        headers=coord_headers,
        json={"year": next_year, "inherit_departments": False, "is_active": False}
    ).json()
    assert new_camp["evaluations_count"] == 0

    copy_res = client.post(f"/api/campaigns/{new_camp['id']}/copy-from-previous", headers=coord_headers)
    assert copy_res.status_code == 200
    assert copy_res.json()["copied_count"] >= 2

    # CSV import with campaign_id as query param
    code_q = f"TQRY_{uuid.uuid4().hex[:6].upper()}"
    csv_q = f"codice;denominazione;email;descrizione\n{code_q};Struttura Query {code_q};q@ente.example.it;Test\n".encode("utf-8")
    imp_res = client.post(
        f"/api/departments/import-csv?campaign_id={new_camp['id']}",
        headers=coord_headers,
        files={"file": ("q.csv", io.BytesIO(csv_q), "text/csv")}
    )
    assert imp_res.status_code == 200
    part_codes = [p["code"] for p in client.get(f"/api/campaigns/{new_camp['id']}/departments", headers=coord_headers).json()["participating"]]
    assert code_q in part_codes

    # Clean up empty temporary campaign
    assert client.delete(f"/api/campaigns/{new_camp['id']}", headers=coord_headers).status_code == 200


def test_campaign_guidelines_and_communications_and_bugs(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    ref_headers = _login(test_fixtures["ref1"]["email"], REF_PASSWORD)
    camp_id = test_fixtures["campaign_id"]

    # 1. Methodological guidelines
    guidelines = "Privilegiare servizi digitali ad alto impatto per i cittadini (SPID, CIE, PagoPA)."
    put_res = client.put(
        f"/api/campaigns/{camp_id}/guidelines",
        headers=coord_headers,
        json={"notes_guidelines": guidelines}
    )
    assert put_res.status_code == 200
    eval_id = client.get("/api/evaluations", headers=ref_headers).json()[0]["id"]
    detail = client.get(f"/api/evaluations/{eval_id}", headers=ref_headers).json()
    assert detail["campaign_notes_guidelines"] == guidelines

    # 2. Communication templates & precompilation (including {ente} and spaces in braces)
    templates = client.get("/api/communications/templates", headers=coord_headers).json()
    assert len(templates) >= 3

    custom_res = client.post(
        "/api/communications/templates",
        headers=coord_headers,
        json={
            "title": "Avviso Focus Group Fase 3",
            "category": "FASE_3",
            "subject": "[{ ente }] Focus Group - { dipartimento }",
            "body": "Gentile { nome_referente }, codice { codice_struttura }, prestazione: {prestazione_scelta}."
        }
    )
    assert custom_res.status_code == 201
    custom_id = custom_res.json()["id"]

    preview_res = client.post(
        "/api/communications/preview",
        headers=coord_headers,
        json={"template_id": custom_id, "user_id": test_fixtures["ref1"]["id"]}
    )
    assert preview_res.status_code == 200
    prev = preview_res.json()
    assert "Ente Pubblico di Test" in prev["subject"]
    assert test_fixtures["dept1"]["name"] in prev["subject"]
    assert test_fixtures["ref1"]["full_name"] in prev["body"]
    assert "mailto:" in prev["mailto_url"]

    batch = client.get(f"/api/communications/precompiled-batch?template_id={custom_id}", headers=coord_headers).json()
    assert len(batch) >= 3

    # Update & delete custom template; default template cannot be deleted
    assert client.put(
        f"/api/communications/templates/{custom_id}",
        headers=coord_headers,
        json={"title": "Avviso Aggiornato"}
    ).status_code == 200
    assert client.delete(f"/api/communications/templates/{custom_id}", headers=coord_headers).status_code == 200
    default_tmpl = next(t for t in templates if t["is_default"])
    assert client.delete(f"/api/communications/templates/{default_tmpl['id']}", headers=coord_headers).status_code == 400

    # 3. Bug report lifecycle
    bug = client.post(
        "/api/support/bugs",
        headers=coord_headers,
        json={
            "title": "Anomalia di test",
            "description": "Descrizione bug tecnico",
            "page_url": "/comunicazioni",
            "severity": "MEDIA"
        }
    ).json()
    assert bug["status"] == "SEGNALATO"
    assert client.put(
        f"/api/support/bugs/{bug['id']}",
        headers=coord_headers,
        json={"status": "RISOLTO", "developer_notes": "Risolto"}
    ).json()["status"] == "RISOLTO"
    assert client.delete(f"/api/support/bugs/{bug['id']}", headers=coord_headers).status_code == 200


def test_campaign_custom_dates_creation_and_update(test_fixtures):
    coord_headers = _login(ADMIN_EMAIL, ADMIN_PASSWORD)
    camps = client.get("/api/campaigns", headers=coord_headers).json()
    next_year = max(c["year"] for c in camps) + 1

    # 1. Invalid range (start_date > end_date) must fail with 400
    bad_res = client.post(
        "/api/campaigns",
        headers=coord_headers,
        json={
            "year": next_year,
            "start_date": f"{next_year}-09-01",
            "end_date": f"{next_year}-03-01",
            "inherit_departments": False,
            "is_active": False
        }
    )
    assert bad_res.status_code == 400

    # 2. Create campaign with custom start/end dates
    custom_res = client.post(
        "/api/campaigns",
        headers=coord_headers,
        json={
            "year": next_year,
            "start_date": f"{next_year}-03-15",
            "end_date": f"{next_year}-11-30",
            "inherit_departments": False,
            "is_active": False
        }
    )
    assert custom_res.status_code == 200
    camp = custom_res.json()
    assert camp["start_date"] == f"{next_year}-03-15"
    assert camp["end_date"] == f"{next_year}-11-30"

    # 3. Update dates (e.g. deadline extension / proroga) via PUT /api/campaigns/{id}
    ext_end = f"{next_year + 1}-01-31"
    upd_res = client.put(
        f"/api/campaigns/{camp['id']}",
        headers=coord_headers,
        json={
            "start_date": f"{next_year}-04-01",
            "end_date": ext_end,
            "title": f"Valutazione Partecipativa {next_year} (Prorogata)"
        }
    )
    assert upd_res.status_code == 200
    updated = upd_res.json()
    assert updated["start_date"] == f"{next_year}-04-01"
    assert updated["end_date"] == ext_end
    assert "Prorogata" in updated["title"]

    # 4. Reject invalid update (start > end)
    bad_upd = client.put(
        f"/api/campaigns/{camp['id']}",
        headers=coord_headers,
        json={"start_date": f"{next_year + 2}-01-01", "end_date": f"{next_year}-06-01"}
    )
    assert bad_upd.status_code == 400

    # 5. Reject setting an expired end_date on the active campaign
    active_camp = client.get("/api/campaigns/active", headers=coord_headers).json()
    bad_active_upd = client.put(
        f"/api/campaigns/{active_camp['id']}",
        headers=coord_headers,
        json={"end_date": "2020-12-31"}
    )
    assert bad_active_upd.status_code == 400

    # 6. Verify audit log recorded MODIFICA_DATE_ANNUALITA
    audit_actions = [a["action_type"] for a in client.get("/api/campaigns/audit-logs", headers=coord_headers).json()]
    assert "MODIFICA_DATE_ANNUALITA" in audit_actions

    # Cleanup empty test campaign
    assert client.delete(f"/api/campaigns/{camp['id']}", headers=coord_headers).status_code == 200
