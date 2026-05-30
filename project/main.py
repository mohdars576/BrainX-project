"""
main.py - BrainX FastAPI Server (FAST VERSION)
===============================================
Speed optimizations:
1. Async endpoints — handles multiple requests simultaneously
2. Response timeout set to 30s (frontend should match this)
3. Groq call happens in thread pool — doesn't block event loop
4. Keepalive connections to Groq API (requests.Session)
"""

from __future__ import annotations
import os
from contextlib import asynccontextmanager
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from orchestrator import Orchestrator

orchestrator: Orchestrator | None = None
executor = ThreadPoolExecutor(max_workers=4)  # Handle 4 concurrent chats


@asynccontextmanager
async def lifespan(app: FastAPI):
    global orchestrator
    groq_key     = os.getenv("GROQ_API_KEY")
    orchestrator = Orchestrator(groq_api_key=groq_key)
    print("[Server] BrainX is ready.")
    yield
    executor.shutdown(wait=False)
    print("[Server] Shutting down.")


app = FastAPI(
    title="BrainX API",
    description="Self-learning AI — Groq teaches, BrainX learns, gets smarter every chat.",
    version="2.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schemas ───────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message:    str        = Field(..., min_length=1, max_length=4000)
    session_id: str | None = None

class ChatResponse(BaseModel):
    reply:      str
    source:     str
    session_id: str
    learning:   bool
    quality:    float
    mode:       str
    progress:   str

class FeedbackRequest(BaseModel):
    session_id: str
    user_msg:   str
    ai_reply:   str
    rating:     int = Field(..., ge=-1, le=1)

class TeachRequest(BaseModel):
    question: str
    answer:   str

class TeachResponse(BaseModel):
    status:      str
    pairs_total: int
    progress:    str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Chat with BrainX. Fast response — saving and training run in background."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="BrainX not initialized.")

    import asyncio
    loop   = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        executor,
        lambda: orchestrator.chat(req.message, req.session_id)
    )

    return ChatResponse(
        reply=result["reply"],
        source=result["source"],
        session_id=result["session_id"],
        learning=result["learning"],
        quality=result["quality"],
        mode=result.get("mode", "LEARNING MODE"),
        progress=result.get("progress", ""),
    )


@app.post("/feedback")
async def feedback(req: FeedbackRequest):
    """Rate an answer. Runs in background — instant response."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="BrainX not initialized.")
    orchestrator.record_feedback(
        req.session_id, req.user_msg, req.ai_reply, req.rating
    )
    return {
        "status":  "Saved.",
        "message": "👍 BrainX will learn from this." if req.rating == 1
                   else "👎 BrainX will avoid this pattern."
    }


@app.post("/teach", response_model=TeachResponse)
async def teach(req: TeachRequest):
    """Manually inject a Q&A pair into BrainX's knowledge."""
    if not orchestrator or not orchestrator.teacher:
        raise HTTPException(status_code=503, detail="Groq teacher not available.")

    import asyncio
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(
        executor,
        lambda: orchestrator.teacher.learn_from_pair(
            req.question, req.answer, source="manual", rating=1
        )
    )

    stats     = orchestrator.teacher.get_stats()
    total     = stats["total_pairs"]
    remaining = max(0, 1000 - total)

    return TeachResponse(
        status=f"Learned: '{req.question[:60]}'",
        pairs_total=total,
        progress=f"{total}/1000 — {remaining} more to unlock BrainX brain"
                 if total < 1000 else "BrainX brain fully unlocked ✓",
    )


@app.get("/progress")
async def progress():
    """How close is BrainX to graduating from learning mode?"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="BrainX not initialized.")

    stats     = orchestrator.get_stats()
    pairs     = stats.get("pair_count", 0)
    needed    = stats.get("pairs_needed", 1000)
    remaining = stats.get("pairs_remaining", needed)
    percent   = stats.get("progress_pct", 0)
    mode      = stats.get("mode", "LEARNING MODE")
    ready     = stats.get("brainx_ready", False)

    return {
        "mode":             mode,
        "pairs_collected":  pairs,
        "pairs_needed":     needed,
        "pairs_remaining":  remaining,
        "percent_complete": f"{percent}%",
        "brainx_ready":     ready,
        "message": (
            "🎓 BrainX graduated! Answering independently."
            if ready else
            f"📚 Learning... {pairs}/{needed} ({percent}%). "
            f"Need {remaining} more pairs. "
            f"Run: python train.py --mode collect --questions {remaining}"
        )
    }


@app.get("/stats")
async def stats():
    """Full BrainX statistics."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="BrainX not initialized.")
    return orchestrator.get_stats()


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.1.0"}


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    print(f"[Server] Starting on port {port}...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=False,
        workers=1,           # Single worker (model in memory)
        timeout_keep_alive=30,
    )
