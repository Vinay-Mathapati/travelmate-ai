from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import ACTIVE_DB_DIALECT, Base, SessionLocal, engine
from app.routers import auth_router, chat_router, destinations_router, maps_router, trips_router
from app.seed_data import seed_database
from app.services.rag_service import rag_index

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
        rag_index.build_from_db(db)
        logger.info(
            "TravelMate AI started (db=%s, rag_docs=%d, gemini_configured=%s)",
            ACTIVE_DB_DIALECT,
            len(rag_index.documents),
            bool(settings.gemini_api_key),
        )
    finally:
        db.close()
    yield


app = FastAPI(
    title="TravelMate AI API",
    description="Intelligent Travel & Tourist Guide powered by LangGraph Multi-Agent RAG, Open-Meteo, and Maps APIs.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(destinations_router.router)
app.include_router(trips_router.router)
app.include_router(chat_router.router)
app.include_router(maps_router.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "database_dialect": ACTIVE_DB_DIALECT,
        "gemini_configured": bool(settings.gemini_api_key),
        "google_maps_configured": bool(settings.google_maps_api_key),
        "rag_documents_indexed": len(rag_index.documents),
    }
