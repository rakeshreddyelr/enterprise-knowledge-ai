from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from pydantic import BaseModel, Field

from app.db.database import get_db

from app.services.embedding_service import (
    generate_document_embeddings
)

from app.services.retrieval_service import (
    search_similar_chunks
)


router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


class SearchRequest(BaseModel):

    query: str = Field(min_length=1)

    top_k: int = Field(default=5, ge=1, le=20)


@router.post("/generate-embeddings")
def generate_embeddings(
    db: Session = Depends(get_db)
):

    try:

        return generate_document_embeddings(db)

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Embedding generation failed: {str(e)}"
        )


@router.post("/search")
def semantic_search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):

    try:

        results = search_similar_chunks(
            query=request.query,
            db=db,
            top_k=request.top_k
        )

        return {

            "query": request.query,

            "total_results": len(results),

            "results": results

        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )