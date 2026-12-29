# Manuale Tecnico per gli Sviluppatori

**Piattaforma Valutazione Partecipativa per la Pubblica Amministrazione**

---

## Indice

1. [Panoramica e Stack Tecnologico](#1-panoramica-e-stack-tecnologico)
2. [Struttura del Repository](#2-struttura-del-repository)
3. [Configurazione e Variabili d'Ambiente](#3-configurazione-e-variabili-dambiente)
4. [Setup Ambiente di Sviluppo ed Esecuzione](#4-setup-ambiente-di-sviluppo-ed-esecuzione)
5. [Architettura del Backend (FastAPI)](#5-architettura-del-backend-fastapi)
   - [5.1 Ciclo di Avvio, Database e Bootstrap Pulito](#51-ciclo-di-avvio-database-e-bootstrap-pulito)
   - [5.2 Modello Dati (SQLAlchemy)](#52-modello-dati-sqlalchemy)
   - [5.3 Autenticazione, Autorizzazione e Sicurezza](#53-autenticazione-autorizzazione-e-sicurezza)
   - [5.4 Logica di Dominio Principale](#54-logica-di-dominio-principale)
   - [5.5 Mappa Completa degli Endpoint REST](#55-mappa-completa-degli-endpoint-rest)
6. [Architettura del Frontend (Vue 3 + Vite + Tailwind)](#6-architettura-del-frontend-vue-3--vite--tailwind)
   - [6.1 Routing e Controllo Accessi](#61-routing-e-controllo-accessi)
   - [6.2 Stato di Autenticazione, Branding Dinamico e Client HTTP](#62-stato-di-autenticazione-branding-dinamico-e-client-http)
   - [6.3 Viste e Componenti Principali](#63-viste-e-componenti-principali)
   - [6.4 Design System e Configurazione Tailwind](#64-design-system-e-configurazione-tailwind)
7. [Containerizzazione e Deploy (Docker)](#7-containerizzazione-e-deploy-docker)
8. [Test Automatizzati](#8-test-automatizzati)

---

## 1. Panoramica e Stack Tecnologico

L'applicazione digitalizza il ciclo annuale (1 Gennaio – 31 Dicembre) della **Valutazione Partecipativa** delle prestazioni erogate dalle strutture organizzative di un Ente pubblico, articolato in 5 fasi:

1. Scelta della prestazione erogata da sottomettere a valutazione partecipativa
2. Mapping degli stakeholders
3. Focus group con gli stakeholders
4. Implementazione dei miglioramenti delle criticità emersi dagli incontri
5. Customer satisfaction

| Livello | Tecnologie e Librerie Principali |
|---|---|
| **Backend** | Python 3.12, FastAPI (`>=0.115.0`), Uvicorn (`>=0.30.0`), SQLAlchemy (`>=2.0.30`), Pydantic v2 (`>=2.7.0`), `pydantic-settings` (`>=2.2.0`), `python-jose[cryptography]`, `bcrypt`, `reportlab` (`>=4.0.0`) |
| **Database** | SQLite (`sqlite:///./data/valutazione.db` in locale, `sqlite:////app/data/valutazione.db` in Docker) |
| **Frontend** | Vue 3 (`^3.5.13`, Composition API), Vue Router (`^4.5.0`), Vite (`^6.1.0`), Tailwind CSS (`^3.4.17`), `lucide-vue-next` (`^0.475.0`) |
| **Test** | `pytest` (`>=8.0.0`), `httpx` (`>=0.27.0`), `fastapi.testclient.TestClient` |
| **Container** | Docker multi-stage (`node:20-alpine` + `python:3.12-slim`), Docker Compose |

---

## 2. Struttura del Repository

```text
.
├── Dockerfile                          # Build multi-stage (Stage 1: Vite dist, Stage 2: FastAPI + dist)
├── docker-compose.yml                  # Servizio Docker con volume ./data:/app/data e variabili .env
├── .env.example                        # Template di configurazione (sicurezza, admin iniziale, branding Ente)
├── avvia_docker.sh                     # Script CLI di gestione Docker
├── start_docker.sh -> avvia_docker.sh  # Alias di avvio
├── README.md                           # Panoramica e guida rapida
├── MANUALE_UTENTE.md                   # Manuale operativo per Coordinatori e Referenti
├── MANUALE_TECNICO_SVILUPPATORI.md     # Questo documento
├── backend/
│   ├── requirements.txt                # Dipendenze Python
│   ├── tests/
│   │   └── test_api.py                 # Suite di test di integrazione Pytest su DB temporaneo isolato
│   └── app/
│       ├── main.py                     # Entrypoint FastAPI, lifespan, CORS, /api/config/public, mount SPA
│       ├── core/
│       │   ├── config.py               # Settings (pydantic-settings), sicurezza e parametri branding PA
│       │   ├── datetime_utils.py       # Helper utc_now() (naive UTC compatibile Python 3.12+)
│       │   ├── rate_limit.py           # LoginRateLimiter in-memory anti brute-force
│       │   └── security.py             # Hashing password (bcrypt) e JWT (HS256)
│       ├── db/
│       │   ├── session.py              # Engine SQLAlchemy, SessionLocal, Base, dependency get_db
│       │   ├── models.py               # Modelli ORM e costante PHASE_TITLES
│       │   └── init_db.py              # Creazione schema, migrazioni incrementali e bootstrap pulito
│       ├── schemas/                    # Schemi Pydantic v2 (auth, campaign, department, evaluation, ...)
│       ├── services/
│       │   └── pdf_generator.py        # Generazione relazione finale testuale e PDF ufficiale A4 (ReportLab)
│       └── api/
│           ├── deps.py                 # Dependency FastAPI: get_current_user, require_coordinator
│           └── endpoints/              # Router REST modulari (auth, campaigns, departments, evaluations,
│                                       # notes, activity, export, support, communications)
└── frontend/
    ├── package.json
    ├── vite.config.js                  # Alias '@' -> ./src e proxy /api -> http://127.0.0.1:8000
    ├── tailwind.config.js              # Palette Designers Italia / PA guidata da CSS custom properties
    ├── index.html
    ├── public/favicon.svg
    └── src/
        ├── main.js                     # Bootstrap Vue + caricamento configurazione branding runtime
        ├── App.vue
        ├── style.css                   # Variabili CSS brand (--brand-primary, --brand-accent, ...)
        ├── router/index.js             # Rotte e navigation guard per ruoli
        ├── stores/
        │   ├── auth.js                 # Composable useAuth() con persistenza su localStorage
        │   └── branding.js             # Composable useBranding() e applicazione dinamica tema CSS
        ├── services/api.js             # Client HTTP fetch con gestione 401, FormData e download blob
        ├── views/                      # Pagine principali (Login, Dashboard, Dipartimento, Cicli, Bug, ecc.)
        └── components/                 # HeaderPA, FooterPA, PhaseStepper e modali operative
```

---

## 3. Configurazione e Variabili d'Ambiente

La configurazione del backend è gestita in `backend/app/core/config.py` tramite `pydantic_settings.BaseSettings` (con lettura automatica di `.env`):

### Sicurezza, Rete e Persistenza

| Variabile | Default | Descrizione |
|---|---|---|
| `APP_PORT` *(Docker Compose)* | `8005` | Porta host mappata sulla porta `8000` del container |
| `SECRET_KEY` | `cambia-questa-chiave-...` | Chiave firma JWT (`HS256`). **Sostituire obbligatoriamente in produzione** |
| `ALGORITHM` | `HS256` | Algoritmo di firma JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` (24 ore) | Durata dei token di accesso |
| `DATABASE_URL` | `sqlite:///./data/valutazione.db` | Connection string SQLAlchemy (in Docker: `sqlite:////app/data/valutazione.db`) |
| `UPLOAD_DIR` | `./data/attachments` | Directory di salvataggio allegati (in Docker: `/app/data/attachments`) |
| `MAX_UPLOAD_SIZE_MB` | `15` | Dimensione massima singolo allegato in MB |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Lista separata da virgola delle origini abilitate per CORS |
| `LOGIN_RATE_LIMIT_ATTEMPTS` | `5` | Tentativi di login falliti consentiti nella finestra temporale |
| `LOGIN_RATE_LIMIT_WINDOW_MINUTES` | `15` | Durata in minuti della finestra di rate limiting |

### Bootstrap Coordinatore Iniziale (solo su database vuoto)

| Variabile | Default | Descrizione |
|---|---|---|
| `ADMIN_EMAIL` | `coordinamento@ente.example.it` | Email del primo account `COORDINATORE` |
| `ADMIN_PASSWORD` | `CambiaQuestaPassword2026!` | Password iniziale del Coordinatore (non sovrascritta ai riavvii successivi) |
| `ADMIN_FULL_NAME` | `Struttura di Coordinamento` | Nominativo visualizzato |
| `ADMIN_JOB_TITLE` | `Ufficio di Coordinamento Valutazione Partecipativa` | Qualifica / ufficio |
| `ADMIN_PHONE` | *(vuoto)* | Recapito telefonico opzionale |

### Branding e Identità Istituzionale (esposti in `GET /api/config/public`)

| Variabile | Default | Descrizione |
|---|---|---|
| `ORG_NAME` | `Ente Pubblico` | Denominazione dell'Ente (Header, Footer, Login, PDF, `{ente}`) |
| `ORG_SUBTITLE` | `Struttura di Coordinamento` | Sottotitolo area/dipartimento coordinatore |
| `ORG_ACRONYM` | `PA` | Sigla nell'emblema (max 4 caratteri) |
| `ORG_OFFICE` | `Ufficio Valutazione Partecipativa e Performance` | Ufficio indicato nel footer e nell'intestazione PDF |
| `ORG_ADDRESS` | *(vuoto)* | Indirizzo sede nel footer (nascosto se vuoto) |
| `ORG_EMAIL` | `valutazionepartecipativa@ente.example.it` | Email di coordinamento / supporto |
| `ORG_PEC` | *(vuoto)* | PEC istituzionale (opzionale) |
| `ORG_PORTAL_URL` | *(vuoto)* | URL portale dell'Ente (opzionale) |
| `PLATFORM_URL` | `http://localhost:8005` | Link piattaforma usato nei modelli email (`{link_piattaforma}`) |
| `ORG_REGULATORY_REF` | `Ai sensi del D.Lgs. n. 150/2009 e s.m.i. e del PIAO vigente` | Riferimento normativo nel sottotitolo PDF |
| `PRIMARY_COLOR` / `PRIMARY_DARK_COLOR` | `#0066cc` / `#004080` | Colori primari (Designers Italia) |
| `ACCENT_COLOR` / `ACCENT_SECONDARY_COLOR` | `#f59e0b` / `#004080` | Colori di accento UI e barra istituzionale PDF |

---

## 4. Setup Ambiente di Sviluppo ed Esecuzione

### Avvio in sviluppo locale (senza Docker)

**1. Backend (FastAPI)**
```bash
python3 -m venv backend/venv
source backend/venv/bin/activate
pip install -r backend/requirements.txt

cd backend
uvicorn app.main:app --reload --port 8000
```
- API disponibili su `http://localhost:8000/api`.
- Documentazione interattiva Swagger/OpenAPI su `http://localhost:8000/api/docs` e ReDoc su `http://localhost:8000/api/redoc`.

**2. Frontend (Vite)**
```bash
cd frontend
npm install
npm run dev
```
- Il dev server Vite parte sulla porta `5173` (`http://localhost:5173`) e inoltra automaticamente le richieste `/api/*` verso `http://127.0.0.1:8000` (configurato in `frontend/vite.config.js`).

> **Build statica / produzione**: quando esiste `frontend/dist`, `backend/app/main.py` monta automaticamente `/assets` e serve la SPA tramite una route catch-all `/{full_path:path}` che esclude i prefissi `api`.

---

## 5. Architettura del Backend (FastAPI)

### 5.1 Ciclo di Avvio, Database e Bootstrap Pulito

All'avvio dell'applicazione FastAPI, il context manager `lifespan` in `backend/app/main.py` invoca `init_db()` (`backend/app/db/init_db.py`), che esegue in sequenza:

1. `Base.metadata.create_all(bind=engine)` per creare eventuali tabelle mancanti.
2. Creazione della directory `settings.UPLOAD_DIR`.
3. Migrazioni incrementali idempotenti tramite `ALTER TABLE` con gestione eccezioni per aggiornamenti da schemi precedenti.
4. **Bootstrap pulito (senza dati operativi di esempio)**:
   - Crea l'account `COORDINATORE` iniziale (da `ADMIN_EMAIL` / `ADMIN_PASSWORD`) **solo se non esiste già alcun coordinatore** nel database; le password esistenti non vengono mai sovrascritte ai riavvii.
   - Crea un'annualità attiva e vuota (0 valutazioni) per l'anno solare corrente **solo se la tabella `campaigns` è vuota**.
   - Assicura la presenza dei 3 modelli di comunicazione istituzionali di base (`PRESTAZIONE_SCELTA`, `TERMINE_ULTIMO`, `ATTIVAZIONE_QUESTIONARI`).

In `backend/app/db/session.py`, la directory padre del file SQLite viene creata automaticamente a partire da `settings.DATABASE_URL` e viene impostato `connect_args={"check_same_thread": False}` per l'accesso concorrente nei worker FastAPI.

### 5.2 Modello Dati (SQLAlchemy)

Tutti i modelli ORM sono definiti in `backend/app/db/models.py`:

| Modello | Tabella | Ruolo e Campi Principali |
|---|---|---|
| `Campaign` | `campaigns` | Annualità (`year` univoco), `title`, `start_date`, `end_date`, `is_active`, `is_suspended`, `notes_guidelines`. Relazione 1:N con `Evaluation` (`cascade="all, delete-orphan"`). |
| `Department` | `departments` | Struttura organizzativa (`code` univoco, `name`, `description`, `email_contact`). |
| `User` | `users` | Utente (`email` univoca, `hashed_password`, `full_name`, `role`: `"COORDINATORE"` o `"REFERENTE"`, `department_id`, `phone`, `job_title`, `is_active`). |
| `Evaluation` | `evaluations` | Scheda annuale di una struttura (`campaign_id`, `department_id`, `service_name`, `service_description`, `status`, `progress_percentage`, `final_report`, `is_submitted`, `is_service_confirmed`). |
| `EvaluationPhase` | `evaluation_phases` | Singola fase (`phase_number` 1..5, `phase_title`, `content`, `status`: `"NON_AVVIATA"` \| `"IN_CORSO"` \| `"COMPLETATA"`, `updated_by_user_id`). |
| `CoordinationNote` | `coordination_notes` | Note collaborative tra Coordinamento e Referenti (`evaluation_id`, `phase_number` opzionale, `author_id`, `content`, `is_resolved`). |
| `ActivityLog` | `activity_logs` | Audit log delle operazioni (`campaign_id`, `evaluation_id`, `department_name`, `user_id`, `action_type`, `description`, `ip_address`, `user_agent`). |
| `SupportTicket` | `support_tickets` | Ticket di assistenza (`category`: `TECNICO`/`METODOLOGICO`/`ACCESSO`/`ALTRO`; `priority`: `BASSA`/`NORMALE`/`URGENTE`; `status`: `APERTA`/`IN_GESTIONE`/`RISOLTA`). |
| `BugReport` | `bug_reports` | Segnalazioni bug software (`title`, `description`, `page_url`, `severity`, `browser_info`, `status`: `SEGNALATO`/`IN_ANALISI`/`RISOLTO`, `developer_notes`). |
| `EvaluationAttachment` | `evaluation_attachments` | Allegati probatori per fase (`evaluation_id`, `phase_number`, `file_path`, `filename`, `original_filename`, `file_size`, `content_type`). |
| `CommunicationTemplate` | `communication_templates` | Modelli di comunicazione con segnaposto (`code`, `title`, `category`, `subject`, `body`, `is_default`). |

### 5.3 Autenticazione, Autorizzazione e Sicurezza

- **Password Hashing (`backend/app/core/security.py`)**: usa `bcrypt` (`bcrypt.gensalt()`, `bcrypt.hashpw()`, `bcrypt.checkpw()`).
- **JWT**: firmato con `HS256` e `settings.SECRET_KEY`. Il payload include `exp`, `sub`, `role` e `dept_id`.
- **Dependency di Autorizzazione (`backend/app/api/deps.py`)**:
  - `get_current_user`: verifica il Bearer token e lo stato `is_active` dell'utente.
  - `require_coordinator`: richiede `current_user.role == "COORDINATORE"` (altrimenti `403 Forbidden`).
  - Nei router `evaluations` e `notes`, i Referenti accedono esclusivamente alle risorse del proprio `department_id`.
- **Rate Limiting sul Login (`backend/app/core/rate_limit.py`)**: `LoginRateLimiter` thread-safe per chiave `"{client_ip}:{email}"` (`429 Too Many Requests` oltre la soglia configurata).
- **Upload Allegati (`backend/app/api/endpoints/evaluations.py`)**: whitelist estensioni, limite dimensione (15 MB), sanitizzazione filename con prefisso univoco.

### 5.4 Logica di Dominio Principale

- **Calcolo Avanzamento (`Evaluation.recalculate_progress()` in `models.py`)**:
  - `is_submitted == True` → `status = "TRASMESSO"`, `progress_percentage = 100`.
  - Ciascuna fase pesa fino al 20%: `COMPLETATA` = 20%, `IN_CORSO` = 10%, `NON_AVVIATA` = 0%.
- **Ciclo di Vita Campagne (`sync_campaign_lifecycles()` in `campaigns.py`)**:
  - Chiusura automatica dopo il 31/12 (`end_date < date.today()`).
  - Unicità assoluta della campagna attiva (`is_active = True`).
  - Creazione progressiva (`year == max_year + 1`) ed eliminazione consentita solo se `is_campaign_empty()` è `True`.
- **Importazione CSV Strutture (`departments.py`)**:
  - Rilevamento automatico dei delimitatori (`;`, `,`, `\t`, `|`) e delle codifiche (`utf-8-sig`, `utf-8`, `latin-1`, `iso-8859-1`).
  - Supporta tracciati multi-colonna e a colonna singola con generazione automatica e univoca di codici canonici (`generate_canonical_department_code()`).
- **Generazione PDF (`backend/app/services/pdf_generator.py`)**:
  - Genera il PDF A4 con ReportLab usando dinamicamente i dati istituzionali e i colori configurati in `settings`.

### 5.5 Mappa Completa degli Endpoint REST

Tutti gli endpoint sono prefissati da `/api` (`settings.API_V1_STR`).

| Prefisso | File Router | Endpoint Principali |
|---|---|---|
| `/api/health`, `/api/config/public` | `main.py` | `GET /api/health` (pubblico), `GET /api/config/public` (pubblico) |
| `/api/auth` | `auth.py` | `POST /login`, `GET /me`, `GET /users`, `POST /users` *(Coord.)*, `PUT /users/{user_id}` *(Coord.)*, `DELETE /users/{user_id}` *(Coord.)* |
| `/api/campaigns` | `campaigns.py` | `GET ""`, `GET /active`, `POST ""` *(Coord.)*, `PUT /{id}` *(Coord., modifica date/titolo)*, `POST /{id}/activate`, `POST /{id}/deactivate`, `POST /{id}/suspend`, `POST /{id}/resume`, `PUT /{id}/guidelines`, `DELETE /{id}`, `GET /audit-logs`, `GET /{id}/departments`, `POST /{id}/copy-from-previous`, `POST /{id}/departments`, `DELETE /{id}/departments/{dept_id}` |
| `/api/departments` | `departments.py` | `GET /csv-template` *(Coord.)*, `GET ""`, `GET /{id}`, `POST ""` *(Coord.)*, `PUT /{id}` *(Coord.)*, `POST /import-csv` *(Coord.)* |
| `/api/evaluations` | `evaluations.py` | `GET ""`, `GET /{id}`, `PUT /{id}/service-name`, `POST /{id}/confirm-service`, `POST /{id}/unlock-service` *(Coord.)*, `PUT /{id}/phases/{phase_number}`, `POST /{id}/generate-final-report`, `GET /{id}/pdf`, `PUT /{id}/final-report`, `POST /{id}/submit`, `POST /{id}/reopen` *(Coord.)*, allegati CRUD |
| `/api/evaluations` | `notes.py` | `GET /{evaluation_id}/notes`, `POST /{evaluation_id}/notes`, `PUT /notes/{note_id}/resolve` |
| `/api/activity` | `activity.py` | `GET ""` |
| `/api/export` | `export.py` | `GET /summary`, `GET /csv` |
| `/api/support` | `support.py` | Ticket: `POST/GET/PUT/DELETE /tickets`; Bug: `POST/GET/PUT/DELETE /bugs` |
| `/api/communications` | `communications.py` | `GET/POST/PUT/DELETE /templates`, `GET /referents-context`, `GET /structures-context`, `POST /preview`, `GET /precompiled-batch` |

---

## 6. Architettura del Frontend (Vue 3 + Vite + Tailwind)

### 6.1 Routing e Controllo Accessi

Definito in `frontend/src/router/index.js` con `createWebHistory()`:

- `/login` (`public: true`): schermata di accesso istituzionale.
- `/dashboard`: `CoordinatorDashboard.vue` (`requiresAuth`, `coordinatorOnly`) — matrice Strutture × 5 Fasi, KPI, export CSV, note e registro attività.
- `/dipartimento` e `/dipartimento/:id`: `DepartmentView.vue` (`requiresAuth`) — compilazione delle 5 fasi, relazione finale, trasmissione e download PDF.
- `/referenti`: `ReferentsRegistryView.vue` (`coordinatorOnly`, lazy-loaded) — anagrafica referenti.
- `/strutture`: `StructuresManagementView.vue` (`coordinatorOnly`, lazy-loaded) — perimetro strutture e importazione massiva CSV.
- `/controllo-cicli`: `CampaignsControlView.vue` (`coordinatorOnly`, lazy-loaded) — gestione annualità e wizard.
- `/comunicazioni`: `CommunicationsView.vue` (`coordinatorOnly`, lazy-loaded) — gestione template, segnaposto, live preview e invio `mailto:`.
- `/segnalazioni`: `SupportTicketsView.vue` (`requiresAuth`, lazy-loaded) — helpdesk e segnalazioni operative.
- `/segnala-bug`: `BugReportsView.vue` (`requiresAuth`, lazy-loaded) — segnalazione bug software.

### 6.2 Stato di Autenticazione, Branding Dinamico e Client HTTP

- **`frontend/src/stores/auth.js`**: composable `useAuth()` con stato reattivo sincronizzato su `localStorage` (`val_part_token`, `val_part_user`).
- **`frontend/src/stores/branding.js`**: composable `useBranding()` e funzione `loadBranding()` richiamata in `main.js`. Interroga `GET /api/config/public`, aggiorna `document.title` e imposta le variabili CSS `--brand-primary`, `--brand-primary-dark`, `--brand-accent` e `--brand-accent-secondary` su `:root`.
- **`frontend/src/services/api.js`**: wrapper centrale attorno a `fetch('/api' + endpoint)` con gestione Bearer token, `FormData`, intercettazione `401` e download binari (`PDF`, `CSV`).

### 6.3 Viste e Componenti Principali

Componenti riutilizzabili in `frontend/src/components/`:
- `HeaderPA.vue` e `FooterPA.vue`: intestazione e piè di pagina istituzionali guidati da `useBranding()`.
- `PhaseStepper.vue`: navigazione visuale tra le 5 fasi.
- `CoordinationNotesModal.vue`: thread collaborativo di note.
- `ActivityFeedModal.vue`: bacheca delle attività recenti.
- `NewCampaignWizardModal.vue`: wizard in 4 passi per la creazione di una nuova annualità.
- `SupportReportModal.vue`: modale rapida di apertura ticket di supporto.

### 6.4 Design System e Configurazione Tailwind

In `frontend/tailwind.config.js` e `frontend/src/style.css` sono definiti i token grafici conformi a **Designers Italia**:
- **Font**: `Titillium Web`.
- **Colori configurabili via CSS custom properties**:
  - `italia.blue` (`--brand-primary`), `italia.dark` (`--brand-primary-dark`)
  - `brand.accent` (`--brand-accent`), `brand.secondary` (`--brand-accent-secondary`)
  - Supporto completo dei modificatori di opacità Tailwind (es. `bg-italia-blue/20`, `ring-brand-accent/40`) grazie ai canali RGB separati da spazi.

---

## 7. Containerizzazione e Deploy (Docker)

Il `Dockerfile` esegue una build multi-stage:
1. **Stage `frontend-builder` (`node:20-alpine`)**: installa le dipendenze con `npm ci` e compila `/app/frontend/dist`.
2. **Stage `runner` (`python:3.12-slim`)**: installa `curl` e le dipendenze Python da `backend/requirements.txt`, copia `backend/app` e `frontend/dist`, predispone `/app/data/attachments` e avvia `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

Il file `docker-compose.yml` legge le variabili dal file `.env` (con fallback sicuri per lo sviluppo), monta `./data:/app/data` (sia SQLite che allegati) e configura l'healthcheck su `/api/health`.

Lo script `./avvia_docker.sh` (o `./start_docker.sh`) supporta:
```bash
./avvia_docker.sh                # Crea .env se assente (con SECRET_KEY casuale), build e avvio in background
./avvia_docker.sh --foreground   # Avvio in primo piano con log a schermo
./avvia_docker.sh --no-build     # Avvio senza ricostruire l'immagine
./avvia_docker.sh --logs         # Streaming dei log
./avvia_docker.sh --restart      # Riavvio container
./avvia_docker.sh --stop         # Arresto container
./avvia_docker.sh --status       # Stato container
```

---

## 8. Test Automatizzati

La suite di test di integrazione (`backend/tests/test_api.py`) esegue tutti i test su una directory temporanea isolata (creata con `tempfile.mkdtemp()` e rimossa a fine esecuzione), verificando sia il bootstrap pulito privo di dati sia tutti i flussi operativi end-to-end.

Per eseguire i test dalla root del progetto:
```bash
PYTHONPATH=backend backend/venv/bin/pytest backend/tests/test_api.py -v
```
