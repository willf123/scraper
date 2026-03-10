# SOP: Newsletter Scrapers

## Purpose
Fetch articles from AI newsletter RSS feeds, normalize them into the standard Article schema, and filter to the last 24 hours.

## Inputs
- RSS feed URL (per scraper)
- `cutoff_hours: int = 24`

## Output
```python
List[dict]  # List of Article objects (see claude.md for schema)
```

## Logic

### Step 1: Fetch Feed
```python
import feedparser
feed = feedparser.parse(RSS_URL)
```
- If `feed.bozo` is True and `feed.entries` is empty → raise ScraperError
- If entries present despite bozo flag → proceed (common with Beehiiv feeds)

### Step 2: Parse Each Entry
For each `entry` in `feed.entries`:
1. **URL**: `entry.link`
2. **ID**: `sha256(url)[:8]`
3. **Title**: `entry.title` (strip HTML)
4. **Summary**: `entry.summary` (strip HTML, truncate to 300 chars)
5. **Published At**: Parse `entry.published` with `dateutil.parser.parse()`, convert to UTC ISO string
6. **Image URL**: Check `entry.media_content[0].url` or `entry.enclosures[0].url` → else `None`
7. **Tags**: `[tag.term for tag in entry.tags]` if present, else `[]`
8. **Source**: Hardcoded per scraper (`"bens_bites"` or `"ai_rundown"`)
9. **Scraped At**: `datetime.utcnow().isoformat() + "Z"`

### Step 3: Filter by Age
```python
cutoff = datetime.utcnow() - timedelta(hours=cutoff_hours)
articles = [a for a in articles if parse(a["published_at"]) >= cutoff]
```

## Edge Cases
- **Missing published date**: Skip the entry (log warning)
- **Future-dated articles**: Include (newsletter may pre-schedule)
- **HTML in summary**: Strip with `re.sub(r'<[^>]+>', '', text)`
- **Empty feed**: Return `[]` — do not raise

## Error Handling
- Network timeout → raise `ScraperError("timeout: {source}")`
- HTTP 4xx/5xx → raise `ScraperError("http_{status}: {source}")`
- Malformed XML that prevents any parsing → raise `ScraperError("parse_error: {source}")`

## Known Constraints
- Beehiiv RSS feeds are generally well-formed
- Rate limit: 1 fetch per 24hrs is well within acceptable use
- No authentication required for public RSS feeds
