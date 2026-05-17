from dataclasses import dataclass

from sqlalchemy.orm import Session

from models import TranscriptChunk, Video
from services.embedding_service import embedding_service
from services.vector_store import vector_store


@dataclass
class SearchResult:
    video_id: str
    video_title: str
    filename: str
    chunk_text: str
    start_time: float
    end_time: float
    score: float


# def semantic_search(query: str, limit: int, db: Session) -> list[SearchResult]:
#     query_embedding = embedding_service.embed_one(query)
#     # Use `k` as the parameter name for number of results
#     # results = vector_store.query(query_embedding, k=limit)
#     # results = vector_store.query(query_embedding, limit=limit)
#     results = vector_store.query(query_embedding, top_k=limit)

#     if not results["ids"] or not results["ids"][0]:
#         return []

#     output: list[SearchResult] = []
#     for doc, meta, distance in zip(
#         results["documents"][0],
#         results["metadatas"][0],
#         results["distances"][0],
#     ):
#         # Convert cosine distance to similarity score (0–1, higher = better)
#         score = round(1 - distance, 4)
#         output.append(
#             SearchResult(
#                 video_id=meta["video_id"],
#                 video_title=meta["video_title"],
#                 filename=meta["filename"],
#                 chunk_text=doc,
#                 start_time=meta["start_time"],
#                 end_time=meta["end_time"],
#                 score=score,
#             )
#         )
#     return output










def semantic_search(query: str, limit: int, db: Session) -> list[SearchResult]:
    query_embedding = embedding_service.embed_one(query)

    # Pull more results than needed to properly rank videos
    raw = vector_store.query(query_embedding, top_k=100)

    if not raw["ids"] or not raw["ids"][0]:
        return []

    from collections import defaultdict
    grouped = defaultdict(list)

    # Group chunks by video
    for doc, meta, distance in zip(
        raw["documents"][0],
        raw["metadatas"][0],
        raw["distances"][0],
    ):
        grouped[meta["video_id"]].append((distance, doc, meta))

    # --- Determine BEST VIDEO ---
    # using MEDIAN DISTANCE (most stable ranking method)
    ranked_videos = []
    for video_id, items in grouped.items():
        distances = [d for d, _, _ in items]
        distances.sort()
        median_distance = distances[len(distances)//2]
        ranked_videos.append((median_distance, video_id))

    # rank videos by similarity → lowest distance = best
    ranked_videos.sort(key=lambda x: x[0])

    best_video_id = ranked_videos[0][1]

    # --- Select top chunks from BEST VIDEO ---
    best_chunks = sorted(grouped[best_video_id], key=lambda x: x[0])[:limit]

    output: list[SearchResult] = []
    for distance, doc, meta in best_chunks:
        output.append(
            SearchResult(
                video_id=meta["video_id"],
                video_title=meta["video_title"],
                filename=meta["filename"],
                chunk_text=doc,
                start_time=meta["start_time"],
                end_time=meta["end_time"],
                score=round(1 - distance, 4),
            )
        )

    return output




def keyword_search(query: str, limit: int, db: Session) -> list[SearchResult]:
    rows = (
        db.query(TranscriptChunk, Video)
        .join(Video, TranscriptChunk.video_id == Video.id)
        .filter(TranscriptChunk.text.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )

    output: list[SearchResult] = []
    for chunk, video in rows:
        output.append(
            SearchResult(
                video_id=video.id,
                video_title=video.title,
                filename=video.filename,
                chunk_text=chunk.text,
                start_time=chunk.start_time,
                end_time=chunk.end_time,
                score=1.0,  # keyword match is always full score
            )
        )
    return output


def hybrid_search(query: str, limit: int, db: Session) -> list[SearchResult]:
    """Merge semantic + keyword results, deduplicate by chunk content, sort by score."""
    semantic = semantic_search(query, limit, db)
    keyword = keyword_search(query, limit, db)

    seen: dict[str, SearchResult] = {}
    for r in semantic:
        key = f"{r.video_id}:{r.start_time}"
        seen[key] = r

    for r in keyword:
        key = f"{r.video_id}:{r.start_time}"
        if key not in seen:
            seen[key] = r
        else:
            # Boost score if both methods found the same chunk
            seen[key].score = min(1.0, seen[key].score + 0.1)

    return sorted(seen.values(), key=lambda x: x.score, reverse=True)[:limit]







