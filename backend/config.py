from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Database ──────────────────────────────────────────────────────────
    database_url: str = ""

    # ── Chroma/Vector Store ───────────────────────────────────────────────
    chroma_host: str = "chromadb"
    chroma_port: int = 8000

    # ── Videos ────────────────────────────────────────────────────────────
    video_dir: str = "/videos"

    # ── Embeddings ───────────────────────────────────────────────────────
    embedding_model: str = "all-MiniLM-L6-v2"

    # ── Whisper Model ─────────────────────────────────────────────────────
    whisper_model: str = "base"

    # ── LLM Provider ──────────────────────────────────────────────────────
    # Options: "groq", "openai", "ollama"
    llm_provider: str = "groq"

    # ── OpenAI (fallback only) ─────────────────────────────────────────────
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # ── Ollama (local) ─────────────────────────────────────────────────────
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3.2:3b"

    # ── GROQ AI (OpenAI-compatible Chat API) ───────────────────────────────
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()