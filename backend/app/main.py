import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.db.init_db import init_db
from app.api.endpoints import (
    auth,
    campaigns,
    departments,
    evaluations,
    notes,
    activity,
    export,
    support,
    communications
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB on startup
    init_db()
    yield


app = FastAPI(
    title=settings.effective_project_name,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Autenticazione"])
app.include_router(campaigns.router, prefix=f"{settings.API_V1_STR}/campaigns", tags=["Campagne Annuali"])
app.include_router(departments.router, prefix=f"{settings.API_V1_STR}/departments", tags=["Strutture e Dipartimenti"])
app.include_router(evaluations.router, prefix=f"{settings.API_V1_STR}/evaluations", tags=["Valutazioni Partecipative"])
app.include_router(notes.router, prefix=f"{settings.API_V1_STR}/evaluations", tags=["Note & Osservazioni"])
app.include_router(activity.router, prefix=f"{settings.API_V1_STR}/activity", tags=["Registro Attività"])
app.include_router(export.router, prefix=f"{settings.API_V1_STR}/export", tags=["Esportazioni"])
app.include_router(support.router, prefix=f"{settings.API_V1_STR}/support", tags=["Segnalazione Problemi & Assistenza"])
app.include_router(communications.router, prefix=f"{settings.API_V1_STR}/communications", tags=["Modelli & Comunicazioni"])


@app.get(f"{settings.API_V1_STR}/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "app": settings.effective_project_name}


@app.get(f"{settings.API_V1_STR}/config/public", tags=["Sistema"])
def get_public_config():
    """Restituisce la configurazione pubblica di personalizzazione istituzionale dell'Ente."""
    return settings.public_config()


# Mount static frontend if dist folder exists
frontend_dist = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "frontend",
    "dist"
)

if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        # Don't intercept API requests
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="Endpoint API non trovato")
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
