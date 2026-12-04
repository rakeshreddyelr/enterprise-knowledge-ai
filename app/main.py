from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.api.routes import router
from app.api.embedding_routes import router as embedding_router
from app.api.rag_routes import router as rag_router




app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Enterprise Knowledge AI - RAG Application"
)
app.include_router(router)
app.include_router(embedding_router)
app.include_router(rag_router)



@app.get("/")
def home():

    return {
        "message": "Enterprise Knowledge AI is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):

    db.execute(text("SELECT 1"))

    return {
        "database": "connected"
    }