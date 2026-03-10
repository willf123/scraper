# SOP: Dashboard

## Purpose
Serve a beautiful interactive single-page dashboard displaying scraped AI newsletter articles.

## Server Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Serve `dashboard/index.html` |
| GET | `/api/articles` | Returns articles from last 24hrs |
| GET | `/api/saved` | Returns list of saved article IDs |
| POST | `/api/saved/{id}` | Add article to saved list |
| DELETE | `/api/saved/{id}` | Remove article from saved list |
| POST | `/api/refresh` | Trigger manual aggregator run |

## API Response Shapes

### GET /api/articles
```json
{
  "articles": [ ...Article ],
  "last_updated": "ISO datetime",
  "total": 12
}
```

### GET /api/saved
```json
{
  "saved_ids": ["abc12345", "def67890"]
}
```

### POST /api/refresh
```json
{
  "status": "ok",
  "new_articles": 5,
  "last_updated": "ISO datetime"
}
```

## Frontend Behavior

### On Load
1. `GET /api/articles` → populate article cards
2. `GET /api/saved` → mark saved articles with filled heart

### Filter Sidebar
- "All" → show all last-24hr articles
- "Ben's Bites" → filter `source === "bens_bites"`
- "AI Rundown" → filter `source === "ai_rundown"`
- "Saved" → show only articles whose ID is in saved_ids

### Save/Unsave
1. Click heart on card
2. If unsaved: `POST /api/saved/{id}` → heart fills, saved count +1
3. If saved: `DELETE /api/saved/{id}` → heart empties, saved count -1

### Refresh
1. Click refresh button → spinner animates
2. `POST /api/refresh` → on response, re-fetch articles and re-render
3. Show toast: "X new articles found" or "No new articles"

### Empty State
If filtered list is empty:
- Show centered illustration + message
- "No new articles in the last 24 hours" for All/source filters
- "No saved articles yet" for Saved filter

## Design System
- See `dashboard/styles.css` for full token definitions
- Colors: `--bg-primary: #0a0a0f`, `--accent: #6366f1`, `--accent-2: #06b6d4`
- Cards: glassmorphism with `backdrop-filter: blur(12px)`
- Font: Inter (Google Fonts)
- Animations: staggered fade-up on card load, spin on refresh
