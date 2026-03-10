"""
Aggregator: Merge, deduplicate, and persist articles from all scrapers.
Writes to .tmp/articles.json. Returns articles from last 24hrs.
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dateutil import parser as dp
from tools.scraper_ai_rundown import scrape as scrape_ai_rundown
from tools.scraper_bens_bites import scrape as scrape_bens_bites

logger = logging.getLogger(__name__)

TMP_DIR = Path(__file__).parent.parent / ".tmp"
ARTICLES_FILE = TMP_DIR / "articles.json"
CUTOFF_HOURS = 24


def _load_existing() -> dict:
    if ARTICLES_FILE.exists():
        try:
            with open(ARTICLES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning(f"Could not load existing articles: {e}")
    return {"articles": [], "last_updated": None}


def _save(data: dict) -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    with open(ARTICLES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _filter_recent(articles: list[dict], hours: int = CUTOFF_HOURS) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    recent = []
    for a in articles:
        try:
            pub = dp.parse(a["published_at"])
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            if pub >= cutoff:
                recent.append(a)
        except Exception:
            pass
    return recent


def run_aggregator() -> dict:
    """
    Run all scrapers, merge with existing articles, deduplicate, persist,
    and return summary stats.
    """
    logger.info("Aggregator: starting run")

    # Load existing
    existing = _load_existing()
    existing_map: dict[str, dict] = {a["id"]: a for a in existing.get("articles", [])}

    # Scrape all sources
    new_articles = []
    scrapers = [
        ("The AI Rundown", scrape_ai_rundown),
        ("Ben's Bites", scrape_bens_bites),
    ]

    for name, scrape_fn in scrapers:
        try:
            results = scrape_fn(cutoff_hours=48)  # fetch 48hrs to ensure we catch everything
            new_articles.extend(results)
            logger.info(f"  {name}: {len(results)} articles fetched")
        except Exception as e:
            logger.error(f"  {name}: scraper failed — {e}")

    # Merge: new articles override existing with same id (fresher scraped_at)
    for article in new_articles:
        existing_map[article["id"]] = article

    all_articles = list(existing_map.values())

    # Sort by published_at descending
    all_articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)

    # Keep only last 30 days to prevent unbounded growth
    cutoff_30d = datetime.now(timezone.utc) - timedelta(days=30)
    pruned = []
    for a in all_articles:
        try:
            pub = dp.parse(a["published_at"])
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            if pub >= cutoff_30d:
                pruned.append(a)
        except Exception:
            pruned.append(a)  # keep if unparseable
    all_articles = pruned

    now_str = datetime.now(timezone.utc).isoformat()
    data = {"articles": all_articles, "last_updated": now_str}
    _save(data)

    # Return stats
    recent = _filter_recent(all_articles)
    existing_ids_before = {a["id"] for a in existing.get("articles", [])}
    truly_new = [a for a in new_articles if a["id"] not in existing_ids_before]

    logger.info(f"Aggregator: done. Total={len(all_articles)}, Recent24h={len(recent)}, New={len(truly_new)}")

    return {
        "status": "ok",
        "new_articles": len(truly_new),
        "total_recent": len(recent),
        "last_updated": now_str,
    }


def get_recent_articles(hours: int = CUTOFF_HOURS) -> list[dict]:
    """Return articles from the last `hours` hours from the persisted store."""
    data = _load_existing()
    return _filter_recent(data.get("articles", []), hours=hours)


def get_last_updated() -> str | None:
    data = _load_existing()
    return data.get("last_updated")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    stats = run_aggregator()
    print(f"\nResult: {stats}")
    recent = get_recent_articles()
    print(f"\nRecent articles ({len(recent)}):")
    for a in recent:
        print(f"  [{a['source']:12}] {a['title'][:70]}")
