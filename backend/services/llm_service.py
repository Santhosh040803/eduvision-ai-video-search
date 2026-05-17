# backend/services/llm_service.py

from dataclasses import dataclass
import httpx

from openai import OpenAI
# LLM temporarily disabled
Groq = None
# from groq import Groq

from config import settings

# --------------------------------------------------------
# RAG System Prompt
# --------------------------------------------------------
RAG_SYSTEM_PROMPT = """You are a helpful educational assistant.
Answer questions based ONLY on the video transcript excerpts provided.
Be concise and cite which video each piece of information comes from.
If the answer is not found in the provided excerpts, say so clearly.
"""

# --------------------------------------------------------
# Data Classes
# --------------------------------------------------------
@dataclass
class Citation:
    video_title: str
    start_time: float
    video_id: str

@dataclass
class LLMAnswer:
    answer: str
    citations: list[Citation]


# --------------------------------------------------------
# Context Builder
# --------------------------------------------------------
def _build_context(chunks: list[dict]) -> str:
    """Convert video transcript chunks into readable context for LLM."""
    lines = []
    for i, chunk in enumerate(chunks, 1):
        t = int(chunk["start_time"])
        minutes, seconds = divmod(t, 60)
        lines.append(
            f'[{i}] Video: "{chunk["video_title"]}" at {minutes}:{seconds:02d}\n'
            f'{chunk["chunk_text"]}'
        )
    return "\n\n".join(lines)


# --------------------------------------------------------
# GROQ LLM
# --------------------------------------------------------
def ask_groq(question: str, chunks: list[dict]) -> LLMAnswer:
    """Call Groq API using official Groq Python SDK."""

    try:
        client = Groq(api_key=settings.groq_api_key)
    except Exception as e:
        raise RuntimeError(f"Groq initialization failed: {e}")

    messages = [
        {"role": "system", "content": RAG_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"{_build_context(chunks)}\n\nQuestion: {question}"
        },
    ]

    try:
        response = client.chat.completions.create(
            messages=messages,
            model=settings.groq_model,
            temperature=0.2,
            max_tokens=512,
        )
    except Exception as e:
        raise RuntimeError(f"Groq API request failed: {e}")

    # Extract answer
    answer_text = ""
    try:
        answer_text = response.choices[0].message.content or ""
    except Exception:
        answer_text = "Error: Groq returned an unexpected response."

    citations = [
        Citation(
            video_title=c["video_title"],
            start_time=c["start_time"],
            video_id=c["video_id"]
        )
        for c in chunks
    ]

    return LLMAnswer(answer=answer_text.strip(), citations=citations)


# --------------------------------------------------------
# OLLAMA (Local LLM)
# --------------------------------------------------------
def ask_ollama(question: str, chunks: list[dict]) -> LLMAnswer:
    context = _build_context(chunks)
    prompt = f"{RAG_SYSTEM_PROMPT}\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"

    try:
        response = httpx.post(
            f"{settings.ollama_base_url}/api/generate",
            json={"model": settings.ollama_model, "prompt": prompt, "stream": False},
            timeout=120,
        )
        response.raise_for_status()
        answer = response.json().get("response", "")
    except Exception as e:
        raise RuntimeError(f"Ollama failed: {e}")

    citations = [
        Citation(
            video_title=c["video_title"],
            start_time=c["start_time"],
            video_id=c["video_id"]
        )
        for c in chunks
    ]
    return LLMAnswer(answer=answer, citations=citations)


# --------------------------------------------------------
# OPENAI (Default Fallback)
# --------------------------------------------------------
def ask_openai(question: str, chunks: list[dict]) -> LLMAnswer:
    try:
        client = OpenAI(api_key=settings.openai_api_key)
    except Exception as e:
        raise RuntimeError(f"OpenAI initialization failed: {e}")

    context = _build_context(chunks)

    try:
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": RAG_SYSTEM_PROMPT},
                {"role": "user", "content": f"{context}\n\nQuestion: {question}"},
            ],
            temperature=0.2,
            max_tokens=512,
        )
    except Exception as e:
        raise RuntimeError(f"OpenAI API request failed: {e}")

    answer_text = ""
    try:
        answer_text = response.choices[0].message.content or ""
    except Exception:
        answer_text = "Error: OpenAI returned an unexpected response."

    citations = [
        Citation(
            video_title=c["video_title"],
            start_time=c["start_time"],
            video_id=c["video_id"]
        )
        for c in chunks
    ]

    return LLMAnswer(answer=answer_text.strip(), citations=citations)


# --------------------------------------------------------
# Provider Dispatcher
# --------------------------------------------------------
def answer_question(question: str, chunks: list[dict]) -> LLMAnswer:
    provider = settings.llm_provider.lower()

    if provider == "groq":
        return ask_groq(question, chunks)

    if provider == "ollama":
        return ask_ollama(question, chunks)

    # default → OpenAI
    return ask_openai(question, chunks)





def answer_question(question: str, results: list):
    return {
        "answer": "LLM disabled. Only search is active.",
        "sources": results
    }