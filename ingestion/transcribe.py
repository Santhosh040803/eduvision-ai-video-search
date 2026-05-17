"""
transcribe.py — Extract audio from a video file and transcribe it using OpenAI Whisper.
Returns a list of segments: {"text": str, "start": float, "end": float}
"""

import subprocess
import tempfile
from pathlib import Path

import whisper


def extract_audio(video_path: str, output_path: str) -> None:
    """Use FFmpeg to extract mono 16kHz WAV audio from a video file."""
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", video_path,
            "-ar", "16000",        # 16 kHz — Whisper requirement
            "-ac", "1",            # mono
            "-f", "wav",
            output_path,
        ],
        capture_output=True,
        check=True,
    )


def transcribe(video_path: str, model_name: str = "base") -> list[dict]:
    """
    Transcribe a video file. Returns a list of dicts:
        [{"text": str, "start": float, "end": float}, ...]
    """
    model = whisper.load_model(model_name)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
        audio_path = tmp.name

    try:
        print(f"  [transcribe] Extracting audio → {audio_path}")
        extract_audio(video_path, audio_path)

        print(f"  [transcribe] Running Whisper ({model_name}) ...")
        result = model.transcribe(
            audio_path,
            verbose=False,
            word_timestamps=False,
        )

        segments = [
            {
                "text": seg["text"].strip(),
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
            }
            for seg in result["segments"]
            if seg["text"].strip()
        ]
        print(f"  [transcribe] {len(segments)} segments produced.")
        return segments
    finally:
        Path(audio_path).unlink(missing_ok=True)
