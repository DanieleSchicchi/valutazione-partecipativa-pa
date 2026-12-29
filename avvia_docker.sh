#!/usr/bin/env bash

# ==============================================================================
# Script di avvio Docker per la Piattaforma Valutazione Partecipativa
# ==============================================================================

set -euo pipefail

# Colori per output terminale (ANSI-C quoting)
GREEN=$'\033[0;32m'
BLUE=$'\033[0;34m'
YELLOW=$'\033[1;33m'
CYAN=$'\033[0;36m'
RED=$'\033[0;31m'
BOLD=$'\033[1m'
RESET=$'\033[0m'

# Spostati nella cartella radice del progetto
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Funzione per mostrare l'help
show_help() {
    cat << EOF
${BOLD}Utilizzo:${RESET} $0 [OPZIONI]

Script per la gestione e l'avvio del container Docker della Piattaforma Valutazione Partecipativa.

${BOLD}Opzioni:${RESET}
  -d, --detach        Avvia in background (predefinito)
  -f, --foreground    Avvia in primo piano mostrando i log in tempo reale
  -b, --build         Forza il rebuild dell'immagine Docker (incluso di default all'avvio)
      --no-build      Avvia senza ricostruire l'immagine
  -s, --stop          Ferma i container (docker compose down)
  -r, --restart       Riavvia i container
  -l, --logs          Mostra i log in streaming (docker compose logs -f)
      --status        Mostra lo stato del container
  -h, --help          Mostra questo messaggio di aiuto

${BOLD}Esempi:${RESET}
  $0                  # Avvia in background ricompilando se necessario
  $0 --foreground     # Avvia in primo piano
  $0 --logs           # Visualizza i log
  $0 --stop           # Ferma il container
EOF
}

# Verifica installazione Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}[ERRORE] Docker non è installato o non è presente nel PATH.${RESET}" >&2
    exit 1
fi

# Verifica se il demone Docker è in esecuzione
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}[ERRORE] Il demone Docker non è attivo o non hai i permessi necessari per accedere al socket Docker.${RESET}" >&2
    echo -e "${YELLOW}Suggerimento: avvia Docker con 'sudo systemctl start docker' o verifica di appartenere al gruppo 'docker'.${RESET}" >&2
    exit 1
fi

# Rileva se usare 'docker compose' (plugin v2) o 'docker-compose' (standalone v1)
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    echo -e "${RED}[ERRORE] Né 'docker compose' né 'docker-compose' sono disponibili.${RESET}" >&2
    exit 1
fi

# Modalità e flag predefiniti
MODE="detach"
BUILD_FLAG="--build"

# Parsing argomenti da riga di comando
while [[ $# -gt 0 ]]; do
    case "$1" in
        -h|--help)
            show_help
            exit 0
            ;;
        -d|--detach)
            MODE="detach"
            shift
            ;;
        -f|--foreground)
            MODE="foreground"
            shift
            ;;
        -b|--build)
            BUILD_FLAG="--build"
            shift
            ;;
        --no-build)
            BUILD_FLAG=""
            shift
            ;;
        -s|--stop|--down)
            echo -e "${CYAN}Arresto del servizio Valutazione Partecipativa...${RESET}"
            $COMPOSE_CMD down
            echo -e "${GREEN}✓ Container arrestati con successo.${RESET}"
            exit 0
            ;;
        -r|--restart)
            echo -e "${CYAN}Riavvio del servizio Valutazione Partecipativa...${RESET}"
            $COMPOSE_CMD restart
            echo -e "${GREEN}✓ Container riavviati con successo.${RESET}"
            exit 0
            ;;
        -l|--logs)
            echo -e "${CYAN}Visualizzazione dei log (premi Ctrl+C per uscire)...${RESET}"
            $COMPOSE_CMD logs -f
            exit 0
            ;;
        --status)
            $COMPOSE_CMD ps
            exit 0
            ;;
        *)
            echo -e "${RED}[ERRORE] Opzione sconosciuta: $1${RESET}" >&2
            show_help
            exit 1
            ;;
    esac
done

echo -e "${BLUE}${BOLD}================================================================${RESET}"
echo -e "${BLUE}${BOLD}           Piattaforma Valutazione Partecipativa PA             ${RESET}"
echo -e "${BLUE}${BOLD}================================================================${RESET}"

# Verifica e configurazione file .env
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo -e "${YELLOW}[INFO] File .env non trovato. Creazione a partire da .env.example...${RESET}"
        cp .env.example .env
        # Genera automaticamente una SECRET_KEY casuale robusta se disponibile openssl o python3
        GENERATED_KEY=""
        if command -v openssl &> /dev/null; then
            GENERATED_KEY="$(openssl rand -hex 32)"
        elif command -v python3 &> /dev/null; then
            GENERATED_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
        fi
        if [ -n "$GENERATED_KEY" ]; then
            sed -i.bak "s|^SECRET_KEY=.*|SECRET_KEY=${GENERATED_KEY}|" .env && rm -f .env.bak
            echo -e "${GREEN}✓ Generata automaticamente una SECRET_KEY univoca in .env.${RESET}"
        fi
        echo -e "${YELLOW}[AVVISO] Personalizza .env (es. ORG_NAME, ADMIN_EMAIL, ADMIN_PASSWORD) prima dell'uso in produzione.${RESET}"
    else
        echo -e "${YELLOW}[AVVISO] File .env non trovato. Verranno usate le variabili di default.${RESET}"
    fi
fi

# Lettura delle impostazioni principali da .env
APP_PORT=$(grep -E '^[[:space:]]*APP_PORT=' .env 2>/dev/null | cut -d '=' -f2- | tr -d ' "\r' || true)
APP_PORT="${APP_PORT:-8005}"
ADMIN_EMAIL=$(grep -E '^[[:space:]]*ADMIN_EMAIL=' .env 2>/dev/null | cut -d '=' -f2- | tr -d ' "\r' || true)
ADMIN_EMAIL="${ADMIN_EMAIL:-coordinamento@ente.example.it}"

# Assicura esistenza della directory data per la persistenza SQLite e allegati
if [ ! -d "./data" ]; then
    mkdir -p "./data/attachments"
    echo -e "${GREEN}✓ Creata directory di persistenza './data'${RESET}"
fi

# Avvio in modalità selezionata
if [ "$MODE" = "foreground" ]; then
    echo -e "${CYAN}[1/1] Avvio container in primo piano (${COMPOSE_CMD} up ${BUILD_FLAG})...${RESET}"
    echo -e "${YELLOW}Premi Ctrl+C per arrestare l'applicazione.${RESET}\n"
    $COMPOSE_CMD up $BUILD_FLAG
else
    echo -e "${CYAN}[1/2] Compilazione e avvio container in background...${RESET}"
    $COMPOSE_CMD up -d $BUILD_FLAG

    echo -e "${CYAN}[2/2] Verifica stato del container...${RESET}"
    sleep 2
    $COMPOSE_CMD ps 2>/dev/null || true

    echo -e "\n${GREEN}${BOLD}✓ Piattaforma avviata con successo!${RESET}\n"
    echo -e "${BOLD}Collegamenti utili:${RESET}"
    echo -e "  🌐 ${CYAN}Applicazione Web:${RESET}       ${BOLD}http://localhost:${APP_PORT}${RESET}"
    echo -e "  📚 ${CYAN}Documentazione API:${RESET}     ${BOLD}http://localhost:${APP_PORT}/api/docs${RESET}"
    echo -e "  🩺 ${CYAN}Healthcheck:${RESET}            ${BOLD}http://localhost:${APP_PORT}/api/health${RESET}"
    echo ""
    echo -e "${BOLD}Primo accesso Coordinatore (configurabile in .env):${RESET}"
    echo -e "  • Email: ${CYAN}${ADMIN_EMAIL}${RESET}"
    echo -e "  • Password: vedi variabile ${YELLOW}ADMIN_PASSWORD${RESET} nel file .env"
    echo ""
    echo -e "${BOLD}Comandi rapidi per la gestione:${RESET}"
    echo -e "  • Visualizza i log:  ${CYAN}$0 --logs${RESET}   (oppure '${COMPOSE_CMD} logs -f')"
    echo -e "  • Arresta servizio:  ${CYAN}$0 --stop${RESET}   (oppure '${COMPOSE_CMD} down')"
    echo -e "  • Stato container:   ${CYAN}$0 --status${RESET} (oppure '${COMPOSE_CMD} ps')"
    echo -e "${BLUE}${BOLD}================================================================${RESET}"
fi
