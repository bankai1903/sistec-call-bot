import os
from pathlib import Path
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any, List

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.config import DOMAINS, DEFAULT_VOICE, GEMINI_API_KEY
from backend.router import route_query
from backend.retriever import multi_domain_retrieve
from backend.voice_generator import (
    generate_voice_response,
    get_voice_greeting,
    get_voice_fallback,
    check_fast_intent
)
from backend.tts_engine import text_to_speech_base64
from backend.ingestion import get_or_create_collection

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Pre-warm collections
        total_chunks = sum(get_or_create_collection(d).count() for d in DOMAINS)
        print(f"INFO: Call Bot Ready. ChromaDB connected with {total_chunks} chunks.")
    except Exception as e:
        print(f"WARNING: ChromaDB check notice: {e}")
    yield

app = FastAPI(
    title="SISTec AI Call Bot API",
    description="Ultra-Low Latency Voice Receptionist Gateway",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(content=b"", media_type="image/x-icon")

class VoiceChatRequest(BaseModel):
    query: str
    voice: Optional[str] = None
    use_edge_tts: Optional[bool] = False

class VoiceChatResponse(BaseModel):
    text: str
    audio_base64: Optional[str] = None
    domain: str
    confidence: float
    citations: List[Dict[str, Any]]

@app.get("/api/health")
async def health_check():
    return {
        "status": "online",
        "service": "SISTec AI Ultra-Fast Voice Receptionist",
        "gemini_configured": bool(GEMINI_API_KEY)
    }

@app.get("/api/voice/greeting")
async def get_call_greeting(use_edge_tts: bool = False):
    greeting_text = get_voice_greeting()
    audio_b64 = None
    if use_edge_tts:
        audio_b64 = await text_to_speech_base64(greeting_text, DEFAULT_VOICE)
    return {
        "text": greeting_text,
        "audio_base64": audio_b64,
        "domain": "greeting"
    }

@app.post("/api/voice/chat")
async def voice_chat_endpoint(req: VoiceChatRequest):
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    # 1. Instant Fast-Intent Cache (< 0.2ms latency!)
    fast_ans = check_fast_intent(query)
    if fast_ans:
        audio_b64 = await text_to_speech_base64(fast_ans, DEFAULT_VOICE) if req.use_edge_tts else None
        return VoiceChatResponse(
            text=fast_ans,
            audio_base64=audio_b64,
            domain="fast_intent",
            confidence=0.99,
            citations=[]
        )

    # 2. Fast Intent Routing (< 1ms)
    routing = route_query(query)

    # 2. Greeting
    if routing.get("is_greeting"):
        greeting_text = get_voice_greeting()
        audio_b64 = await text_to_speech_base64(greeting_text, DEFAULT_VOICE) if req.use_edge_tts else None
        return VoiceChatResponse(
            text=greeting_text,
            audio_base64=audio_b64,
            domain="greeting",
            confidence=0.95,
            citations=[]
        )

    # 3. Out of Scope
    if not routing.get("is_college_related"):
        fallback_text = get_voice_fallback("out_of_scope")
        audio_b64 = await text_to_speech_base64(fallback_text, DEFAULT_VOICE) if req.use_edge_tts else None
        return VoiceChatResponse(
            text=fallback_text,
            audio_base64=audio_b64,
            domain="out_of_scope",
            confidence=0.2,
            citations=[]
        )

    # 4. Fast Targeted Multi-Domain Context Retrieval (~200ms)
    target_domains = routing.get("target_domains", ["placements"])
    context, citations = multi_domain_retrieve(query, target_domains, top_per_domain=2)

    # 5. Fast Gemini Voice Synthesis (~600ms)
    if context.strip():
        answer_text = generate_voice_response(query, context)
    else:
        answer_text = get_voice_fallback("not_found")

    # 6. Optional Edge-TTS Audio (if requested)
    audio_b64 = None
    if req.use_edge_tts:
        audio_b64 = await text_to_speech_base64(answer_text, req.voice or DEFAULT_VOICE)

    return VoiceChatResponse(
        text=answer_text,
        audio_base64=audio_b64,
        domain=routing.get("primary_domain", "general"),
        confidence=routing.get("confidence", 0.9),
        citations=citations
    )

# Serve Frontend static directory
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
