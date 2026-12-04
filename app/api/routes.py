from fastapi import APIRouter, UploadFile, File, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.services.document_service import ingest_document
import logging

logger=logging.getLogger(__name__)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        result = await ingest_document(file, db)

        return result

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        logger.exception("Document processing failed")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )