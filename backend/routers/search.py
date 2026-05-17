from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from services.search_service import hybrid_search, keyword_search, semantic_search

router = APIRouter()


class SearchResultItem(BaseModel):
    video_id: str
    video_title: str
    filename: str
    chunk_text: str
    start_time: float
    end_time: float
    score: float
    thumbnail_url: str


class SearchResponse(BaseModel):
    query: str
    mode: str
    total: int
    results: list[SearchResultItem]


class AskRequest(BaseModel):
    question: str
    limit: int = 5


class CitationItem(BaseModel):
    video_title: str
    start_time: float
    video_id: str


class AskResponse(BaseModel):
    question: str
    answer: str
    citations: list[CitationItem]


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, max_length=500),
    mode: str = Query("semantic", pattern="^(semantic|keyword|hybrid)$"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    q = q.strip()

    if mode == "semantic":
        results = semantic_search(q, limit, db)
    elif mode == "keyword":
        results = keyword_search(q, limit, db)
    else:
        results = hybrid_search(q, limit, db)

    items = [
        SearchResultItem(
            video_id=r.video_id,
            video_title=r.video_title,
            filename=r.filename,
            chunk_text=r.chunk_text,
            start_time=r.start_time,
            end_time=r.end_time,
            score=r.score,
            thumbnail_url=f"/api/videos/{r.video_id}/thumbnail",
        )
        for r in results
    ]

    return SearchResponse(query=q, mode=mode, total=len(items), results=items)


# -------------------------------
# LLM DISABLED — SAFE DUMMY ENDPOINT
# -------------------------------
@router.post("/ask", response_model=AskResponse)
def ask(body: AskRequest, db: Session = Depends(get_db)):
    # Return semantic results, but no AI answer
    results = semantic_search(body.question, body.limit, db)

    if not results:
        raise HTTPException(status_code=404, detail="No relevant content found for your question.")

    citations = [
        CitationItem(
            video_title=r.video_title,
            start_time=r.start_time,
            video_id=r.video_id,
        )
        for r in results
    ]

    return AskResponse(
        question=body.question,
        answer="LLM disabled. Only search results are returned.",
        citations=citations,
    )








