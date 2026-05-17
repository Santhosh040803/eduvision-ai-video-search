"""
embed_and_store.py — Generate embeddings for transcript chunks and persist to
ChromaDB (vector store) + PostgreSQL (metadata).
"""

import uuid

import chromadb
from sentence_transformers import SentenceTransformer
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from tqdm import tqdm


def get_db_session(database_url: str):
    engine = create_engine(database_url, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    return Session()


def get_chroma_collection(host: str, port: int) -> chromadb.Collection:
    client = chromadb.HttpClient(host=host, port=port)
    return client.get_or_create_collection(
        name="video_chunks",
        metadata={"hnsw:space": "cosine"},
    )


def store_video_metadata(
    db_session,
    video_id: str,
    title: str,
    filename: str,
    file_path: str,
    duration: float | None,
    chunk_count: int,
) -> None:
    db_session.execute(
        text("""
            INSERT INTO videos (id, title, filename, file_path, duration, chunk_count, status)
            VALUES (:id, :title, :filename, :file_path, :duration, :chunk_count, 'indexed')
            ON CONFLICT (filename) DO UPDATE
              SET title = EXCLUDED.title,
                  duration = EXCLUDED.duration,
                  chunk_count = EXCLUDED.chunk_count,
                  status = 'indexed'
        """),
        {
            "id": video_id,
            "title": title,
            "filename": filename,
            "file_path": file_path,
            "duration": duration,
            "chunk_count": chunk_count,
        },
    )
    db_session.commit()


# def store_chunks_postgres(db_session, video_id: str, chunks: list[dict]) -> None:
#     # Delete existing chunks for this video (re-ingestion case)
#     db_session.execute(
#         text("DELETE FROM transcript_chunks WHERE video_id = :vid"),
#         {"vid": video_id},
#     )
#     for chunk in chunks:
#         db_session.execute(
#             text("""
#                 INSERT INTO transcript_chunks (id, video_id, chunk_index, text, start_time, end_time)
#                 VALUES (:id, :video_id, :chunk_index, :text, :start_time, :end_time)
#             """),
#             {
#                 "id": chunk["id"],
#                 "video_id": video_id,
#                 "chunk_index": chunk["chunk_index"],
#                 "text": chunk["text"],
#                 "start_time": chunk["start_time"],
#                 "end_time": chunk["end_time"],
#             },
#         )
#     db_session.commit()






def store_chunks_postgres(db_session, video_id: str, chunks: list[dict]) -> None:
    try:
        # Delete existing chunks for re-ingestion
        db_session.execute(
            text("DELETE FROM transcript_chunks WHERE video_id = :vid"),
            {"vid": video_id},
        )
        for chunk in chunks:
            # Ensure each chunk has a unique ID
            chunk["id"] = chunk.get("id") or str(uuid.uuid4())
            db_session.execute(
                text("""
                    INSERT INTO transcript_chunks (id, video_id, chunk_index, text, start_time, end_time)
                    VALUES (:id, :video_id, :chunk_index, :text, :start_time, :end_time)
                """),
                {
                    "id": chunk["id"],
                    "video_id": video_id,
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "start_time": chunk["start_time"],
                    "end_time": chunk["end_time"],
                },
            )
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        print(f"ERROR storing chunks for video_id={video_id}: {e}")
        raise


def embed_and_store(
    video_id: str,
    title: str,
    filename: str,
    file_path: str,
    duration: float | None,
    chunks: list[dict],
    database_url: str,
    chroma_host: str,
    chroma_port: int,
    embedding_model: str = "all-MiniLM-L6-v2",
) -> None:
    print(f"  [embed] Loading embedding model: {embedding_model}")
    model = SentenceTransformer(embedding_model)

    # Assign IDs to chunks
    for chunk in chunks:
        chunk["id"] = str(uuid.uuid4())

    print(f"  [embed] Generating embeddings for {len(chunks)} chunks ...")
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, batch_size=64, show_progress_bar=True).tolist()

    print("  [store] Writing to ChromaDB ...")
    collection = get_chroma_collection(chroma_host, chroma_port)

    # Remove old vectors for this video
    try:
        collection.delete(where={"video_id": video_id})
    except Exception:
        pass  # Collection may be empty on first run

    collection.add(
        ids=[c["id"] for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[
            {
                "video_id": video_id,
                "video_title": title,
                "filename": filename,
                "start_time": c["start_time"],
                "end_time": c["end_time"],
                "chunk_index": c["chunk_index"],
            }
            for c in chunks
        ],
    )

    print("  [store] Writing to PostgreSQL ...")
    db_session = get_db_session(database_url)
    try:
        store_video_metadata(
            db_session, video_id, title, filename, file_path, duration, len(chunks)
        )
        store_chunks_postgres(db_session, video_id, chunks)
    finally:
        db_session.close()

    print(f"  [store] Done — {len(chunks)} chunks stored for '{title}'.")
