# Manuale Utente — Piattaforma Valutazione Partecipativa

*Guida operativa per la Struttura di Coordinamento e i Referenti delle Strutture*

---

## Indice

1. [Introduzione e Panoramica](#1-introduzione-e-panoramica)
2. [Accesso alla Piattaforma e Ruoli Utente](#2-accesso-alla-piattaforma-e-ruoli-utente)
3. [Il Ciclo Annuale e le Regole Istituzionali](#3-il-ciclo-annuale-e-le-regole-istituzionali)
4. [Guida per il Referente di Struttura](#4-guida-per-il-referente-di-struttura)
   - [4.1 La Scheda di Valutazione](#41-la-scheda-di-valutazione)
   - [4.2 Fase 1 e Cristallizzazione della Prestazione Erogata](#42-fase-1-e-cristallizzazione-della-prestazione-erogata)
   - [4.3 Compilazione delle 5 Fasi e Salvataggio Automatico](#43-compilazione-delle-5-fasi-e-salvataggio-automatico)
   - [4.4 Note e Feedback di Coordinamento](#44-note-e-feedback-di-coordinamento)
   - [4.5 Scaricamento PDF e Trasmissione della Relazione Finale](#45-scaricamento-pdf-e-trasmissione-della-relazione-finale)
   - [4.6 Consultazione dell'Archivio Storico](#46-consultazione-dellarchivio-storico)
5. [Guida per la Struttura di Coordinamento](#5-guida-per-la-struttura-di-coordinamento)
   - [5.1 Primo Avvio e Configurazione Iniziale](#51-primo-avvio-e-configurazione-iniziale)
   - [5.2 Cruscotto Generale di Monitoraggio (Matrice Strutture × 5 Fasi)](#52-cruscotto-generale-di-monitoraggio-matrice-strutture--5-fasi)
   - [5.3 Registro Attività Recenti ed Esportazione CSV/PDF](#53-registro-attività-recenti-ed-esportazione-csvpdf)
   - [5.4 Interventi Diretti sulla Scheda della Struttura](#54-interventi-diretti-sulla-scheda-della-struttura)
   - [5.5 Gestione Referenti (`/referenti`)](#55-gestione-referenti-referenti)
   - [5.6 Gestione Strutture (`/strutture`)](#56-gestione-strutture-strutture)
   - [5.7 Controllo Annualità e Procedura Guidata Nuova Annualità (`/controllo-cicli`)](#57-controllo-annualità-e-procedura-guidata-nuova-annualità-controllo-cicli)
   - [5.8 Modelli & Comunicazioni Istituzionali (`/comunicazioni`)](#58-modelli--comunicazioni-istituzionali-comunicazioni)
6. [Segnalazione Problemi, Helpdesk e Bug Software](#6-segnalazione-problemi-helpdesk-e-bug-software)
7. [Calcolo dell'Avanzamento e Stati delle Schede](#7-calcolo-dellavanzamento-e-stati-delle-schede)

---

## 1. Introduzione e Panoramica

La **Piattaforma Valutazione Partecipativa** digitalizza e centralizza l'intero ciclo annuale della valutazione partecipativa delle prestazioni erogate dalle strutture organizzative di un Ente pubblico (Dipartimenti, Direzioni, Aree, Settori o Uffici).

Il sistema supporta due profili operativi:
- **Referenti delle Strutture (`REFERENTE`)**: compilano la scheda della propria struttura lungo le 5 fasi procedimentali, dialogano con il Coordinamento tramite note strutturate e trasmettono la Relazione Finale.
- **Struttura di Coordinamento (`COORDINATORE`)**: monitora in tempo reale lo stato di avanzamento di tutte le strutture tramite la matrice strutture × fasi, gestisce anagrafiche, perimetro annuale e cicli, genera comunicazioni precompilate, esporta i dati e gestisce le richieste di supporto.

---

## 2. Accesso alla Piattaforma e Ruoli Utente

### Schermata di Login (`/login`)
Per accedere è necessario inserire:
- **Email Istituzionale** (assegnata dalla Struttura di Coordinamento)
- **Password**

> Per la sicurezza del sistema, dopo **5 tentativi di accesso falliti** consecutivi dallo stesso indirizzo IP/email l'accesso viene temporaneamente bloccato per 15 minuti (protezione anti brute-force).

### Reindirizzamento automatico dopo il login
- Gli utenti con ruolo **`COORDINATORE`** vengono indirizzati al **Cruscotto Generale di Monitoraggio** (`/dashboard`).
- Gli utenti con ruolo **`REFERENTE`** vengono indirizzati alla **Scheda di Valutazione** della propria struttura (`/dipartimento`).

### Barra di Navigazione Superiore
Nell'intestazione istituzionale sono sempre visibili:
- I collegamenti alle sezioni abilitate per il proprio ruolo (`Matrice Monitoraggio` e `⚙️ Gestione` per il Coordinatore; `Scheda Valutazione` per il Referente).
- Il collegamento a **Segnalazioni** (`/segnalazioni`).
- Per i Referenti, il pulsante rapido **⚠️ Segnala Problema**, per aprire subito il modulo di assistenza.
- Il badge del profilo utente (nome, struttura, ruolo) e il pulsante di **Logout** (icona di uscita a destra).

---

## 3. Il Ciclo Annuale e le Regole Istituzionali

La piattaforma adotta come periodo predefinito l'anno solare (**1° Gennaio – 31 Dicembre**), con **date di inizio e fine completamente personalizzabili** dalla Struttura di Coordinamento (sia in fase di creazione sia successivamente, es. per avvii posticipati o proroghe), secondo tre regole:

1. **Unicità dell'annualità in corso**: può essere attiva una sola annualità per volta. Quando il Coordinamento attiva una nuova annualità, l'eventuale annualità precedente ancora aperta viene automaticamente archiviata.
2. **Chiusura automatica a scadenza**: superata la data di fine configurata per il ciclo (predefinita al 31 Dicembre), la procedura si chiude automaticamente e transita nell'**Archivio Storico** in modalità di sola consultazione. Prorogando la data di fine dal pannello *Controllo Annualità* è comunque possibile riaprirla.
3. **Sospensione temporanea ed eliminazione**:
   - Se un'annualità contiene già dati (schede avviate, prestazioni o note inserite), non può essere eliminata ma può essere posta dal Coordinamento in **sospensione temporanea** (congelamento in sola lettura per tutte le strutture).
   - Solo le **annualità vuote** (prive di dati o attività) possono essere eliminate dal sistema.

---

## 4. Guida per il Referente di Struttura

### 4.1 La Scheda di Valutazione

Accedendo a `/dipartimento`, il Referente visualizza la scheda della propria struttura per l'annualità selezionata. La pagina include:
- **Selettore Annualità** (in alto a destra): consente di passare dall'anno in corso alle annualità precedenti (Archivio Storico).
- **Banner di Stato**: segnala eventuali stati particolari:
  - *Sospensione temporanea*: scheda in sola lettura fino alla riattivazione da parte del Coordinamento.
  - *Archivio Storico*: annualità conclusa e consultabile in sola lettura.
  - *Relazione Finale Trasmessa*: scheda già inviata e chiusa in sola lettura (riapribile solo dal Coordinamento).
- **Intestazione Struttura e Indicatori**: mostra codice struttura, stato complessivo della scheda, percentuale di **Avanzamento Globale** (0–100%) e i pulsanti rapidi **Scarica Scheda (PDF)** e **Assistenza**.
- **Referenti Assegnati**: riepiloga i nominativi, le qualifiche e i recapiti (email e telefono) di tutti i referenti associati alla struttura.
- **Raccomandazioni Metodologiche del Coordinamento**: mostra eventuali direttive operative e priorità stabilite dal Coordinamento per l'annualità in corso.

---

### 4.2 Fase 1 e Cristallizzazione della Prestazione Erogata

Il primo adempimento obbligatorio consiste nell'individuare il servizio/prestazione pubblica da sottoporre a valutazione partecipativa:

1. Selezionare la **Fase 1** nello stepper.
2. Compilare i campi:
   - **Denominazione della Prestazione / Servizio \*** (es. *Rilascio certificati anagrafici tramite sportello telematico*)
   - **Ufficio / Servizio Competente** (es. *Servizio Relazioni con il Pubblico e Demografici*)
3. Se si desidera salvare temporaneamente senza bloccare la scelta, cliccare su **Salva Bozza**.
4. Quando la scelta è definitiva, cliccare su **🔒 Conferma prestazione erogata** e confermare nella finestra di dialogo.

> **Effetto vincolante (Cristallizzazione):** una volta confermata, la prestazione viene **cristallizzata** (`🔒 Prestazione Cristallizzata`) e **non è più modificabile dai referenti**. L'intero percorso delle 5 fasi farà riferimento a tale prestazione. Eventuali rettifiche o sblocchi successivi possono essere eseguiti esclusivamente dalla Struttura di Coordinamento.

---

### 4.3 Compilazione delle 5 Fasi e Salvataggio Automatico

Lo stepper orizzontale consente di navigare tra le **5 Fasi** del ciclo:

| Fase | Titolo | Contenuto richiesto |
|---|---|---|
| **1** | **Scelta della prestazione erogata** | Servizio pubblico selezionato, motivazione della scelta, rilevanza per cittadini/imprese, destinatari e ufficio competente. |
| **2** | **Mapping degli stakeholders** | Censimento e mappatura dei portatori di interesse (utenti diretti, associazioni di categoria, ordini professionali, organizzazioni sindacali, terzo settore). |
| **3** | **Focus group con gli stakeholders** | Svolgimento dei tavoli di lavoro e degli incontri, date, partecipanti, sintesi dei temi trattati e criticità/fabbisogni emersi. |
| **4** | **Implementazione dei miglioramenti delle criticità** | Misure correttive, interventi organizzativi, procedurali o digitali avviati o programmati per risolvere le criticità emerse nei focus group. |
| **5** | **Customer satisfaction** | Modalità e canali di somministrazione dei questionari, periodo di rilevazione, risultati di gradimento e prospettive future. |

Per ciascuna fase sono disponibili:
- **Istruzioni operative di compilazione** contestuali alla fase selezionata.
- **Stato Fase** (menu a tendina in alto a destra nel riquadro della fase):
  - `⚪ Non avviata` (0%)
  - `🟡 In corso` (10%)
  - `🟢 Completata` (20%)
- **Area di testo** per la descrizione dettagliata dell'operato svolto.
- **Salvataggio Automatico (Autosave)**: dopo circa **3,5 secondi** dall'ultima modifica al testo, la piattaforma salva automaticamente la bozza sul server mostrando un indicatore di stato (*Modifiche non salvate* → *Salvataggio bozza automatico...* → *Bozza salvata automaticamente alle HH:MM:SS*).
- **Salvataggio Manuale**: il pulsante **Salva Operato Fase** salva immediatamente testo e stato della fase e aggiorna l'avanzamento complessivo.

---

### 4.4 Note e Feedback di Coordinamento

In qualsiasi fase è possibile cliccare su **Note & Feedback** (con il contatore delle note presenti) per aprire la finestra di dialogo collaborativo tra la Struttura e il Coordinamento:
- Visualizza lo storico dei messaggi con indicazione dell'autore, del ruolo (`Coordinamento` o `Referente`), della fase di riferimento e di data/ora.
- Permette di inviare una nuova nota scegliendo dal menu a tendina se riferirla a **Generale** oppure a una specifica **Fase (1–5)**.
- Ogni nota può essere contrassegnata come risolta (`Segna Risolta`) o riaperta (`✓ Risolta`).

---

### 4.5 Scaricamento PDF e Trasmissione della Relazione Finale

Nella barra inferiore **Relazione Finale e Sintesi Consolidata (PDF Unico)** sono disponibili due azioni:

1. **Scarica Scheda (PDF)**: genera e scarica in qualsiasi momento il documento PDF ufficiale impaginato per la Pubblica Amministrazione, completo di intestazione istituzionale dell'Ente, inquadramento della struttura, rendicontazione integrale delle 5 fasi e sezione firme dei referenti.
2. **Invia Relazione e Chiudi Valutazione**: conclude formalmente il ciclo annuale per la struttura.
   - È obbligatorio aver indicato la denominazione della prestazione erogata.
   - Alla conferma nella finestra modale, la piattaforma genera la relazione finale consolidata, imposta lo stato su **Trasmessa** (`100%`) e blocca la scheda in sola lettura.

> Se dopo la trasmissione fosse necessario apportare modifiche, occorre rivolgersi alla Struttura di Coordinamento (che può riaprire la scheda).

---

### 4.6 Consultazione dell'Archivio Storico

Utilizzando il menu **Annualità** in alto nella scheda, il Referente può selezionare qualsiasi annualità passata per consultare in sola lettura le 5 fasi compilate, le note e scaricare il PDF storico.

---

## 5. Guida per la Struttura di Coordinamento

### 5.1 Primo Avvio e Configurazione Iniziale

Al primo avvio su database vuoto, la piattaforma inizializza automaticamente solo l'account Coordinatore configurato nel file `.env`, l'annualità solare corrente (vuota) e i 3 modelli di comunicazione di base.

Per popolare la piattaforma:
1. Accedere con l'account Coordinatore configurato in `.env`.
2. Aprire **⚙️ Gestione → Gestione Strutture** (`/strutture`) e inserire le strutture dell'Ente manualmente oppure importandole massivamente tramite file CSV.
3. Aprire **⚙️ Gestione → Gestione Referenti** (`/referenti`) e creare gli account operativi dei referenti associandoli alle rispettive strutture.
4. *(Facoltativo)* Aprire **⚙️ Gestione → Controllo Annualità** (`/controllo-cicli`) o la scheda di una struttura per impostare le raccomandazioni metodologiche dell'anno.

---

### 5.2 Cruscotto Generale di Monitoraggio (Matrice Strutture × 5 Fasi)

La vista principale del Coordinatore (`/dashboard`) offre una visione d'insieme in tempo reale su tutte le strutture partecipanti:

- **Barra Superiore**:
  - Selettore **Annualità** (per passare tra anno in corso e archivi storici).
  - Pulsante **+ Nuova Annualità** (avvia la procedura guidata per un nuovo anno).
  - Pulsanti **Registro Attività** ed **Esporta CSV**.
- **4 Card KPI Riepilogative**:
  - *Dipartimenti Totali* nel perimetro dell'annualità.
  - *Prestazioni Definite* (numero e percentuale di strutture che hanno indicato la prestazione).
  - *Relazioni Trasmesse* (pratiche formalmente concluse).
  - *Progresso Complessivo* (avanzamento medio percentuale).
- **Barra di Ricerca e Filtri**:
  - Ricerca testuale per nome struttura, codice o denominazione prestazione.
  - Filtro per stato (`Tutti gli stati`, `Non avviata`, `In corso`, `Completata`, `Trasmessa / Chiusa`).
  - Casella **Solo con segnalazioni aperte**, per individuare rapidamente le strutture con ticket di supporto in sospeso.
- **Tabella Matrice (Strutture × 5 Fasi)**:
  - Mostra codice, denominazione struttura, data ultimo aggiornamento, prestazione erogata, **5 semafori di fase** (`–` Non avviata, `•` In corso, `✓` Completata), barra di progresso / badge `✓ Trasmessa`, contatore **Segnalazioni** e pulsanti **Scheda PDF** e **Dettaglio**.

---

### 5.3 Registro Attività Recenti ed Esportazione CSV/PDF

- **Registro Attività**: apre un pannello laterale a scorrimento con il log cronologico delle ultime azioni effettuate in piattaforma (aggiornamenti fasi, conferme, trasmissioni, note), indicando struttura, descrizione dell'operazione, utente e orario.
- **Esporta CSV**: scarica un file `.csv` (codifica UTF-8 con BOM e separatore `;`, compatibile con Microsoft Excel) contenente per ogni struttura: codice, nome, prestazione, descrizione, stato globale, avanzamento %, stato e testo integrale di ciascuna delle 5 fasi, e data ultimo aggiornamento.
- **Scheda PDF**: scaricabile per ogni singola struttura direttamente dalla matrice o dalla pagina di dettaglio.

---

### 5.4 Interventi Diretti sulla Scheda della Struttura

Quando il Coordinatore apre la scheda di una struttura (`/dipartimento/:id`), oltre a tutte le funzioni di visualizzazione, compilazione, note e download PDF, dispone di comandi amministrativi riservati:

- **Raccomandazioni Metodologiche del Coordinamento**: tramite `+ Aggiungi Raccomandazioni` / `✏️ Modifica Raccomandazioni` può inserire o aggiornare le direttive visibili a tutte le strutture per l'annualità selezionata.
- **Gestione Prestazione Cristallizzata**:
  - **✏️ Rettifica Coordinamento**: modifica direttamente denominazione e ufficio competente della prestazione (azione tracciata nell'Audit Log).
  - **🔓 Sblocca Prestazione**: revoca la cristallizzazione consentendo ai referenti di modificare e riconfermare la prestazione in Fase 1.
- **Riapertura Scheda Trasmessa**: se una struttura ha già chiuso e trasmesso la relazione finale, il Coordinatore vede il pulsante **Riapri Scheda per Modifiche**, con possibilità di inserire una motivazione per il referente.

---

### 5.5 Gestione Referenti (`/referenti`)

Consente di amministrare l'anagrafica completa dei referenti (senza limiti minimi o massimi per struttura):
- **KPI**: Referenti Censiti, Account Attivi, Account Disattivati e **Strutture Senza Referenti** (pannello espandibile per assegnazione rapida).
- **Ricerca e Filtri**: ricerca libera per nome, email, telefono o qualifica; filtri per Struttura, Stato e Ruolo.
- **📥 Esporta CSV**: scarica l'elenco filtrato dei referenti.
- **+ Registra Nuovo Referente**: crea un nuovo account specificando Nome e Cognome, Email Istituzionale, Password (con generatore casuale `🎲 Genera password`), Struttura, Qualifica/Ufficio e Telefono.
- **Azioni per ciascun referente**: invio email diretto con modelli precompilati (`✉️`), modifica anagrafica/password (`✏️`), attivazione/disattivazione account ed eliminazione (`🗑️`, non consentita per il proprio account o se esistono riferimenti storici/audit).

---

### 5.6 Gestione Strutture (`/strutture`)

Permette di configurare il perimetro delle strutture partecipanti per ciascuna annualità:

- **Selettore Annualità**: sceglie l'anno su cui operare.
- **Schede di visualizzazione**:
  - **Partecipanti [Anno]**: strutture incluse nel perimetro annuale con codice, denominazione, email istituzionale, numero referenti (cliccabile per gestire i referenti della struttura), prestazione, stato scheda e azioni (*Apri scheda*, *Modifica anagrafica*, *Escludi*).
    > *Nota:* l'esclusione dall'annualità è consentita solo se la scheda non è stata ancora avviata e non contiene dati istruttori; in caso contrario compare l'icona `🔒`.
  - **Disponibili / Non Incluse**: strutture censite nell'anagrafica generale ma non ancora incluse nell'annualità selezionata, includibili con un clic.
- **Strumenti di popolamento**:
  - **📥 Importa da Anno Precedente**: replica il perimetro delle strutture dall'annualità precedente.
  - **📄 Carica da File CSV** e **⬇️ Modello CSV**: consente di scaricare il tracciato CSV standard e importare massivamente le strutture (supporta sia file a 4 colonne `codice;denominazione;email;descrizione` sia elenchi a singola colonna con generazione automatica dei codici).
  - **+ Aggiungi Struttura a Mano**: crea una nuova struttura e, se desiderato, la include subito nel perimetro annuale.

---

### 5.7 Controllo Annualità e Procedura Guidata Nuova Annualità (`/controllo-cicli`)

Pannello di governo dei cicli annuali:
- **Riquadro Annualità Attiva / Sospesa**: mostra lo stato corrente, il periodo configurato (`start_date – end_date`), l'avanzamento medio e i comandi:
  - **📅 Modifica Date**: personalizza la data di inizio e la data di fine del ciclo (con aggiornamento automatico della scadenza, del PDF e del segnaposto `{data_termine}` nelle comunicazioni).
  - **⏸️ Metti in Sospensione** / **▶️ Revoca Sospensione**: congela temporaneamente o riattiva la compilazione per tutte le strutture.
  - **🔒 Chiudi Annualità**: archivia manualmente il ciclo corrente.
  - **🗑️ Elimina (Annualità Vuota)**: visibile solo se l'annualità non contiene alcun dato.
- **Tabella Registro di Controllo delle Annualità**: elenca tutti gli anni censiti con periodo di vigenza, stato istituzionale (`IN CORSO`, `SOSPESA`, `SCADUTA`, `PROGRAMMATA`, `CHIUSA / ARCHIVIO`), numero di strutture inizializzate, avanzamento medio e comandi di controllo (incluso il tasto **📅 Date** su ogni riga per personalizzare o prorogare le scadenze).
- **+ Avvia Nuova Annualità (Wizard in 4 passi)**:
  1. *Dati Istituzionali & Periodo*: anno progressivo automatico, **data di inizio e data di fine personalizzabili** (precompilate `01/01 – 31/12`), titolo istituzionale, linee di indirizzo e opzione di attivazione immediata.
  2. *Perimetro Strutture Partecipanti*: scelta rapida tra *Eredita da Anno Prec.*, *Tutte le Strutture* o selezione *Personalizzata*, con possibilità di importare un CSV direttamente dal wizard.
  3. *Metodologia e Raccomandazioni*: riepilogo delle 5 fasi e raccomandazioni metodologiche dell'anno.
  4. *Riepilogo e Avvio*: crea l'annualità e inizializza automaticamente le schede e le 5 fasi per le strutture selezionate.

---

### 5.8 Modelli & Comunicazioni Istituzionali (`/comunicazioni`)

Modulo dedicato all'invio di avvisi precompilati alle strutture e alla gestione dei template:

#### Scheda 1: Invio Comunicazioni per Struttura
1. **Selezione del Template**: menu a tendina diviso tra *Modelli Istituzionali di Sistema* (comunicazione prestazione Fase 1, termine ultimo 31 Dicembre, attivazione questionari Fase 5) e *Modelli Personalizzati*.
2. **Selezione Rapida delle Strutture**:
   - `✓ Tutte`
   - `⚠️ Prestazione Mancante` (strutture che non hanno ancora indicato la prestazione in Fase 1)
   - `📉 Fasi Incomplete` (strutture con avanzamento < 100%)
   - `✕ Deseleziona Tutte`
   - Filtro testuale per nome struttura, codice, prestazione o referente.
3. **Invio Cumulativo o Singolo**:
   - **Barra di invio cumulativo**: mostra il numero di strutture e referenti selezionati, permette di copiare tutte le email negli appunti (`📋 Copia Email`) oppure di aprire il client email predefinito (`mailto:`) con i destinatari inseriti in **CCN (BCC)** per tutela della privacy.
   - **Schede per singola struttura**: mostra l'anteprima del messaggio precompilato con i dati reali (nominativi ed email dei referenti, prestazione scelta, avanzamento %, data termine) e consente di inviare l'email mirata alla struttura o al singolo referente, oppure copiare il testo.

#### Scheda 2: Catalogo & Creazione Template
- Consente di creare nuovi template (`+ Crea Nuovo Template`), modificare o eliminare quelli personalizzati (i 3 modelli di sistema predefiniti sono modificabili ma protetti da eliminazione).
- **Palette di segnaposto cliccabili**: `{ente}`, `{dipartimento}`, `{codice_struttura}`, `{email_struttura}`, `{nome_referente}`, `{email_referente}`, `{telefono_referente}`, `{qualifica_referente}`, `{anno_campagna}`, `{titolo_campagna}`, `{data_termine}`, `{prestazione_scelta}`, `{stato_prestazione}`, `{avanzamento_percentuale}`, `{stato_valutazione}`, `{link_piattaforma}`.
- **Anteprima in tempo reale (Live Preview)** con dati simulati durante la digitazione.

---

## 6. Segnalazione Problemi, Helpdesk e Bug Software

### Segnalazioni & Helpdesk (`/segnalazioni`)
Canale per problemi operativi, chiarimenti metodologici sulle 5 fasi o gestione utenze:
- I **Referenti** aprono segnalazioni dal pulsante **⚠️ Segnala Problema** (o da `/segnalazioni`), indicando tipologia, urgenza, fase opzionale, oggetto, descrizione e recapiti.
- Il **Coordinamento** visualizza tutte le segnalazioni delle strutture, può filtrarle per stato, categoria e struttura, e gestirle tramite **Prendi in Carico**, **Segna come Risolta** (con note di riscontro), **Riapri Segnalazione** ed **Elimina**.

### Segnalazione Bug Tecnici (`/segnala-bug`)
Canale separato dall'helpdesk operativo, raggiungibile dal menu **⚙️ Gestione** e dal footer, dedicato esclusivamente a malfunzionamenti software, anomalie grafiche o errori applicativi, con tracciamento di gravità, schermata interessata, browser e note tecniche di risoluzione.

---

## 7. Calcolo dell'Avanzamento e Stati delle Schede

### Stati della singola Fase
- `NON_AVVIATA` → **0%**
- `IN_CORSO` → **10%**
- `COMPLETATA` → **20%**

L'**Avanzamento Globale** della scheda (da `0%` a `100%`) è dato dalla somma dei punteggi delle 5 fasi.

### Stati complessivi della Scheda di Valutazione
- **Non avviata (`NON_AVVIATA`)**: nessuna fase avviata e nessuna prestazione indicata.
- **In corso (`IN_CORSO`)**: almeno una fase avviata/completata oppure prestazione indicata.
- **Completata (`COMPLETATA`)**: tutte e 5 le fasi contrassegnate come `Completata` (100%), ma relazione finale non ancora trasmessa.
- **Trasmessa (`TRASMESSO`)**: relazione finale inviata formalmente al Coordinamento (`100%`, scheda chiusa in sola lettura).
