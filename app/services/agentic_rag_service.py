
from sqlalchemy.orm import Session

from app.rag.agentic_graph import agentic_rag_graph

def answer_question_agentically(
    question: str,
    db: Session,
    top_k: int = 5
):

    initial_state = {

        "question": question,

        "search_query": question,

        "top_k": top_k,

        "db": db,

        "documents": [],

        "relevant": False,

        "retry_count": 0,

        "answer": "",

        "sources": []

    }

    result = agentic_rag_graph.invoke(initial_state)

    return {

        "question": question,

        "answer": result["answer"],

        "sources": (
            result.get("sources", [])
            if result.get("relevant", False)
            else []
        ),
            

        "retrieval_attempts": result.get("retry_count", 0) + 1

    }