from sentence_transformers import SentenceTransformer

from config import settings


class EmbeddingService:
    _model: SentenceTransformer | None = None

    def warmup(self):
        self._model = SentenceTransformer(settings.embedding_model)

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(settings.embedding_model)
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, convert_to_numpy=True).tolist()

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]


embedding_service = EmbeddingService()
