from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from pydantic import BaseModel, Field

from app.db.database import get_db

from app.services.rag_service import answer_question
from app.services.agentic_rag_service import (
    answer_question_agentically
)

from app.services.conversation_service import (
    get_or_create_conversation,
    save_message,
    get_conversation_history
)

router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)

class QuestionRequest(BaseModel):

    question: str = Field(min_length=1)

    top_k: int = Field(default=5, ge=1, le=20)
    session_id: str | None = None

@router.post("/ask")
def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db)
):

    try:

        result = answer_question(
            question=request.question,
            db=db,
            top_k=request.top_k
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(e)}"
        )


@router.post("/agentic-ask")
def agentic_ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db)
):

    try:

        # Step 1: Get or create conversation

        conversation = get_or_create_conversation(
            db,
            request.session_id
        )

        # Step 2: Save user question

        save_message(
            db,
            conversation.id,
            "user",
            request.question
        )

        # Step 3: Execute Agentic RAG

        result = answer_question_agentically(
            question=request.question,
            db=db,
            top_k=request.top_k
        )

        # Step 4: Save assistant response

        save_message(
            db,
            conversation.id,
            "assistant",
            result["answer"],
            result.get("sources", [])
        )

        # Step 5: Return response

        return {
            **result,
            "session_id": conversation.session_id
        }

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question"
        )

@router.get("/conversations/{session_id}")
def get_chat_history(
    session_id: str,
    db: Session = Depends(get_db)
):

    history = get_conversation_history(
        db,
        session_id
    )

    if not history:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return history