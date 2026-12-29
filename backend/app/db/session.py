import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings


def _ensure_sqlite_directory(db_url: str) -> None:
    if not db_url.startswith("sqlite:///") or db_url in ("sqlite:///:memory:", "sqlite://"):
        return
    file_path = db_url.replace("sqlite:///", "", 1)
    parent_dir = os.path.dirname(file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)


_ensure_sqlite_directory(settings.DATABASE_URL)

# SQLite engine configuration
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
