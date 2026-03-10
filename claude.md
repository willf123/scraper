# Project Constitution — AI Newsletter Dashboard

## Identity
This project scrapes AI newsletters and displays them in a beautiful interactive dashboard.
The system runs every 24 hours, surfaces only fresh content, and allows article saving.

---

## Data Schema

### Article Object
```json
{
  "id": "sha256(url) — 8-char hex prefix",
  "title": "string",
  "summary": "string (plain text, max 300 chars)",
  "url": "string (canonical article URL)",
  "source": "bens_bites | ai_rundown",
  "published_at": "ISO 8601 datetime string (UTC)",
  "scraped_at": "ISO 8601 datetime string (UTC)",
  "image_url": "string | null",
  "tags": ["string"]
}
```

### .tmp/articles.json
```json
{
  "articles": [ ...Article ],
  "last_updated": "ISO 8601 datetime"
}
```

### .tmp/saved.json
```json
{
  "saved_ids": ["id", "id", ...]
}
```

---

## Behavioral Rules

1. **24-Hour Filter**: Only surface articles where `published_at >= now - 24hrs`.
2. **Deduplication**: Articles are deduped by `id = sha256(url)[:8]`. Never duplicate.
3. **Preserve History**: `articles.json` accumulates all scraped articles. Never overwrite old ones.
4. **No Keys Required**: Phase 1 uses only public RSS feeds — no API keys needed.
5. **Save Persistence**: Saved article IDs persist in `.tmp/saved.json` across restarts.
6. **Empty State**: If no articles in last 24hrs, show a graceful empty state — never an error.
7. **Scheduler**: Auto-refresh runs every 24hrs via APScheduler. Manual refresh available via UI.

---

## RSS Sources

| Source | RSS URL | Platform |
|--------|---------|----------|
| Ben's Bites | `https://bensbites.beehiiv.com/feed` | Beehiiv |
| The AI Rundown | `https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml` | Beehiiv |

---

## Architecture Invariants

- Tools in `tools/` are deterministic and atomic.
- All intermediate files go to `.tmp/`.
- `.env` holds secrets — never hardcode tokens.
- Business logic changes require updating the corresponding `architecture/` SOP before code.
- Server serves dashboard from `dashboard/` directory.

---

## Deferred
- Supabase: Replace `.tmp/` JSON with Supabase tables when ready.
- Reddit: Add r/artificial and r/MachineLearning scrapers.
- Auth: User authentication for multi-user save state.
