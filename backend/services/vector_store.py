from typing import Optional, Any, List
import chromadb

from config import settings


COLLECTION_NAME = "video_chunks"


class VectorStore:
    def __init__(self):
        self._client: chromadb.HttpClient | None = None
        self._collection = None

    def _get_client(self):
        if self._client is None:
            # Connect to the *remote ChromaDB container*
            self._client = chromadb.HttpClient(
                host=settings.chroma_host,
                port=settings.chroma_port,
            )
        return self._client

    def init_collection(self):
        client = self._get_client()

        try:
            self._collection = client.get_collection(COLLECTION_NAME)
        except Exception:
            self._collection = client.create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

    def query(self, query_embedding: List[float], top_k: int = 5):
        if self._collection is None:
            self.init_collection()

        return self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )


vector_store = VectorStore()













