// ── Search ────────────────────────────────────────────────────────────────────
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');
let searchTimer;

if (searchInput) {
  searchInput.addEventListener('input', () => {
    clearTimeout(searchTimer);
    const q = searchInput.value.trim();
    if (q.length < 2) { searchResults.classList.remove('open'); return; }
    searchTimer = setTimeout(() => fetchSearch(q), 250);
  });

  document.addEventListener('click', e => {
    if (!document.getElementById('searchWrap').contains(e.target)) {
      searchResults.classList.remove('open');
    }
  });
}

async function fetchSearch(q) {
  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    renderSearch(data);
  } catch (e) {}
}

function renderSearch(results) {
  if (!results.length) { searchResults.classList.remove('open'); return; }
  searchResults.innerHTML = results.map(r => `
    <div class="search-result-item">
      <div>
        <div style="font-weight:600;font-size:.875rem;">${r.name}</div>
        <div class="result-type">${r.type} &bull; ${r.sport}</div>
      </div>
    </div>
  `).join('');
  searchResults.classList.add('open');
}

// ── Hamburger ─────────────────────────────────────────────────────────────────
const hamburger = document.getElementById('hamburger');
const nav = document.getElementById('nav');
if (hamburger && nav) {
  hamburger.addEventListener('click', () => nav.classList.toggle('open'));
}

// ── Live Score Updates ────────────────────────────────────────────────────────
async function refreshLiveScores() {
  try {
    const res = await fetch('/api/scores');
    const games = await res.json();
    games.forEach(g => {
      const awayEl = document.querySelector(`[data-id="${g.id}-away"]`);
      const homeEl = document.querySelector(`[data-id="${g.id}-home"]`);
      if (awayEl && awayEl.textContent != g.away_score) {
        awayEl.textContent = g.away_score;
        flash(awayEl);
      }
      if (homeEl && homeEl.textContent != g.home_score) {
        homeEl.textContent = g.home_score;
        flash(homeEl);
      }
    });
  } catch (e) {}
}

function flash(el) {
  el.style.transition = 'none';
  el.style.color = '#f59e0b';
  setTimeout(() => { el.style.transition = 'color .8s'; el.style.color = ''; }, 100);
}

setInterval(refreshLiveScores, 10000);

// ── Duplicate ticker for seamless loop ────────────────────────────────────────
const ticker = document.getElementById('ticker');
if (ticker) {
  ticker.innerHTML += ticker.innerHTML;
}
