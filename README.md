# Piattaforma Valutazione Partecipativa per la Pubblica Amministrazione

[![Licenza: EUPL-1.2](https://img.shields.io/badge/Licenza-EUPL--1.2-0066cc.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Vue 3](https://img.shields.io/badge/Frontend-Vue%203%20%2B%20Tailwind-42b883.svg)](https://vuejs.org/)
[![Docker](https://img.shields.io/badge/Deploy-Docker%20Compose-2496ed.svg)](Dockerfile)

Applicazione web open-source per digitalizzare, monitorare e rendicontare l'intero ciclo annuale della **Valutazione Partecipativa** delle prestazioni erogate dalle Pubbliche Amministrazioni (1° Gennaio – 31 Dicembre), in conformità al D.Lgs. n. 150/2009 e s.m.i. e alle linee guida **Designers Italia / AgID**.

La piattaforma è distribuita **senza alcun dato precaricato** ed è completamente **personalizzabile via variabili d'ambiente (`.env`)** per qualsiasi Ente pubblico (Regioni, Comuni, Ministeri, Aziende Sanitarie, Università, Enti locali e nazionali).

---

## Indice

- [Funzionalità Principali](#funzionalità-principali)
- [Le 5 Fasi della Valutazione Partecipativa](#le-5-fasi-della-valutazione-partecipativa)
- [Architettura Tecnologica](#architettura-tecnologica)
- [Avvio Rapido con Docker (Raccomandato)](#avvio-rapido-con-docker-raccomandato)
- [Primo Avvio e Configurazione Iniziale](#primo-avvio-e-configurazione-iniziale)
- [Personalizzazione Istituzionale (Runtime)](#personalizzazione-istituzionale-runtime)
- [Avvio in Sviluppo Locale (Senza Docker)](#avvio-in-sviluppo-locale-senza-docker)
- [Test Automatizzati](#test-automatizzati)
- [Documentazione](#documentazione)
- [Licenza](#licenza)

---

## Funzionalità Principali

### Per i Referenti delle Strutture (`REFERENTE`)
- **Scheda di Valutazione in 5 Fasi** con salvataggio automatico (autosave), istruzioni operative contestuali e barra di avanzamento globale (0–100%).
- **Cristallizzazione della prestazione erogata (Fase 1)** con blocco formale dopo la conferma da parte del referente (rettificabile o sbloccabile solo dal Coordinamento).
- **Gestione allegati probatori** per ciascuna fase (PDF, P7M, DOC/DOCX, XLS/XLSX, ODT/ODS, immagini, fino a 15 MB per file).
- **Dialogo collaborativo** con la Struttura di Coordinamento tramite thread di note per singola fase o generali, con stato di risoluzione.
- **Relazione Finale e Scheda Ufficiale PDF (A4)** generata in tempo reale e trasmissione formale con chiusura della scheda in sola lettura.
- **Archivio Storico** consultabile in sola lettura per tutte le annualità concluse.
- **Helpdesk e Segnalazione Bug** integrati.

### Per la Struttura di Coordinamento (`COORDINATORE`)
- **Cruscotto Generale di Monitoraggio (Matrice Strutture × 5 Fasi)** con semafori di avanzamento, KPI in tempo reale, filtri, registro attività, **esportazione CSV** (UTF-8 con BOM compatibile Excel) e **download PDF** per singola struttura.
- **Gestione Strutture (`/strutture`)**: censimento manuale, configurazione del perimetro annuale, importazione dall'anno precedente e **importazione massiva da CSV** (con template scaricabile e generazione automatica dei codici canonici).
- **Anagrafica Referenti (`/referenti`)**: supporto multi-referente senza limiti per struttura, attivazione/disattivazione account, generatore di password casuali ed export CSV.
- **Controllo Annualità (`/controllo-cicli`)**: apertura, chiusura, sospensione temporanea, riattivazione, **personalizzazione delle date di inizio e fine ciclo (comprese eventuali proroghe)**, raccomandazioni metodologiche e **Procedura Guidata (Wizard)** in 4 passi per l'avvio di nuove annualità.
- **Modelli & Comunicazioni (`/comunicazioni`)**: 3 modelli istituzionali predefiniti + editor di template personalizzati con segnaposto dinamici (`{ente}`, `{dipartimento}`, `{nome_referente}`, `{prestazione_scelta}`, `{data_termine}`, ecc.), live preview e invio rapido (`mailto:` singolo o cumulativo in CCN).
- **Segnalazioni & Helpdesk (`/segnalazioni`)** e **Segnalazione Bug Software (`/segnala-bug`)**.

---

## Le 5 Fasi della Valutazione Partecipativa

1. **Fase 1 – Scelta della prestazione erogata**: denominazione del servizio, motivazione della scelta, rilevanza per cittadini/imprese e ufficio competente.
2. **Fase 2 – Mapping degli stakeholders**: censimento e mappatura di utenti diretti, associazioni di categoria, ordini professionali e terzo settore.
3. **Fase 3 – Focus group con gli stakeholders**: tavoli di lavoro svolti, sintesi degli incontri, criticità e bisogni emersi dal confronto.
4. **Fase 4 – Implementazione dei miglioramenti delle criticità**: azioni correttive, interventi organizzativi, procedurali o digitali programmati o avviati.
5. **Fase 5 – Customer satisfaction**: rilevazione del gradimento, questionari somministrati, risultati di sintesi e feedback di chiusura del ciclo.

---

## Architettura Tecnologica

| Livello | Stack |
|---|---|
| **Backend** | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, JWT (`HS256`), `bcrypt`, rate limiting anti brute-force, ReportLab (PDF), SQLite su volume persistente |
| **Frontend** | Vue 3 (Composition API), Vue Router, Vite, Tailwind CSS conforme a **Designers Italia** (Titillium Web, Blu Italia `#0066cc`, palette personalizzabile a runtime) |
| **Containerizzazione** | Multi-stage `Dockerfile` (`node:20-alpine` + `python:3.12-slim`) e `docker-compose.yml` |

---

## Avvio Rapido con Docker (Raccomandato)

### 1. Configura il file `.env`
```bash
cp .env.example .env
```
Personalizza in `.env` almeno:
- `SECRET_KEY`: una chiave segreta robusta (es. `openssl rand -hex 32`)
- `ADMIN_EMAIL` e `ADMIN_PASSWORD`: credenziali del primo account Coordinatore
- `ORG_NAME`, `ORG_SUBTITLE`, `ORG_ACRONYM`, `ORG_EMAIL`, `PLATFORM_URL` e i colori dell'Ente

### 2. Avvia il container
```bash
./avvia_docker.sh
```
*(In alternativa: `docker compose up --build -d`)*

Se `.env` non esiste ancora, `./avvia_docker.sh` lo crea automaticamente a partire da `.env.example` generando una `SECRET_KEY` casuale univoca.

L'applicazione sarà accessibile su:
- **Applicazione Web**: `http://localhost:8005`
- **Documentazione OpenAPI / Swagger**: `http://localhost:8005/api/docs`
- **Healthcheck**: `http://localhost:8005/api/health`

Database SQLite e allegati rimangono persistenti nella cartella `./data` (ignorata da Git).

---

## Primo Avvio e Configurazione Iniziale

Al primo avvio su database vuoto l'applicazione **non precarica alcuna struttura, referente, valutazione o archivio storico**. Crea esclusivamente:
- **1 account Coordinatore** usando `ADMIN_EMAIL` e `ADMIN_PASSWORD` da `.env` (non viene sovrascritto ai riavvii successivi);
- **1 annualità vuota** per l'anno solare corrente (`1 Gennaio – 31 Dicembre`);
- **3 modelli di comunicazione** istituzionali di base.

Per rendere operativa la piattaforma:
1. Accedi con l'account Coordinatore configurato in `.env`.
2. Apri **⚙️ Gestione → Gestione Strutture** (`/strutture`) per aggiungere le strutture dell'Ente manualmente oppure importandole in blocco da file CSV (pulsante **⬇️ Modello CSV** incluso).
3. Apri **⚙️ Gestione → Gestione Referenti** (`/referenti`) per registrare gli account dei referenti per ciascuna struttura.
4. *(Opzionale)* Imposta raccomandazioni metodologiche e personalizza i modelli in **⚙️ Gestione → Modelli & Comunicazioni**.

---

## Personalizzazione Istituzionale (Runtime)

Tutte le impostazioni di identità visiva e intestazione (Header, Footer, Login, Relazione PDF, comunicazioni) sono configurabili da `.env` e lette dinamicamente tramite `GET /api/config/public`, **senza dover ricompilare il frontend**:

| Variabile | Descrizione | Default |
|---|---|---|
| `ORG_NAME` | Denominazione dell'Ente | `Ente Pubblico` |
| `ORG_SUBTITLE` | Struttura/Area di coordinamento | `Struttura di Coordinamento` |
| `ORG_ACRONYM` | Sigla nell'emblema (2–4 caratteri) | `PA` |
| `ORG_OFFICE` | Ufficio competente (footer e intestazione PDF) | `Ufficio Valutazione Partecipativa e Performance` |
| `ORG_ADDRESS` | Indirizzo sede (opzionale, mostrato nel footer) | *(vuoto)* |
| `ORG_EMAIL` | Email di coordinamento / supporto | `valutazionepartecipativa@ente.example.it` |
| `ORG_PEC` | Indirizzo PEC (opzionale) | *(vuoto)* |
| `ORG_PORTAL_URL` | Link al portale istituzionale (opzionale) | *(vuoto)* |
| `PLATFORM_URL` | URL pubblico della piattaforma (`{link_piattaforma}`) | `http://localhost:8005` |
| `ORG_REGULATORY_REF` | Riferimento normativo nel sottotitolo PDF | `Ai sensi del D.Lgs. n. 150/2009 e s.m.i. e del PIAO vigente` |
| `PRIMARY_COLOR` / `PRIMARY_DARK_COLOR` | Colori primari UI e PDF | `#0066cc` / `#004080` |
| `ACCENT_COLOR` / `ACCENT_SECONDARY_COLOR` | Colori di accento UI e PDF | `#f59e0b` / `#004080` |

---

## Avvio in Sviluppo Locale (Senza Docker)

### 1. Backend (FastAPI)
```bash
python3 -m venv backend/venv
source backend/venv/bin/activate
pip install -r backend/requirements.txt

cd backend
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (Vite)
```bash
cd frontend
npm install
npm run dev
```
Il frontend sarà attivo su `http://localhost:5173` con proxy automatico verso `/api` su `http://127.0.0.1:8000`.

---

## Test Automatizzati

La suite Pytest verifica sia il bootstrap pulito sia tutti i flussi API su un database temporaneo isolato (non altera `./data`):

```bash
PYTHONPATH=backend backend/venv/bin/pytest backend/tests/test_api.py -v
```

---

## Documentazione

- [Manuale Utente](MANUALE_UTENTE.md) — guida operativa completa per Referenti e Struttura di Coordinamento.
- [Manuale Tecnico per Sviluppatori](MANUALE_TECNICO_SVILUPPATORI.md) — architettura, modello dati, endpoint REST e deploy.

---

## Licenza

Copyright © 2026 **Daniele Schicchi**.

Questo software è rilasciato con licenza **European Union Public Licence v1.2 (EUPL-1.2)** — vedi il file [LICENSE](LICENSE) per i termini completi.
