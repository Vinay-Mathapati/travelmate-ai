import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()


def _create_engine_with_fallback():
    db_url = settings.database_url
    if db_url.startswith("postgresql"):
        try:
            eng = create_engine(db_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
            with eng.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Connected to PostgreSQL database.")
            return eng, "postgresql"
        except Exception as exc:
            logger.warning(
                "PostgreSQL unavailable (%s). Falling back to local SQLite (%s).",
                exc,
                settings.sqlite_fallback_url,
            )
    eng = create_engine(
        settings.sqlite_fallback_url,
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,
    )
    return eng, "sqlite"


engine, ACTIVE_DB_DIALECT = _create_engine_with_fallback()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
