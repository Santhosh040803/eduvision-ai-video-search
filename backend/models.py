import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    filename = Column(String(500), nullable=False, unique=True)
    duration = Column(Float, nullable=True)          # seconds
    file_path = Column(String(1000), nullable=False)
    status = Column(String(50), default="indexed")   # indexed | processing | failed
    created_at = Column(DateTime, default=datetime.utcnow)
    chunk_count = Column(Integer, default=0)

    chunks = relationship("TranscriptChunk", back_populates="video", cascade="all, delete-orphan")


class TranscriptChunk(Base):
    __tablename__ = "transcript_chunks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id = Column(String, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    start_time = Column(Float, nullable=False)       # seconds
    end_time = Column(Float, nullable=False)         # seconds

    video = relationship("Video", back_populates="chunks")
