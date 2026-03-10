# SOP: Scheduler

## Purpose
Run the article aggregator automatically every 24 hours so the dashboard always shows fresh content without manual intervention.

## Implementation
- Library: `APScheduler` (BackgroundScheduler)
- Job: `run_aggregator()` from `tools/aggregator.py`
- Interval: Every 24 hours
- Start: On FastAPI server startup via `lifespan` context manager
- Stop: On FastAPI server shutdown

## Code Pattern
```python
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run once immediately on startup
    run_aggregator()
    # Schedule every 24hrs
    scheduler.add_job(run_aggregator, 'interval', hours=24, id='aggregator')
    scheduler.start()
    yield
    scheduler.shutdown()
```

## Behavior
- On server start: runs aggregator immediately (populates .tmp/articles.json)
- Every 24hrs: runs aggregator again (merges new articles, deduplicates)
- Manual trigger: `POST /api/refresh` calls `run_aggregator()` synchronously

## Error Handling
- If aggregator raises during scheduled run: log error, do not crash the server
- APScheduler captures and logs job exceptions by default
- Next scheduled run will still execute normally

## Edge Cases
- First run on empty `.tmp/`: aggregator creates `articles.json` from scratch
- Network unavailable during scheduled run: log error, articles.json unchanged
- Clock drift: APScheduler handles this internally
