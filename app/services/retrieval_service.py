import numpy as np

from sqlalchemy.orm import Session

from app.db.models import DocumentChunk

from app.rag.embedding_service import embedding_service

def search_similar_chunks(
    query: str,
    db: Session,
    top_k: int = 5
):

    query_embedding = embedding_service.generate_embedding(query)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    results = (
        db.query(DocumentChunk)
        .filter(DocumentChunk.embedding.is_not(None))
        .order_by(distance)
        .limit(top_k)
        .all()
    )

    response = []

    for chunk in results:

        vector = np.array(chunk.embedding)

        query_vector = np.array(query_embedding)

        similarity = float(
            np.dot(vector, query_vector)
        )

        response.append({

            "chunk_id": chunk.id,

            "document_id": chunk.document_id,

            "filename": chunk.document.filename,

            "content": chunk.content,

            "page_number": chunk.page_number,

            "chunk_index": chunk.chunk_index,

            "similarity_score": round(similarity, 4)

        })

    return response