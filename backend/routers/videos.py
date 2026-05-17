import os
import subprocess
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models import TranscriptChunk, Video

router = APIRouter()


class ChunkOut(BaseModel):
    chunk_index: int
    text: str
    start_time: float
    end_time: float


class VideoOut(BaseModel):
    id: str
    title: str
    filename: str
    duration: float | None
    chunk_count: int
    status: str


class VideoDetail(VideoOut):
    chunks: list[ChunkOut]


@router.get("/videos", response_model=list[VideoOut])
def list_videos(db: Session = Depends(get_db)):
    return db.query(Video).order_by(Video.created_at.desc()).all()


@router.get("/videos/{video_id}", response_model=VideoDetail)
def get_video(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    chunks = (
        db.query(TranscriptChunk)
        .filter(TranscriptChunk.video_id == video_id)
        .order_by(TranscriptChunk.chunk_index)
        .all()
    )
    return VideoDetail(
        id=video.id,
        title=video.title,
        filename=video.filename,
        duration=video.duration,
        chunk_count=video.chunk_count,
        status=video.status,
        chunks=[
            ChunkOut(
                chunk_index=c.chunk_index,
                text=c.text,
                start_time=c.start_time,
                end_time=c.end_time,
            )
            for c in chunks
        ],
    )


@router.get("/videos/{video_id}/stream")
def stream_video(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    file_path = Path(video.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found on disk")

    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=video.filename,
    )


@router.get("/videos/{video_id}/thumbnail")
def get_thumbnail(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    thumb_path = Path(settings.video_dir) / f"{video_id}_thumb.jpg"

    # Generate thumbnail on demand if it doesn't exist
    if not thumb_path.exists():
        video_path = Path(video.file_path)
        if not video_path.exists():
            raise HTTPException(status_code=404, detail="Video file not found")
        try:
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-ss", "5",
                    "-i", str(video_path),
                    "-frames:v", "1",
                    "-vf", "scale=320:-1",
                    str(thumb_path),
                ],
                capture_output=True,
                timeout=30,
                check=True,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            raise HTTPException(status_code=500, detail="Thumbnail generation failed")

    return FileResponse(path=str(thumb_path), media_type="image/jpeg")
