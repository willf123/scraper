# Task Plan — AI Newsletter Dashboard

## North Star
A gorgeous, self-refreshing dashboard showing the latest AI newsletter articles from the past 24 hours, with article saving that persists across page refreshes.

## Phases

### ✅ Phase 0: Blueprint Complete
- [x] Discovery questions answered
- [x] Data schema defined in claude.md
- [x] RSS sources identified
- [x] Architecture approved

### 🔄 Phase 1: Project Initialization
- [x] claude.md created
- [ ] task_plan.md, findings.md, progress.md created
- [ ] Architecture SOPs written
- [ ] requirements.txt created
- [ ] .tmp/ and other directories scaffolded

### ⏳ Phase 2: Link — Scrapers
- [ ] tools/scraper_ai_rundown.py built and verified
- [ ] tools/scraper_bens_bites.py built and verified
- [ ] tools/aggregator.py built and verified
- [ ] RSS feeds confirmed live

### ⏳ Phase 3: Architect — Server
- [ ] server.py with all routes
- [ ] tools/scheduler.py integrated
- [ ] API responses tested

### ⏳ Phase 4: Stylize — Dashboard
- [ ] dashboard/styles.css (full design system)
- [ ] dashboard/index.html (layout + components)
- [ ] dashboard/app.js (fetch, filter, save, refresh)

### ⏳ Phase 5: Trigger — Test & Deploy
- [ ] pip install requirements.txt
- [ ] End-to-end test
- [ ] Server running at localhost:8000

## Deferred
- Supabase integration
- Reddit scraper
- Production deployment
