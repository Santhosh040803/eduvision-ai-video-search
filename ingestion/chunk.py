"""
chunk.py — Convert Whisper segments into fixed-length text chunks with timestamps.

Strategy: sliding window over segments — each chunk covers ~CHUNK_DURATION seconds,
advancing by (CHUNK_DURATION - OVERLAP) seconds each step.
"""

CHUNK_DURATION = 30.0   # seconds of content per chunk
OVERLAP = 5.0           # seconds of overlap between consecutive chunks


def chunk_segments(segments: list[dict]) -> list[dict]:
    """
    Takes a flat list of Whisper segments and groups them into chunks.
    Each chunk: {"text": str, "start_time": float, "end_time": float, "chunk_index": int}
    """
    if not segments:
        return []

    chunks: list[dict] = []
    chunk_index = 0
    start_cursor = segments[0]["start"]

    while True:
        end_cursor = start_cursor + CHUNK_DURATION

        # Collect all segments that overlap with [start_cursor, end_cursor]
        chunk_segs = [
            s for s in segments
            if s["start"] < end_cursor and s["end"] > start_cursor
        ]

        if not chunk_segs:
            break

        text = " ".join(s["text"] for s in chunk_segs).strip()
        chunk_start = chunk_segs[0]["start"]
        chunk_end = chunk_segs[-1]["end"]

        if text:
            chunks.append(
                {
                    "text": text,
                    "start_time": chunk_start,
                    "end_time": chunk_end,
                    "chunk_index": chunk_index,
                }
            )
            chunk_index += 1

        # Advance window
        next_start = start_cursor + (CHUNK_DURATION - OVERLAP)

        # Stop if there are no more segments beyond this point
        if next_start >= segments[-1]["end"]:
            break

        start_cursor = next_start

    return chunks
















# """
# chunk.py — Convert Whisper segments into fixed-length text chunks with timestamps.

# Strategy: sliding window over segments — each chunk covers ~CHUNK_DURATION seconds,
# advancing by (CHUNK_DURATION - OVERLAP) seconds each step.
# """

# CHUNK_DURATION = 30.0   # seconds of content per chunk
# OVERLAP = 5.0           # seconds of overlap between consecutive chunks


# def chunk_segments(segments: list[dict]) -> list[dict]:
#     """
#     Takes a flat list of Whisper segments and groups them into chunks.
#     Each chunk: {"text": str, "start_time": float, "end_time": float, "chunk_index": int}
#     """
#     if not segments:
#         return []

#     chunks: list[dict] = []
#     chunk_index = 0
#     start_cursor = segments[0]["start"]

#     while True:
#         end_cursor = start_cursor + CHUNK_DURATION

#         # Collect all segments that overlap with [start_cursor, end_cursor]
#         chunk_segs = [
#             s for s in segments
#             if s["start"] < end_cursor and s["end"] > start_cursor
#         ]

#         if not chunk_segs:
#             break

#         text = " ".join(s["text"] for s in chunk_segs).strip()
#         chunk_start = chunk_segs[0]["start"]
#         chunk_end = chunk_segs[-1]["end"]

#         if text:
#             chunks.append(
#                 {
#                     "text": text,
#                     "start_time": chunk_start,
#                     "end_time": chunk_end,
#                     "chunk_index": chunk_index,
#                 }
#             )
#             chunk_index += 1

#         # Advance window
#         next_start = start_cursor + (CHUNK_DURATION - OVERLAP)

#         # Stop if there are no more segments beyond this point
#         if next_start >= segments[-1]["end"]:
#             break

#         start_cursor = next_start

#     return chunks
