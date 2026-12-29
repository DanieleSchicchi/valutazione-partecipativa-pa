import logging
import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

DEFAULT_DEV_SECRET_KEY = "cambia-questa-chiave-con-una-stringa-casuale-sicura"


class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = ""
    API_V1_STR: str = "/api"
    SECRET_KEY: str = os.getenv("SECRET_KEY", DEFAULT_DEV_SECRET_KEY)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database & Storage
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/valutazione.db")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./data/attachments")
    MAX_UPLOAD_SIZE_MB: int = 15
    ALLOWED_ATTACHMENT_EXTENSIONS: List[str] = [
        ".pdf", ".p7m", ".doc", ".docx", ".xls", ".xlsx", ".odt", ".ods", ".png", ".jpg", ".jpeg"
    ]

    # CORS (comma-separated string for easy .env / Docker Compose usage)
    CORS_ORIGINS: str = (
        "http://localhost:5173,http://localhost:3000,http://localhost:8000,"
        "http://localhost:8005,http://127.0.0.1:5173,http://127.0.0.1:8000,http://127.0.0.1:8005"
    )

    # Security & Rate Limiting
    LOGIN_RATE_LIMIT_ATTEMPTS: int = 5
    LOGIN_RATE_LIMIT_WINDOW_MINUTES: int = 15

    # Initial Coordinator Bootstrap (created ONLY on first startup when no coordinator exists)
    ADMIN_EMAIL: str = "coordinamento@ente.example.it"
    ADMIN_PASSWORD: str = "CambiaQuestaPassword2026!"
    ADMIN_FULL_NAME: str = "Struttura di Coordinamento"
    ADMIN_JOB_TITLE: str = "Ufficio di Coordinamento Valutazione Partecipativa"
    ADMIN_PHONE: str = ""

    # Institutional Branding (runtime-configurable via .env)
    ORG_NAME: str = "Ente Pubblico"
    ORG_SUBTITLE: str = "Struttura di Coordinamento"
    ORG_ACRONYM: str = "PA"
    ORG_OFFICE: str = "Ufficio Valutazione Partecipativa e Performance"
    ORG_ADDRESS: str = ""
    ORG_EMAIL: str = "valutazionepartecipativa@ente.example.it"
    ORG_PEC: str = ""
    ORG_PORTAL_URL: str = ""
    PLATFORM_URL: str = "http://localhost:8005"
    ORG_REGULATORY_REF: str = "Ai sensi del D.Lgs. n. 150/2009 e s.m.i. e del PIAO vigente"

    # Visual Identity Colors (hex, Designers Italia defaults)
    PRIMARY_COLOR: str = "#0066cc"
    PRIMARY_DARK_COLOR: str = "#004080"
    ACCENT_COLOR: str = "#f59e0b"
    ACCENT_SECONDARY_COLOR: str = "#004080"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def effective_project_name(self) -> str:
        if self.PROJECT_NAME and self.PROJECT_NAME.strip():
            return self.PROJECT_NAME.strip()
        return f"Valutazione Partecipativa - {self.ORG_NAME}"

    @property
    def cors_origins_list(self) -> List[str]:
        raw = (self.CORS_ORIGINS or "").strip()
        if not raw:
            return []
        if raw.startswith("["):
            import json
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(o).strip() for o in parsed if str(o).strip()]
            except Exception:
                pass
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    def public_config(self) -> dict:
        return {
            "project_name": self.effective_project_name,
            "org_name": self.ORG_NAME,
            "org_subtitle": self.ORG_SUBTITLE,
            "org_acronym": (self.ORG_ACRONYM or "PA")[:4],
            "org_office": self.ORG_OFFICE,
            "org_address": self.ORG_ADDRESS,
            "org_email": self.ORG_EMAIL,
            "org_pec": self.ORG_PEC,
            "org_portal_url": self.ORG_PORTAL_URL,
            "platform_url": self.PLATFORM_URL,
            "org_regulatory_ref": self.ORG_REGULATORY_REF,
            "primary_color": self.PRIMARY_COLOR,
            "primary_dark_color": self.PRIMARY_DARK_COLOR,
            "accent_color": self.ACCENT_COLOR,
            "accent_secondary_color": self.ACCENT_SECONDARY_COLOR,
        }


settings = Settings()

if settings.SECRET_KEY == DEFAULT_DEV_SECRET_KEY:
    logger.warning(
        "SECRET_KEY utilizza il valore predefinito di sviluppo. "
        "Imposta una SECRET_KEY robusta nel file .env prima della messa in produzione."
    )
