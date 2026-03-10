# Findings — AI Newsletter Dashboard

## Newsletter Sources

### Ben's Bites
- Platform: Beehiiv
- RSS URL: https://bensbites.beehiiv.com/feed (to verify in Link phase)
- Subscriber base: 100,000+
- Content: Trending AI news, tools, tutorials
- Notes: Also has premium content at bensbites.co — RSS should cover free tier

### The AI Rundown
- Platform: Beehiiv
- RSS URL: https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml (confirmed)
- Subscriber base: 2,000,000+
- Content: Daily AI news, tools, and insights

## Library Decisions

| Library | Version | Purpose | Why |
|---------|---------|---------|-----|
| feedparser | latest | RSS parsing | Battle-tested, handles malformed feeds, great date parsing |
| trafilatura | latest | HTML content extraction fallback | Best accuracy, actively maintained |
| fastapi | latest | Web server | Modern, async, auto-docs |
| uvicorn | latest | ASGI server | Pairs with FastAPI |
| apscheduler | 3.x | Background scheduler | Simple cron-like jobs in Python |
| python-dateutil | latest | Date parsing | Handles timezone-aware datetime robustly |

## Architecture Notes
- Both newsletters are on Beehiiv — RSS feed format will be consistent
- Beehiiv RSS feeds include: title, link, summary/description, pubDate, categories (tags)
- Image extraction: may be in `<media:content>` or `<enclosure>` tags in RSS
- 24hr filter: compare `entry.published_parsed` (UTC struct_time) against `datetime.utcnow() - timedelta(hours=24)`
- ID generation: `hashlib.sha256(url.encode()).hexdigest()[:8]`

## Potential Issues
- Ben's Bites RSS URL may differ — alternative: `https://www.bensbites.co/feed`
- Newsletter summaries may contain HTML — strip with `html.parser` or `trafilatura`
- Beehiiv may rate-limit aggressive scrapers — but single RSS fetch per 24hrs is fine
