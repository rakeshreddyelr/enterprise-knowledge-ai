from sqlalchemy.orm import Session

from app.db.models import DocumentChunk
from app.rag.embedding_service import embedding_service


def generate_document_embeddings(db: Session, batch_size: int = 100):

    total_processed = 0

    try:

        while True:

            chunks = (
                db.query(DocumentChunk)
                .filter(DocumentChunk.embedding.is_(None))
                .order_by(DocumentChunk.id)
                .limit(batch_size)
                .all()
            )

            if not chunks:
                break

            texts = [chunk.content for chunk in chunks]

            embeddings = embedding_service.generate_embeddings(texts)

            for chunk, embedding in zip(chunks, embeddings):

                chunk.embedding = embedding

            db.commit()

            total_processed += len(chunks)

        return {
            "message": "Embedding generation completed",
            "total_processed": total_processed
        }

    except Exception:

        db.rollback()
        raise