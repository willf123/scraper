/**
 * AI Signal Dashboard — Frontend Logic
 * Handles: fetch, filter, save/unsave, refresh, toast notifications
 */

// ── State ─────────────────────────────────────────────────────
const state = {
  articles: [],
  savedIds: new Set(),
  activeFilter: 'all',
  loading: false,
};

// ── DOM refs ──────────────────────────────────────────────────
const grid        = document.getElementById('articles-grid');
const refreshBtn  = document.getElementById('refresh-btn');
const refreshIcon = document.getElementById('refresh-icon');
const lastUpdated = document.getElementById('last-updated-text');
const feedTitle   = document.getElementById('feed-title');
const feedSub     = document.getElementById('feed-subtitle');
const statsRow    = document.getElementById('stats-row');
const statTotal   = document.getElementById('stat-total');
const statSources = document.getElementById('stat-sources');
const statSaved   = document.getElementById('stat-saved');
const toastCont   = document.getElementById('toast-container');

// ── Helpers ───────────────────────────────────────────────────

function timeAgo(isoString) {
  if (!isoString) return '';
  const now  = Date.now();
  const then = new Date(isoString).getTime();
  const diff = Math.floor((now - then) / 1000);
  if (diff < 60)      return `${diff}s ago`;
  if (diff < 3600)    return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400)   return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

function formatLastUpdated(isoString) {
  if (!isoString) return 'Never updated';
  const d = new Date(isoString);
  const now = new Date();
  const sameDay = d.toDateString() === now.toDateString();
  if (sameDay) {
    return `Updated today at ${d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
  }
  return `Updated ${d.toLocaleDateString([], { month: 'short', day: 'numeric' })} at ${d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
}

function sourceLabel(source) {
  return source === 'bens_bites' ? "Ben's Bites" : 'The AI Rundown';
}

function showToast(message, type = 'info', icon = null) {
  const icons = { success: '✓', error: '✕', info: '⚡' };
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span class="toast-icon">${icon ?? icons[type]}</span><span>${message}</span>`;
  toastCont.appendChild(t);
  setTimeout(() => {
    t.style.animation = 'toast-out 0.25s ease forwards';
    setTimeout(() => t.remove(), 260);
  }, 3200);
}

// ── Counts ────────────────────────────────────────────────────

function updateCounts() {
  const all   = state.articles.length;
  const bb    = state.articles.filter(a => a.source === 'bens_bites').length;
  const ar    = state.articles.filter(a => a.source === 'ai_rundown').length;
  const saved = state.savedIds.size;

  document.getElementById('count-all').textContent        = all  || '—';
  document.getElementById('count-bens_bites').textContent = bb   || '—';
  document.getElementById('count-ai_rundown').textContent = ar   || '—';
  document.getElementById('count-saved').textContent      = saved || '0';

  statTotal.textContent   = all;
  statSources.textContent = [bb > 0, ar > 0].filter(Boolean).length;
  statSaved.textContent   = saved;
  statsRow.style.display  = all > 0 ? 'flex' : 'none';
}

// ── Render ────────────────────────────────────────────────────

function getFilteredArticles() {
  if (state.activeFilter === 'saved') {
    return state.articles.filter(a => state.savedIds.has(a.id));
  }
  if (state.activeFilter === 'all') {
    return state.articles;
  }
  return state.articles.filter(a => a.source === state.activeFilter);
}

function renderCard(article, index) {
  const isSaved = state.savedIds.has(article.id);
  const delay   = Math.min(index * 55, 500);

  const tagsHtml = (article.tags || []).slice(0, 3).map(
    t => `<span class="tag">${t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}</span>`
  ).join('');

  const summaryText = article.summary
    ? article.summary.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    : '';

  const titleText = (article.title || 'Untitled')
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');

  return `
    <article class="card" style="animation-delay:${delay}ms"
      data-id="${article.id}"
      data-url="${article.url}">

      <div class="card-top">
        <div class="card-meta">
          <span class="source-badge ${article.source}">
            <span class="source-dot"></span>
            ${sourceLabel(article.source)}
          </span>
          <span class="card-time">${timeAgo(article.published_at)}</span>
        </div>
        <button class="save-btn ${isSaved ? 'saved' : ''}"
          data-id="${article.id}"
          title="${isSaved ? 'Remove from saved' : 'Save article'}"
          aria-label="${isSaved ? 'Unsave' : 'Save'}">
          ${isSaved ? '♥' : '♡'}
        </button>
      </div>

      <h2 class="card-title">${titleText}</h2>

      ${summaryText ? `<p class="card-summary">${summaryText}</p>` : ''}

      <div class="card-footer">
        <div class="card-tags">${tagsHtml}</div>
        <a class="read-link" href="${article.url}" target="_blank" rel="noopener noreferrer"
          onclick="event.stopPropagation()">
          Read
          <svg width="11" height="11" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M2 10L10 2M10 2H4M10 2V8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </a>
      </div>
    </article>
  `;
}

function renderEmpty() {
  const isSearch = state.activeFilter === 'saved';
  return `
    <div class="empty-state">
      <div class="empty-icon">${isSearch ? '♡' : '📭'}</div>
      <div class="empty-title">
        ${isSearch ? 'No saved articles yet' : 'No new articles in the last 24 hours'}
      </div>
      <p class="empty-body">
        ${isSearch
          ? 'Click the heart icon on any article to save it here.'
          : 'Check back later — newsletters usually drop in the morning. Hit Refresh to check now.'}
      </p>
    </div>
  `;
}

function render() {
  const filtered = getFilteredArticles();

  // Update feed header
  const titles = {
    all:        "Today's AI News",
    bens_bites: "Ben's Bites",
    ai_rundown: "The AI Rundown",
    saved:      "Saved Articles",
  };
  const subs = {
    all:        'All sources · Last 24 hours',
    bens_bites: "Ben's Bites · Last 24 hours",
    ai_rundown: 'The AI Rundown · Last 24 hours',
    saved:      `${state.savedIds.size} article${state.savedIds.size !== 1 ? 's' : ''} saved`,
  };

  feedTitle.textContent = titles[state.activeFilter] || "Today's AI News";
  feedSub.textContent   = subs[state.activeFilter]   || '';

  if (filtered.length === 0) {
    grid.innerHTML = renderEmpty();
    return;
  }

  grid.innerHTML = filtered.map((a, i) => renderCard(a, i)).join('');

  // Attach save-button listeners
  grid.querySelectorAll('.save-btn').forEach(btn => {
    btn.addEventListener('click', e => {
      e.stopPropagation();
      toggleSave(btn.dataset.id);
    });
  });

  // Card click → open article
  grid.querySelectorAll('.card').forEach(card => {
    card.addEventListener('click', e => {
      if (e.target.closest('.save-btn') || e.target.closest('.read-link')) return;
      window.open(card.dataset.url, '_blank', 'noopener');
    });
  });
}

// ── Nav filter ────────────────────────────────────────────────

function setFilter(filter) {
  state.activeFilter = filter;

  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.toggle('active', item.dataset.filter === filter);
  });

  // Update saved heart icon
  const savedNav = document.getElementById('nav-saved');
  savedNav.querySelector('.nav-icon').textContent =
    filter === 'saved' ? '♥' : '♡';

  render();
}

document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', () => setFilter(item.dataset.filter));
});

// ── Save / Unsave ─────────────────────────────────────────────

async function toggleSave(id) {
  const isSaved = state.savedIds.has(id);

  // Optimistic update
  if (isSaved) {
    state.savedIds.delete(id);
  } else {
    state.savedIds.add(id);
  }
  updateCounts();
  render();

  try {
    const method  = isSaved ? 'DELETE' : 'POST';
    const res     = await fetch(`/api/saved/${id}`, { method });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data    = await res.json();
    state.savedIds = new Set(data.saved_ids);

    if (!isSaved) {
      showToast('Article saved', 'success', '♥');
    }
    updateCounts();
    render();
  } catch (err) {
    // Revert on error
    if (isSaved) state.savedIds.add(id);
    else state.savedIds.delete(id);
    updateCounts();
    render();
    showToast('Could not save — try again', 'error');
  }
}

// ── Refresh ───────────────────────────────────────────────────

async function doRefresh() {
  if (state.loading) return;
  state.loading = true;
  refreshBtn.classList.add('loading');
  refreshBtn.disabled = true;

  try {
    const res  = await fetch('/api/refresh', { method: 'POST' });
    const data = await res.json();

    await loadArticles();

    const n = data.new_articles || 0;
    if (n > 0) {
      showToast(`${n} new article${n !== 1 ? 's' : ''} found`, 'success', '✦');
    } else {
      showToast('All caught up — no new articles', 'info', '✓');
    }
  } catch (err) {
    showToast('Refresh failed — check your connection', 'error');
  } finally {
    state.loading = false;
    refreshBtn.classList.remove('loading');
    refreshBtn.disabled = false;
  }
}

refreshBtn.addEventListener('click', doRefresh);

// ── Data fetch ────────────────────────────────────────────────

async function loadSaved() {
  try {
    const res  = await fetch('/api/saved');
    const data = await res.json();
    state.savedIds = new Set(data.saved_ids || []);
  } catch {
    state.savedIds = new Set();
  }
}

async function loadArticles() {
  try {
    const res  = await fetch('/api/articles');
    const data = await res.json();

    state.articles = data.articles || [];

    if (data.last_updated) {
      lastUpdated.textContent = formatLastUpdated(data.last_updated);
    } else {
      lastUpdated.textContent = 'Never updated';
    }

    updateCounts();
    render();
  } catch (err) {
    grid.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠</div>
        <div class="empty-title">Could not load articles</div>
        <p class="empty-body">Make sure the server is running and try refreshing.</p>
      </div>`;
    lastUpdated.textContent = 'Connection error';
  }
}

// ── Init ──────────────────────────────────────────────────────

async function init() {
  await Promise.all([loadSaved(), loadArticles()]);
}

init();
