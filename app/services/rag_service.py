from sqlalchemy.orm import Session

from app.services.retrieval_service import (
    search_similar_chunks
)

from app.rag.llm_service import llm

from app.rag.prompts import RAG_PROMPT

def answer_question(
    question: str,
    db: Session,
    top_k: int = 5
):

    # Step 1: Retrieve relevant chunks

    retrieved_chunks = search_similar_chunks(
        query=question,
        db=db,
        top_k=top_k
    )

    if not retrieved_chunks:

        return {

            "question": question,

            "answer": (
                "I could not find sufficient information "
                "in the uploaded documents."
            ),

            "sources": []

        }

    # Step 2: Prepare context

    context_parts = []

    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):

        source_label = f"Source {index}"

        context_parts.append(
            f"""
            [{source_label}]
            Document: {chunk['filename']}
            Page: {chunk['page_number']}

            Content:
            {chunk['content']}
            """
        )

        sources.append({

            "source": source_label,

            "document_id": chunk["document_id"],

            "filename": chunk["filename"],

            "page_number": chunk["page_number"],

            "chunk_id": chunk["chunk_id"],

            "similarity_score": chunk["similarity_score"]

        })

    context = "\n\n".join(context_parts)

    # Step 3: Build prompt

    prompt = RAG_PROMPT.format_messages(
        context=context,
        question=question
    )

    # Step 4: Generate answer

    response = llm.invoke(prompt)

    answer = response.content

    # Step 5: Return answer and sources

    return {

        "question": question,

        "answer": answer,

        "sources": sources

    }