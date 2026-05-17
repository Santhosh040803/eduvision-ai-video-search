# AI Video Search — POC

Semantic search and AI Q&A across educational video content. Built with FastAPI, React, ChromaDB, OpenAI Whisper, and sentence-transformers.

---

## Quick Start (Docker)

### 1. Prerequisites

- Docker Desktop 4.x+ with Compose V2
- ~4 GB free disk space (models are downloaded on first build)
- Optional: OpenAI API key for AI Q&A feature

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set OPENAI_API_KEY if you want the Ask AI feature
```

### 3. Start all services

```bash
docker compose up --build
```

| Service    | URL                        |
|------------|----------------------------|
| Frontend   | http://localhost:3000       |
| Backend API| http://localhost:8000       |
| API Docs   | http://localhost:8000/docs  |
| ChromaDB   | http://localhost:8001       |

---

## Ingesting Videos

Drop your `.mp4` files into the `videos/` folder, then run:

```bash
# Ingest entire videos/ directory
docker compose --profile ingest run --rm ingestion \
  --input-dir /videos --whisper-model base

# Ingest a single video with a custom title
docker compose --profile ingest run --rm ingestion \
  --input /videos/lecture01.mp4 --title "Lecture 1: Introduction to ML"

# Check indexing status
docker compose --profile ingest run --rm ingestion --status
```

### Whisper model options

| Model  | Size   | Speed (1hr video) | Quality |
|--------|--------|-------------------|---------|
| tiny   | 39 MB  | ~5 min            | Low     |
| base   | 74 MB  | ~10 min           | Good    |
| small  | 244 MB | ~20 min           | Better  |
| medium | 769 MB | ~45 min           | High    |

---

## Optional: Local LLM (no OpenAI key)

```bash
# Start Ollama alongside main services
docker compose --profile local-llm up -d ollama

# Pull the model (one-time)
docker exec videosearch-ollama ollama pull llama3.2:3b

# Update .env
# LLM_PROVIDER=ollama
```

---

## API Reference

### `GET /api/search`
| Param  | Type   | Default    | Description                           |
|--------|--------|------------|---------------------------------------|
| `q`    | string | required   | Search query                          |
| `mode` | string | `semantic` | `semantic` / `keyword` / `hybrid`     |
| `limit`| int    | `10`       | Max results (1–50)                    |

### `POST /api/ask`
```json
{ "question": "What is backpropagation?", "limit": 5 }
```

### `GET /api/videos` — List all indexed videos
### `GET /api/videos/{id}` — Video detail + full transcript
### `GET /api/videos/{id}/stream` — Streaming video endpoint
### `GET /api/videos/{id}/thumbnail` — Auto-generated thumbnail

Full interactive docs: http://localhost:8000/docs

---

## Architecture

```
React Frontend  →  FastAPI Backend  →  ChromaDB (vector search)
                                   →  PostgreSQL (metadata)
                                   →  OpenAI / Ollama (AI Q&A)

Ingestion:  Video → FFmpeg → Whisper → Chunker → Embeddings → Store
```

---

## Development (without Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev   # → http://localhost:5173

# Ingestion (run locally against docker DBs)
cd ingestion
pip install -r requirements.txt
python ingest.py --input /path/to/video.mp4
```

---

## Demo Scenarios

1. **Keyword search** — `"gradient descent"` → exact phrase in transcript
2. **Semantic search** — `"how machines learn from examples"` → finds supervised learning content
3. **Hybrid search** — best of both worlds
4. **Ask AI** — `"What is the difference between CNN and RNN?"` → synthesized answer with source citations + clickable timestamps
