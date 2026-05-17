#!/usr/bin/env python3
"""
ingest.py — CLI tool to ingest video files into the AI Video Search system.

Usage
-----
Single video:
    python ingest.py --input /videos/lecture1.mp4 --title "Lecture 1: Intro to ML"

Whole directory (title auto-derived from filename):
    python ingest.py --input-dir /videos/ --whisper-model small

Check how many videos/chunks are indexed:
    python ingest.py --status
"""

import argparse
import os
import re
import subprocess
import uuid
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://videosearch:videosearch123@localhost:5432/videosearch")
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8001"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")


def filename_to_title(filename: str) -> str:
    """Convert a filename like 'lecture_01_intro_to_ml.mp4' to 'Lecture 01 Intro To Ml'."""
    stem = Path(filename).stem
    title = re.sub(r"[_\-]+", " ", stem).title()
    return title


def get_video_duration(file_path: str) -> float | None:
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "quiet",
                "-print_format", "compact=print_section=0:nokey=1:escape=csv",
                "-show_entries", "format=duration",
                file_path,
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return float(result.stdout.strip())
    except Exception:
        return None


def ingest_video(video_path: str, title: str, whisper_model: str) -> None:
    from chunk import chunk_segments
    from embed_and_store import embed_and_store
    from transcribe import transcribe

    video_path = str(Path(video_path).resolve())
    filename = Path(video_path).name
    # # video_id = str(uuid.uuid4())
    # video_id = str(uuid.uuid5(uuid.NAMESPACE_URL, video_path))
    # video_id = str(uuid.uuid4())
    video_id = str(uuid.uuid5(uuid.NAMESPACE_URL, video_path))

    print(f"\n{'='*60}")
    print(f"Ingesting: {filename}")
    print(f"  Title   : {title}")
    print(f"  Model   : {whisper_model}")
    print(f"  Video ID: {video_id}")
    print(f"{'='*60}")

    print("\n[1/3] Transcribing ...")
    segments = transcribe(video_path, model_name=whisper_model)
    if not segments:
        print("  WARNING: No transcript segments produced. Skipping.")
        return

    print(f"\n[2/3] Chunking ({len(segments)} segments) ...")
    chunks = chunk_segments(segments)
    print(f"  {len(chunks)} chunks created.")



    duration = get_video_duration(video_path)

    print("\n[3/3] Embedding & storing ...")
    embed_and_store(
        video_id=video_id,
        title=title,
        filename=filename,
        file_path=video_path,
        duration=duration,
        chunks=chunks,
        database_url=DATABASE_URL,
        chroma_host=CHROMA_HOST,
        chroma_port=CHROMA_PORT,
        embedding_model=EMBEDDING_MODEL,
    )
    print(f"\nDone! '{title}' indexed successfully.\n")


def show_status() -> None:
    from sqlalchemy import create_engine, text

    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.connect() as conn:
        videos = conn.execute(text("SELECT COUNT(*) FROM videos")).scalar()
        chunks = conn.execute(text("SELECT COUNT(*) FROM transcript_chunks")).scalar()
        print(f"\nIndex Status")
        print(f"  Videos  : {videos}")
        print(f"  Chunks  : {chunks}\n")


def main():
    parser = argparse.ArgumentParser(description="Ingest video files for AI search")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--input", metavar="VIDEO_FILE", help="Path to a single video file")
    group.add_argument("--input-dir", metavar="DIR", help="Path to a directory of video files")
    group.add_argument("--status", action="store_true", help="Show indexing status and exit")

    parser.add_argument("--title", help="Title for the video (used with --input only)")
    parser.add_argument(
        "--whisper-model",
        default=WHISPER_MODEL,
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base)",
    )
    parser.add_argument(
        "--extensions",
        default="mp4,mkv,avi,mov,webm",
        help="Comma-separated video extensions to scan (used with --input-dir)",
    )

    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.input:
        video_path = args.input
        if not Path(video_path).exists():
            parser.error(f"File not found: {video_path}")
        title = args.title or filename_to_title(video_path)
        ingest_video(video_path, title, args.whisper_model)

    elif args.input_dir:
        input_dir = Path(args.input_dir)
        if not input_dir.is_dir():
            parser.error(f"Directory not found: {args.input_dir}")

        extensions = {f".{e.strip().lstrip('.')}" for e in args.extensions.split(",")}
        video_files = sorted(
            f for f in input_dir.iterdir()
            if f.suffix.lower() in extensions
        )

        if not video_files:
            print(f"No video files found in {input_dir} with extensions {extensions}")
            return

        print(f"Found {len(video_files)} video(s) to ingest.")
        for vf in video_files:
            title = filename_to_title(vf.name)
            ingest_video(str(vf), title, args.whisper_model)

        print(f"\nAll done! {len(video_files)} video(s) ingested.")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
