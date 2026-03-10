"""
FastAPI server — AI Newsletter Dashboard
Serves the dashboard and exposes the articles/saved API.
"""

import json
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Ensure project root is on path so `tools` is importable
sys.path.insert(0, str(Path(__file__).parent))

from apscheduler.schedulers.background import BackgroundScheduler
from tools.aggregator import get_last_updated, get_recent_articles, run_aggregator

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

TMP_DIR = Path(__file__).parent / ".tmp"
SAVED_FILE = TMP_DIR / "saved.json"
DASHBOARD_DIR = Path(__file__).parent / "dashboard"

scheduler = BackgroundScheduler()


def _load_saved() -> list[str]:
    if SAVED_FILE.exists():
        try:
            data = json.loads(SAVED_FILE.read_text(encoding="utf-8"))
            return data.get("saved_ids", [])
        except Exception:
            pass
    return []


def _write_saved(ids: list[str]) -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    SAVED_FILE.write_text(
        json.dumps({"saved_ids": ids}, indent=2), encoding="utf-8"
    )


def _run_aggregator_safe():
    try:
        run_aggregator()
    except Exception as e:
        logger.error(f"Scheduled aggregator run failed: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run aggregator once on startup
    logger.info("Startup: running initial aggregator scrape...")
    _run_aggregator_safe()

    # Schedule every 24 hours
    scheduler.add_job(_run_aggregator_safe, "interval", hours=24, id="aggregator")
    scheduler.start()
    logger.info("Scheduler started — next run in 24hrs")

    yield

    scheduler.shutdown()
    logger.info("Scheduler stopped")


app = FastAPI(title="AI Newsletter Dashboard", lifespan=lifespan)

# Serve static files (CSS, JS) from dashboard/
app.mount("/static", StaticFiles(directory=str(DASHBOARD_DIR)), name="static")


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
async def serve_dashboard():
    index = DASHBOARD_DIR / "index.html"
    if not index.exists():
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return FileResponse(str(index))


@app.get("/api/articles")
async def api_articles():
    articles = get_recent_articles(hours=24)
    last_updated = get_last_updated()
    return {
        "articles": articles,
        "last_updated": last_updated,
        "total": len(articles),
    }


@app.get("/api/saved")
async def api_get_saved():
    return {"saved_ids": _load_saved()}


@app.post("/api/saved/{article_id}")
async def api_save_article(article_id: str):
    ids = _load_saved()
    if article_id not in ids:
        ids.append(article_id)
        _write_saved(ids)
    return {"saved_ids": ids}


@app.delete("/api/saved/{article_id}")
async def api_unsave_article(article_id: str):
    ids = _load_saved()
    ids = [i for i in ids if i != article_id]
    _write_saved(ids)
    return {"saved_ids": ids}


@app.post("/api/refresh")
async def api_refresh():
    logger.info("Manual refresh triggered")
    stats = run_aggregator()
    articles = get_recent_articles(hours=24)
    return {
        "status": "ok",
        "new_articles": stats.get("new_articles", 0),
        "total": len(articles),
        "last_updated": stats.get("last_updated"),
    }


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
