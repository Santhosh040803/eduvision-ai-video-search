from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_tables
from routers import search, videos
from services.embedding_service import embedding_service
from services.vector_store import vector_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create DB tables, warm up embedding model, init ChromaDB collection
    create_tables()
    embedding_service.warmup()
    vector_store.init_collection()
    yield
    # Shutdown (nothing to clean up for POC)


app = FastAPI(
    title="AI Video Search API",
    description="Semantic search across educational video transcripts",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router, prefix="/api")
app.include_router(videos.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
