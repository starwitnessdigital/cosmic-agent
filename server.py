"""FastAPI server — Cosmic Agent consumer product.

Serves the web interface and exposes a REST API for the chat agent,
session management, and daily horoscope content pipeline.

Run:
    uvicorn server:app --reload          # development
    python server.py                     # production (PORT env var)
"""

import os
from pathlib import Path
from typing import Optional

import anyio
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from claude_agent_sdk import AssistantMessage, ClaudeSDKClient, TextBlock

from cosmic_agent.agent import create_agent_options
from cosmic_agent.daily import generate_daily_content
from cosmic_agent.sessions import SessionStore

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

WEB_DIR = Path(__file__).parent / "web"
PAYMENT_LINK = os.environ.get("PAYMENT_LINK", "https://buy.stripe.com/your_link_here")

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="Cosmic Agent", version="1.0.0")
sessions = SessionStore()

# Serve static assets under /static (CSS, JS, images if added later)
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


@app.get("/health")
async def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------


@app.get("/")
async def landing_page():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/chat")
async def chat_page():
    return FileResponse(WEB_DIR / "chat.html")


# ---------------------------------------------------------------------------
# Agent helper
# ---------------------------------------------------------------------------


async def run_agent(message: str, context: str = "") -> str:
    """Run Celeste and return her plain-text reply."""
    full_message = f"{context}\n\nNew message: {message}" if context else message
    options = create_agent_options()
    parts: list[str] = []
    async with ClaudeSDKClient(options=options) as client:
        await client.query(full_message)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        parts.append(block.text)
    return "".join(parts).strip()


# ---------------------------------------------------------------------------
# Chat API
# ---------------------------------------------------------------------------


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Send a message to Celeste and get her reply. Pass session_id to maintain history."""
    session = sessions.get_or_create(req.session_id)
    context = session.to_context()

    try:
        reply = await run_agent(req.message, context)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}") from exc

    session.add("user", req.message)
    session.add("assistant", reply)

    return ChatResponse(reply=reply, session_id=session.session_id)


# ---------------------------------------------------------------------------
# Session API
# ---------------------------------------------------------------------------


@app.post("/api/sessions")
async def create_session():
    """Create a new conversation session. Returns session_id."""
    session = sessions.create()
    return {"session_id": session.session_id, "created_at": session.created_at}


@app.get("/api/sessions/{session_id}/history")
async def get_history(session_id: str):
    """Return the full message history for a session."""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "session_id": session_id,
        "created_at": session.created_at,
        "messages": [{"role": m.role, "content": m.content} for m in session.messages],
    }


@app.delete("/api/sessions/{session_id}")
async def clear_session(session_id: str):
    """Clear message history for a session (keeps session alive)."""
    sessions.clear(session_id)
    return {"status": "cleared", "session_id": session_id}


# ---------------------------------------------------------------------------
# Daily content API
# ---------------------------------------------------------------------------


@app.get("/api/daily-content")
async def daily_content(date: Optional[str] = None):
    """Generate horoscope blurbs for all 12 zodiac signs.

    Query params:
        date: YYYY-MM-DD (defaults to today)

    Returns JSON with sign → blurb mapping, suitable for email/SMS/push delivery.
    """
    try:
        content = await generate_daily_content(date)
        return content
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# Config API (for frontend)
# ---------------------------------------------------------------------------


@app.get("/api/config")
async def config():
    """Return public runtime config for the frontend."""
    return {"payment_link": PAYMENT_LINK}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
