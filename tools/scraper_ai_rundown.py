"""
Scraper: The AI Rundown
RSS: https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml
Platform: Beehiiv
"""

import re
import hashlib
import logging
from datetime import datetime, timedelta, timezone

import feedparser
from dateutil import parser as dateparser

RSS_URL = "https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml"
SOURCE = "ai_rundown"
SOURCE_LABEL = "The AI Rundown"

logger = logging.getLogger(__name__)


def _strip_html(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"<[^>]+>", "", text).strip()


def _make_id(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()[:8]


def _parse_date(entry) -> datetime | None:
    """Parse entry published date to UTC-aware datetime."""
    try:
        if hasattr(entry, "published"):
            dt = dateparser.parse(entry.published)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
    except Exception:
        pass
    return None


def _extract_image(entry) -> str | None:
    # Try media:content
    if hasattr(entry, "media_content") and entry.media_content:
        for media in entry.media_content:
            if media.get("type", "").startswith("image"):
                return media.get("url")
    # Try enclosures
    if hasattr(entry, "enclosures") and entry.enclosures:
        for enc in entry.enclosures:
            if enc.get("type", "").startswith("image"):
                return enc.get("url") or enc.get("href")
    # Try media:thumbnail
    if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
        return entry.media_thumbnail[0].get("url")
    return None


def scrape(cutoff_hours: int = 24) -> list[dict]:
    """
    Fetch and return articles from The AI Rundown published in the last `cutoff_hours`.
    Returns list of Article dicts. Returns [] on empty feed or all-old articles.
    Raises ScraperError on network/parse failure.
    """
    logger.info(f"[{SOURCE_LABEL}] Fetching RSS: {RSS_URL}")

    feed = feedparser.parse(RSS_URL)

    if feed.bozo and not feed.entries:
        raise ScraperError(f"parse_error: {SOURCE_LABEL} — {feed.bozo_exception}")

    cutoff = datetime.now(timezone.utc) - timedelta(hours=cutoff_hours)
    scraped_at = datetime.now(timezone.utc).isoformat()
    articles = []

    for entry in feed.entries:
        url = getattr(entry, "link", None)
        if not url:
            continue

        published_dt = _parse_date(entry)
        if not published_dt:
            logger.warning(f"[{SOURCE_LABEL}] Skipping entry with no date: {url}")
            continue

        if published_dt < cutoff:
            continue

        title = _strip_html(getattr(entry, "title", ""))
        summary_raw = getattr(entry, "summary", "") or getattr(entry, "description", "")
        summary = _strip_html(summary_raw)[:300]

        tags = []
        if hasattr(entry, "tags"):
            tags = [t.term for t in entry.tags if hasattr(t, "term")]

        articles.append({
            "id": _make_id(url),
            "title": title,
            "summary": summary,
            "url": url,
            "source": SOURCE,
            "published_at": published_dt.isoformat(),
            "scraped_at": scraped_at,
            "image_url": _extract_image(entry),
            "tags": tags,
        })

    logger.info(f"[{SOURCE_LABEL}] Found {len(articles)} articles in last {cutoff_hours}hrs")
    return articles


class ScraperError(Exception):
    pass


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    results = scrape()
    for a in results:
        print(f"  [{a['published_at'][:10]}] {a['title'][:80]}")
    print(f"\nTotal: {len(results)}")
