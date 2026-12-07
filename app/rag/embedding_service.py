
from threading import Lock

from app.core.config import settings


class EmbeddingService:

    def __init__(self):
        self._model = None
        self._model_lock = Lock()

    @property
    def model(self):
        if self._model is None:
            with self._model_lock:
                if self._model is None:
                    from sentence_transformers import SentenceTransformer

                    print("Loading embedding model...")
                    self._model = SentenceTransformer(
                        settings.EMBEDDING_MODEL
                    )
                    print("Embedding model loaded successfully.")

        return self._model

    def generate_embedding(self, text: str):
        embedding = self.model.encode(
            text,
            normalize_embeddings=True
        )

        return embedding.tolist()

    def generate_embeddings(self, texts: list[str]):
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return embeddings.tolist()


embedding_service = EmbeddingService()
