# AI Video Search — POC Implementation Plan (1 Week)

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                            │
│                    React + Vite Frontend                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP / REST
┌──────────────────────────▼──────────────────────────────────────┐
│                    FastAPI Backend                               │
│       Search API · Video Streaming · Metadata API               │
└───────┬──────────────────┬──────────────────────────────────────┘
        │                  │
┌───────▼──────┐   ┌───────▼───────┐
│  PostgreSQL  │   │   ChromaDB    │
│  (Metadata)  │   │ (Vector Store)│
└──────────────┘   └───────────────┘

                ── Offline / On-demand ──
┌────────────────────────────────────────┐
│         Ingestion Pipeline             │
│  FFmpeg → Whisper → Chunker → Embed   │
│  → ChromaDB + PostgreSQL               │
└────────────────────────────────────────┘
```

## Tech Stack

| Layer           | Tool / Library                            | Why                                  |
|-----------------|-------------------------------------------|--------------------------------------|
| Frontend        | React 18 + Vite + Tailwind CSS            | Fast dev, modern UI                  |
| Backend         | FastAPI + Uvicorn                         | Async Python, auto docs              |
| Transcription   | openai-whisper (base/small)               | Local, timestamp-aware               |
| Embeddings      | sentence-transformers (all-MiniLM-L6-v2) | Lightweight, high quality            |
| Vector Store    | ChromaDB                                  | Zero-config, Docker-ready            |
| Metadata DB     | PostgreSQL 15                             | Reliable, structured metadata        |
| Video Serving   | FastAPI StreamingResponse                 | Direct byte-range streaming          |
| Containerization| Docker + docker-compose                   | One-command startup                  |
| Audio Extract   | FFmpeg                                    | Industry standard                    |

---

## Day-by-Day Plan

### Day 1 — Infrastructure & Skeleton

**Goal:** All containers running, backend skeleton with health endpoint, DB schema created.

**Tasks:**
- [ ] Create `docker-compose.yml` — services: `backend`, `frontend`, `chromadb`, `postgres`
- [ ] Create `.env` file with all secrets/config
- [ ] FastAPI skeleton (`main.py`, `config.py`, `database.py`, `models.py`)
- [ ] PostgreSQL schema: `videos`, `transcript_chunks` tables
- [ ] ChromaDB collection initialization
- [ ] `GET /health` endpoint verified
- [ ] `docker compose up` — all services green

**Deliverable:** `curl http://localhost:8000/health` returns `{"status": "ok"}`

---

### Day 2 — Ingestion Pipeline

**Goal:** Script ingests a video end-to-end — transcript + embeddings stored.

**Tasks:**
- [ ] `ingestion/transcribe.py` — FFmpeg audio extraction → Whisper transcription with timestamps
- [ ] `ingestion/chunk.py` — sliding window chunker (30-second chunks, 5-second overlap)
- [ ] `ingestion/embed_and_store.py` — sentence-transformers → ChromaDB + PostgreSQL
- [ ] `ingestion/ingest.py` — CLI orchestrator (`--input`, `--input-dir`, `--title`, `--whisper-model`)
- [ ] Test with 2–3 sample videos
- [ ] Batch mode: ingest entire folder in one command

**Script Usage:**
```bash
# Single video
python ingestion/ingest.py --input /videos/lecture1.mp4 --title "Lecture 1: Intro to ML"

# Entire folder (auto-title from filename)
python ingestion/ingest.py --input-dir /videos/ --whisper-model base

# Check status
python ingestion/ingest.py --status
```

**Deliverable:** `SELECT COUNT(*) FROM transcript_chunks;` returns > 0

---

### Day 3 — Search Backend API

**Goal:** Semantic and keyword search returning scored, timestamped results.

**Tasks:**
- [ ] `GET /api/search?q=&mode=semantic|keyword|hybrid&limit=10`
- [ ] Semantic search via ChromaDB cosine similarity
- [ ] Keyword search via PostgreSQL `ILIKE` / `tsvector`
- [ ] Hybrid: merge + re-rank results by score
- [ ] `GET /api/videos` — list all indexed videos
- [ ] `GET /api/videos/{id}` — video detail + full transcript
- [ ] `GET /api/videos/{id}/stream` — byte-range video streaming
- [ ] Unit tests for search logic

**Response Shape:**
```json
{
  "query": "neural networks explained",
  "mode": "semantic",
  "results": [
    {
      "video_id": "uuid",
      "video_title": "Lecture 3: Deep Learning",
      "filename": "lecture3.mp4",
      "chunk_text": "A neural network is a series of algorithms...",
      "start_time": 142.5,
      "end_time": 172.5,
      "score": 0.91,
      "thumbnail_url": "/api/videos/uuid/thumbnail"
    }
  ]
}
```

**Deliverable:** `curl "localhost:8000/api/search?q=neural+networks&mode=semantic"` returns results

---

### Day 4 — Frontend

**Goal:** Functional search UI with video player and timestamp seeking.

**Tasks:**
- [ ] Vite + React app scaffold
- [ ] `SearchBar` component — autocomplete-ready input
- [ ] `SearchResults` component — card grid of results
- [ ] `VideoCard` component — thumbnail, title, matching snippet, timestamp badge
- [ ] `VideoPlayer` component — HTML5 video + auto-seek to timestamp on load
- [ ] API client (`src/services/api.js`) with search, video list, video detail calls
- [ ] Loading states, empty states, error states
- [ ] Responsive layout (desktop + tablet)
- [ ] Nginx config to proxy `/api` to backend

**Deliverable:** UI demo — search "machine learning" → click result → video plays at 2:22

---

### Day 5 — AI Enhancements

**Goal:** Add LLM-powered Q&A and smart features to elevate demo.

**Tasks:**
- [ ] `POST /api/ask` — RAG endpoint: search top-5 chunks → feed to LLM → answer with citations
  - Local: Ollama with `llama3.2:3b` (no API key needed)
  - Cloud: OpenAI `gpt-4o-mini` (configurable via env var)
- [ ] `GET /api/videos/{id}/summary` — LLM summary of full transcript
- [ ] Frontend: "Ask a question" input above search results
- [ ] Answer card showing AI response + source video + timestamp links

**LLM Config (`.env`):**
```env
LLM_PROVIDER=openai       # or "ollama"
OPENAI_API_KEY=sk-...
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=llama3.2:3b
```

**Deliverable:** Ask "What is backpropagation?" → AI answers with transcript citations

---

### Day 6 — Integration Testing & Sample Data

**Goal:** Full pipeline tested with real data; demo-ready.

**Tasks:**
- [ ] Download / prepare 5–10 sample educational videos (YouTube CC-licensed)
- [ ] Run full ingestion pipeline on sample data
- [ ] End-to-end search quality evaluation
- [ ] Fix edge cases (no results, very long videos, special characters)
- [ ] Performance test: search latency < 500ms
- [ ] Thumbnail generation via FFmpeg (`ffmpeg -ss 5 -i video.mp4 -frames:v 1 thumb.jpg`)
- [ ] Polish UI — loading spinners, error messages

**Sample video download script:**
```bash
# Uses yt-dlp (pip install yt-dlp)
yt-dlp --format "bestvideo[ext=mp4]+bestaudio/best[ext=mp4]" \
       --output "videos/%(title)s.%(ext)s" \
       "https://www.youtube.com/watch?v=..."
```

**Deliverable:** Demo with 5+ real videos, search returning relevant timestamped segments

---

### Day 7 — Demo Prep & Packaging

**Goal:** One-command startup, clean demo, stakeholder-ready.

**Tasks:**
- [ ] `docker compose up` starts everything — no manual steps
- [ ] Health checks for all containers
- [ ] Seed script: auto-ingest sample data on first run
- [ ] `README.md` — setup in < 5 minutes
- [ ] Demo script document with 3 key demo scenarios
- [ ] Record a short screen capture (optional)
- [ ] `.env.example` with all required variables documented

**Deliverable:** Hand the repo to anyone → `docker compose up` → working demo

---

## Directory Structure

```
video-search/
├── docker-compose.yml
├── .env.example
├── README.md
├── IMPLEMENTATION_PLAN.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                    # FastAPI app & lifespan
│   ├── config.py                  # Settings from env
│   ├── database.py                # SQLAlchemy engine + session
│   ├── models.py                  # ORM models
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── search.py              # /api/search, /api/ask
│   │   └── videos.py              # /api/videos, /api/videos/{id}/stream
│   └── services/
│       ├── __init__.py
│       ├── embedding_service.py   # sentence-transformers wrapper
│       ├── vector_store.py        # ChromaDB client
│       ├── search_service.py      # Hybrid search logic
│       └── llm_service.py         # OpenAI / Ollama RAG
│
├── ingestion/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── ingest.py                  # CLI entry point
│   ├── transcribe.py              # FFmpeg + Whisper
│   ├── chunk.py                   # Sliding window chunker
│   └── embed_and_store.py         # Embed + write to ChromaDB + Postgres
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── index.css
│       ├── components/
│       │   ├── SearchBar.jsx
│       │   ├── SearchResults.jsx
│       │   ├── VideoCard.jsx
│       │   └── VideoPlayer.jsx
│       └── services/
│           └── api.js
│
└── videos/                        # Mount point for video files
    └── .gitkeep
```

---

## Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Embedding model | `all-MiniLM-L6-v2` (22MB) | Fast (< 10ms/chunk), runs on CPU, strong semantic quality |
| Whisper model | `base` (74MB) default, `small` (244MB) for accuracy | Balance between speed and accuracy for demo |
| Chunk size | 30 seconds / ~150 words | Large enough for context, small enough for precision |
| Chunk overlap | 5 seconds | Prevents missing segments that span boundaries |
| Vector DB | ChromaDB | Easiest setup, good Python SDK, persistent Docker image |
| Video storage | Local Docker volume | Avoids S3/MinIO complexity for POC |
| LLM | Configurable (OpenAI / Ollama) | Works with or without API key |

---

## Demo Scenarios (for Stakeholders)

### Scenario 1: Keyword Discovery
> "Find all videos that cover gradient descent"
→ Search returns 3 videos, each with the exact segment and timestamp

### Scenario 2: Semantic Search (concept, not exact word)
> "how do machines learn from mistakes"
→ Finds segments about backpropagation even without those exact words

### Scenario 3: AI Q&A
> "What is the difference between supervised and unsupervised learning?"
→ AI synthesizes an answer from multiple video segments with clickable source citations

---

## Performance Targets (POC)

| Metric | Target |
|--------|--------|
| Search latency (semantic) | < 500ms |
| Ingestion speed | ~10 min / hour of video (Whisper base) |
| Embedding generation | ~200 chunks/sec on CPU |
| Concurrent users supported | 10–20 (POC) |
