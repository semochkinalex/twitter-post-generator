from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.ai_service import analyze_posts
from app.config import settings
from app.models import AnalyzeRequest, AnalyzeResponse, StatusResponse
from app.telegram_service import fetch_recent_posts, resolve_channels

_root = Path(__file__).resolve().parents[2]

app = FastAPI(title="Telegram Post Analyzer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/status", response_model=StatusResponse)
def status():
    tg = bool(
        settings.telegram_api_id
        and settings.telegram_api_hash
        and settings.telegram_session_string
    )
    oa = bool(settings.openai_api_key)
    has_defaults = len(resolve_channels([])) > 0
    hint = None
    if not tg:
        hint = "Configure Telegram API credentials and session string. See README."
    elif not oa:
        hint = "Add OPENAI_API_KEY to enable AI analysis."
    return StatusResponse(
        telegram_configured=tg,
        openai_configured=oa,
        has_default_channels=has_defaults,
        hint=hint,
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(body: AnalyzeRequest):
    channels = resolve_channels(body.channels)
    if not channels:
        return AnalyzeResponse(posts=[], error="No channels provided.")

    raw, fetch_err = await fetch_recent_posts(channels, body.posts_per_channel)
    if fetch_err and not raw:
        return AnalyzeResponse(posts=[], error=fetch_err)

    analyzed, ai_err = analyze_posts(raw, body.author_context)
    if ai_err and not analyzed:
        return AnalyzeResponse(posts=[], error=fetch_err or ai_err)

    analyzed.sort(key=lambda r: r.date_iso, reverse=True)
    err = fetch_err or ai_err
    return AnalyzeResponse(posts=analyzed, error=err)


_frontend_dist = _root / "frontend" / "dist"
if _frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(_frontend_dist), html=True), name="static")
