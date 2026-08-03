/* =====================================================
   CongTracker — Financial Intelligence Platform Frontend
   Modern Sidebar Layout with Clean Financial Styling
   ===================================================== */

const API = '';
let currentPage = 1;
let currentChamber = 'all';
let charts = {};

/* ── Utility Functions ─────────────────────────────── */
function debounce(fn, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}

function fmtCurrency(num) {
  if (!num && num !== 0) return '—';
  if (num >= 1_000_000_000_000) return '$' + (num / 1_000_000_000_000).toFixed(1) + 'T';
  if (num >= 1_000_000_000) return '$' + (num / 1_000_000_000).toFixed(1) + 'B';
  if (num >= 1_000_000)     return '$' + (num / 1_000_000).toFixed(1) + 'M';
  if (num >= 1_000)         return '$' + (num / 1_000).toFixed(0) + 'K';
  return '$' + num.toLocaleString();
}

function fmtNum(num) {
  if (!num && num !== 0) return '0';
  return num.toLocaleString();
}

function fmtDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function tradeTypeClass(type) {
  if (!type) return '';
  const t = type.toLowerCase();
  if (t.includes('purchase')) return 'purchase';
  if (t.includes('sale'))     return 'sale';
  if (t.includes('exchange')) return 'exchange';
  return '';
}

function partyTag(party) {
  const cls = ['D','R','I'].includes(party) ? party : 'unknown';
  const label = party === 'D' ? 'Democrat' : party === 'R' ? 'Republican' : party === 'I' ? 'Independent' : 'Member';
  return `<span class="party-tag ${cls}">${label}</span>`;
}

function avatarInitials(name) {
  if (!name) return '?';
  const parts = name.trim().split(' ');
  return (parts[0][0] + (parts.length > 1 ? parts[parts.length - 1][0] : '')).toUpperCase();
}

function suspicionBadge(score) {
  if (!score && score !== 0) return '';
  if (score >= 50) return `<span class="suspicion-badge high" title="Score: ${score}/100">SCORE ${score}</span>`;
  if (score >= 30) return `<span class="suspicion-badge medium" title="Score: ${score}/100">SCORE ${score}</span>`;
  if (score >= 10) return `<span class="suspicion-badge low" title="Score: ${score}/100">SCORE ${score}</span>`;
  return '';
}

/* ── Toast Notifications ───────────────────────────── */
function showToast(msg, type = 'info') {
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<span>${msg}</span>`;
  document.getElementById('toast-container').appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

/* ── Navigation Handler ────────────────────────────── */
const sections = ['feed', 'politicians', 'ceos', 'trump', 'smartmoney', 'events', 'alerts', 'leaderboard', 'watchlist', 'analytics'];

function navigateTo(id) {
  sections.forEach(s => {
    document.getElementById('page-' + s)?.classList.toggle('active', s === id);
    document.getElementById('nav-' + s)?.classList.toggle('active', s === id);
  });

  if (id === 'feed')         loadFeed();
  if (id === 'politicians')  loadPoliticians();
  if (id === 'ceos')         loadCEOs();
  if (id === 'trump')        loadTrumpNetwork();
  if (id === 'smartmoney')   loadSmartMoney();
  if (id === 'events')       loadEvents();
  if (id === 'alerts')       loadAlerts();
  if (id === 'leaderboard')  loadLeaderboard();
  if (id === 'watchlist')    loadWatchlist();
  if (id === 'analytics')    loadAnalytics();
}

/* ── Global Stats Banner ────────────────────────────── */
async function loadStats() {
  try {
    const data = await fetch(`${API}/api/stats`).then(r => r.json());
    document.getElementById('stat-total').textContent       = fmtNum(data.total_trades);
    document.getElementById('stat-buys').textContent        = fmtNum(data.total_buys);
    document.getElementById('stat-sells').textContent       = fmtNum(data.total_sells);
    document.getElementById('stat-late').textContent        = fmtNum(data.late_disclosures);
    document.getElementById('stat-politicians').textContent = fmtNum(data.total_politicians);
    document.getElementById('stat-value').textContent       = fmtCurrency(data.total_value_high_estimate);

    const ts = data.last_sync ? new Date(data.last_sync).toLocaleTimeString('en-US', {hour:'2-digit', minute:'2-digit'}) : 'Live';
    document.getElementById('sync-time').textContent = 'Last synced: ' + ts;
  } catch (e) {
    document.getElementById('sync-time').textContent = 'API offline';
  }
}

/* ── Live Trade Stream Feed ─────────────────────────── */
async function loadFeed() {
  const container = document.getElementById('feed-container');
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Fetching live disclosure stream…</div></div>';

  const politician = document.getElementById('filter-politician')?.value || '';
  const ticker     = document.getElementById('filter-ticker')?.value || '';
  const type       = document.getElementById('filter-type')?.value || '';
  const late       = document.getElementById('filter-late')?.value || '';
  const chamber    = currentChamber === 'all' ? '' : currentChamber;

  try {
    let url = `${API}/api/trades?page=${currentPage}&per_page=25`;
    if (politician) url += `&politician=${encodeURIComponent(politician)}`;
    if (ticker)     url += `&ticker=${encodeURIComponent(ticker)}`;
    if (type)       url += `&transaction_type=${encodeURIComponent(type)}`;
    if (chamber)    url += `&chamber=${chamber}`;

    if (late === 'late') {
      const data = await fetch(`${API}/api/trades/late-disclosures?limit=25`).then(r => r.json());
      renderFeed(container, data, data.length);
      renderPagination(data.length, 25, false);
      return;
    }

    const data = await fetch(url).then(r => r.json());
    renderFeed(container, data.results, data.total);
    renderPagination(data.total, 25, true);
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Could not reach API server. Check connection.</div>';
  }
}

function renderFeed(container, trades, total) {
  if (!trades || trades.length === 0) {
    container.innerHTML = '<div class="empty-state-box">No trades matching your filters.</div>';
    return;
  }

  const html = trades.map(t => {
    const tc   = tradeTypeClass(t.transaction_type);
    const late = t.days_to_disclose > 45 ? `<span class="late-tag">${t.days_to_disclose}d LATE</span>` : '';
    const amtDisplay = t.amount_low && t.amount_high
      ? `${fmtCurrency(t.amount_low)} – ${fmtCurrency(t.amount_high)}`
      : t.raw_amount || '—';
    const actionText = tc === 'purchase' ? 'BUY' : tc === 'sale' ? 'SELL' : 'EXCHANGE';
    const susBadge = suspicionBadge(t.suspicion_score);
    const optTag = t.option_type ? `<span class="option-tag">${t.option_type.toUpperCase()} OPT</span>` : '';

    return `
      <div class="trade-card ${tc}" onclick="openPoliticianByName('${escHtml(t.politician_name)}')">
        <div class="trade-pol-column">
          <div class="trade-pol-name">${escHtml(t.politician_name)}</div>
          <div class="trade-pol-meta">
            <span>${t.chamber || 'Congress'}</span>
            ${susBadge}
          </div>
        </div>

        <div class="trade-asset-column">
          <div class="ticker-pill">${t.ticker ? escHtml(t.ticker) : 'N/A'}</div>
          <div class="asset-details">
            <div class="asset-title">${escHtml(t.asset_description || t.asset_type || 'Disclosure Record')}</div>
            <div class="asset-type-tag">${t.sector ? `<span class="sector-tag">${t.sector}</span>` : ''}${optTag}<span>${t.asset_type || 'Security'}</span></div>
          </div>
        </div>

        <div class="trade-badge-wrap">
          <span class="action-badge ${tc}">${actionText}</span>
          ${late}
        </div>

        <div class="trade-value-column">
          <div class="trade-val-amount ${tc === 'purchase' ? 'text-green' : tc === 'sale' ? 'text-red' : 'text-amber'}">${amtDisplay}</div>
          <div class="trade-val-dates">Traded: ${fmtDate(t.trade_date)}</div>
          <div class="trade-val-dates">Filed: ${fmtDate(t.disclosure_date)}</div>
        </div>
      </div>`;
  }).join('');

  container.innerHTML = `<div class="trade-feed">${html}</div>`;
}

function renderPagination(total, perPage, enabled) {
  const pag = document.getElementById('feed-pagination');
  if (!pag || !enabled) { if (pag) pag.innerHTML = ''; return; }
  const totalPages = Math.ceil(total / perPage);
  if (totalPages <= 1) { pag.innerHTML = ''; return; }

  let html = `<button class="page-btn" ${currentPage <= 1 ? 'disabled' : ''} onclick="goPage(${currentPage-1})">Prev</button>`;
  const start = Math.max(1, currentPage - 2);
  const end   = Math.min(totalPages, currentPage + 2);
  for (let i = start; i <= end; i++) {
    html += `<button class="page-btn ${i === currentPage ? 'active' : ''}" onclick="goPage(${i})">${i}</button>`;
  }
  html += `<button class="page-btn" ${currentPage >= totalPages ? 'disabled' : ''} onclick="goPage(${currentPage+1})">Next</button>`;
  html += `<span style="font-size:0.8rem;color:var(--text-muted);margin-left:8px">${fmtNum(total)} records</span>`;
  pag.innerHTML = html;
}

function goPage(n) { currentPage = n; loadFeed(); window.scrollTo({ top: 0, behavior: 'smooth' }); }

function setFeedChamber(c) {
  currentChamber = c;
  currentPage = 1;
  ['all','House','Senate'].forEach(name => {
    document.getElementById('cb-' + name.toLowerCase())?.classList.toggle('active', name.toLowerCase() === c.toLowerCase() || (c === 'all' && name === 'all'));
  });
  loadFeed();
}

/* ── Politicians Directory ─────────────────────────── */
async function loadPoliticians() {
  const container = document.getElementById('politicians-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Loading profiles…</div></div>';

  const search  = document.getElementById('pol-search')?.value || '';
  const chamber = document.getElementById('pol-chamber')?.value || '';
  const party   = document.getElementById('pol-party')?.value || '';

  try {
    let url = `${API}/api/politicians?`;
    if (search)  url += `&search=${encodeURIComponent(search)}`;
    if (chamber) url += `&chamber=${chamber}`;
    if (party)   url += `&party=${party}`;

    const politicians = await fetch(url).then(r => r.json());
    if (!politicians.length) {
      container.innerHTML = '<div class="empty-state-box">No politicians matched search criteria.</div>';
      return;
    }

    const html = politicians.map(p => {
      const initial = avatarInitials(p.name);
      const photoHtml = p.photo_url
        ? `<img src="${p.photo_url}" alt="${escHtml(p.name)}" onerror="this.style.display='none';this.parentNode.textContent='${initial}'">`
        : initial;

      return `
        <div class="politician-card" onclick="openPolitician(${p.id})">
          <div class="pol-header">
            <div class="pol-avatar">${photoHtml}</div>
            <div>
              <div class="pol-info-title">${escHtml(p.name)}</div>
              <div class="pol-info-sub">${p.chamber || 'Congress'} · ${p.state || 'USA'}</div>
              ${partyTag(p.party)}
            </div>
          </div>

          <div class="pol-stats-row">
            <div class="pol-stat-box">
              <div class="lbl">Disclosed Trades</div>
              <div class="val text-cyan">${p.trade_count || 0}</div>
            </div>
            <div class="pol-stat-box">
              <div class="lbl">Chamber</div>
              <div class="val" style="font-size:0.85rem;font-family:var(--font-sans);color:var(--text-secondary)">${p.chamber || '—'}</div>
            </div>
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `<div class="politicians-grid">${html}</div>`;
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Could not load politicians directory.</div>';
  }
}

/* ── Politician Detail Modal ─────────────────────── */
async function openPolitician(id) {
  document.getElementById('pol-modal').classList.add('open');
  document.getElementById('modal-pol-header').innerHTML = '<div class="spinner-ring"></div>';
  document.getElementById('modal-stats-row').innerHTML = '';
  document.getElementById('modal-tickers').innerHTML = '';
  document.getElementById('modal-trades').innerHTML = '';

  try {
    const [profileData, stats, tradeData] = await Promise.all([
      fetch(`${API}/api/politicians/${id}`).then(r => r.json()),
      fetch(`${API}/api/politicians/${id}/stats`).then(r => r.json()),
      fetch(`${API}/api/politicians/${id}/trades?limit=100`).then(r => r.json()),
    ]);

    const pol = profileData.politician;
    const initial = avatarInitials(pol.name);

    const netWorthHtml = (pol.net_worth_low && pol.net_worth_high)
      ? `<div class="net-worth-banner">
          <div>
            <div class="net-worth-label">ESTIMATED NET WORTH (${pol.net_worth_year || 2024})</div>
            <div class="net-worth-value">${fmtCurrency(pol.net_worth_low)} – ${fmtCurrency(pol.net_worth_high)}</div>
          </div>
          <div style="font-size:0.75rem;color:var(--text-muted);text-align:right">Disclosed Under STOCK Act</div>
        </div>`
      : '';

    const committees = profileData.committees || [];
    let committeeHtml = '';
    if (committees.length > 0) {
      committeeHtml = `<div class="chart-card-title" style="margin-bottom:8px">Committee Assignments</div>
        <div class="committee-grid">${committees.map(c => `
          <div class="committee-card">
            <div class="committee-name">${escHtml(c.committee_name)}</div>
            ${c.subcommittee ? `<div class="committee-sub">Subcommittee: ${escHtml(c.subcommittee)}</div>` : ''}
            <div class="committee-meta">
              <span class="committee-role">${escHtml(c.role || 'Member')}</span>
              ${(c.oversight_sectors || '').split(',').map(s => s.trim()).filter(s => s).map(s => `<span class="sector-tag">${s}</span>`).join('')}
            </div>
          </div>`).join('')}
        </div>`;
    }

    document.getElementById('modal-pol-header').innerHTML = `
      <div style="display:flex;align-items:center;gap:16px">
        <div class="pol-avatar" style="width:58px;height:58px;font-size:1.4rem">
          ${pol.photo_url ? `<img src="${pol.photo_url}" onerror="this.style.display='none';this.parentNode.textContent='${initial}'">` : initial}
        </div>
        <div>
          <div style="font-size:1.25rem;font-weight:800">${escHtml(pol.name)}</div>
          <div style="font-size:0.82rem;color:var(--text-secondary);margin-top:2px">${pol.chamber || 'Congress'} · State of ${pol.state || 'US'}</div>
          <div style="margin-top:4px">${partyTag(pol.party)}</div>
        </div>
      </div>`;

    document.getElementById('modal-stats-row').innerHTML = `
      <div class="modal-metric-card"><div class="lbl">Total Trades</div><div class="val text-cyan">${stats.total_trades || 0}</div></div>
      <div class="modal-metric-card"><div class="lbl">Purchases</div><div class="val text-green">${stats.buys || 0}</div></div>
      <div class="modal-metric-card"><div class="lbl">Sales</div><div class="val text-red">${stats.sells || 0}</div></div>
      <div class="modal-metric-card"><div class="lbl">Late Filings</div><div class="val text-amber">${stats.late_disclosures || 0}</div></div>`;

    let assetHtml = netWorthHtml;
    const assets = profileData.assets || [];
    if (assets.length > 0) {
      assetHtml += `<div class="chart-card-title" style="margin-bottom:12px">Asset Inventory</div>`;
      assetHtml += `<div class="inventory-grid">${assets.map(a => {
        const catCls = (a.asset_category || 'Equities').replace(/\s*\/\s*/g, '-').replace(/\s+/g, '-');
        const valStr = a.value_low && a.value_high ? `${fmtCurrency(a.value_low)} – ${fmtCurrency(a.value_high)}` : 'Disclosed';
        return `<div class="inventory-card">
          <div class="inventory-card-title">${escHtml(a.asset_name)}</div>
          <div class="inventory-card-meta">
            <span class="asset-category-tag ${catCls}">${escHtml(a.asset_category || 'Asset')}</span>
            <span style="font-family:var(--font-mono);font-weight:700">${valStr}</span>
          </div>
          ${a.location ? `<div style="font-size:0.7rem;color:var(--text-muted);margin-top:6px">Location: ${escHtml(a.location)}</div>` : ''}
        </div>`;
      }).join('')}</div>`;
    }

    const tickers = (stats.top_tickers || []).map(t => `
      <div class="watchlist-card" style="padding:14px">
        <div class="ticker-symbol" style="font-size:1.1rem">${escHtml(t.ticker)}</div>
        <div class="ticker-trades-count" style="font-size:0.75rem">${t.count} trade${t.count !== 1 ? 's' : ''}</div>
      </div>`).join('');

    const trades = tradeData.trades || [];
    let tradesHtml = '';
    if (trades.length === 0) {
      tradesHtml = '<div class="empty-state-box" style="padding:20px 0">No disclosure history found</div>';
    } else {
      tradesHtml = trades.map(t => {
        const tc = tradeTypeClass(t.transaction_type);
        const yearStr = t.trade_date ? new Date(t.trade_date).getFullYear() : 'Recent';
        const amtDisplay = t.amount_low && t.amount_high ? `${fmtCurrency(t.amount_low)} – ${fmtCurrency(t.amount_high)}` : t.raw_amount || '—';
        const susBadge = suspicionBadge(t.suspicion_score);
        return `
          <div class="trade-card ${tc}" style="grid-template-columns: 80px 100px 1fr 140px; cursor:default">
            <span class="timeline-year-chip">${yearStr}</span>
            <div class="ticker-pill">${t.ticker ? escHtml(t.ticker) : 'N/A'}</div>
            <div class="asset-details">
              <div class="asset-title">${escHtml(t.asset_description || '—')}</div>
              <div class="asset-type-tag">${t.sector ? `<span class="sector-tag">${t.sector}</span>` : ''}<span>${t.asset_type || 'Security'}</span> ${susBadge}</div>
            </div>
            <div class="trade-value-column">
              <div class="trade-val-amount ${tc === 'purchase' ? 'text-green' : tc === 'sale' ? 'text-red' : 'text-amber'}">${amtDisplay}</div>
              <div class="trade-val-dates">${fmtDate(t.trade_date)}</div>
            </div>
          </div>`;
      }).join('');
    }

    const modalBody = document.querySelector('#pol-modal .modal-body');
    modalBody.innerHTML = `
      ${assetHtml}
      ${committeeHtml}
      <div class="modal-metrics-grid" id="modal-stats-row">${document.getElementById('modal-stats-row').innerHTML}</div>
      <div style="margin-bottom:24px">
        <div class="chart-card-title" style="margin-bottom:12px">Most Traded Securities</div>
        <div id="modal-tickers" class="watchlist-grid" style="grid-template-columns: repeat(auto-fill, minmax(110px,1fr))">${tickers}</div>
      </div>
      <div class="chart-card-title" style="margin-bottom:14px">Historical Disclosures Timeline</div>
      <div id="modal-trades" class="trade-feed">${tradesHtml}</div>
    `;
  } catch (e) {
    document.getElementById('modal-pol-header').innerHTML = '<div style="color:var(--text-muted)">Could not load politician profile.</div>';
  }
}

async function openPoliticianByName(name) {
  try {
    const pols = await fetch(`${API}/api/politicians?search=${encodeURIComponent(name)}`).then(r => r.json());
    if (pols.length > 0) openPolitician(pols[0].id);
  } catch {}
}

function closeModal(e) { if (e.target === document.getElementById('pol-modal')) closeModalDirect(); }
function closeModalDirect() { document.getElementById('pol-modal').classList.remove('open'); }

/* ── Leaderboard ────────────────────────────────────── */
async function loadLeaderboard() {
  const container = document.getElementById('leaderboard-container');
  if (!container || container.dataset.loaded === 'true') return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div></div>';

  try {
    const data = await fetch(`${API}/api/politicians/leaderboard?limit=25`).then(r => r.json());
    if (!data.length) { container.innerHTML = '<div class="empty-state-box">No leaderboard data available.</div>'; return; }

    const maxCount = data[0]?.trade_count || 1;
    const html = data.map((p, i) => {
      const pct = Math.round((p.trade_count / maxCount) * 100);
      const rankCls = i === 0 ? 'top-1' : i === 1 ? 'top-2' : i === 2 ? 'top-3' : '';
      const rankText = '#' + (i + 1);
      return `
        <div class="lb-card" onclick="openPolitician(${p.id})">
          <div class="lb-rank-badge ${rankCls}">${rankText}</div>
          <div class="lb-member-info">
            <div class="pol-avatar" style="width:40px;height:40px;font-size:0.9rem;flex-shrink:0">${avatarInitials(p.name)}</div>
            <div>
              <div class="lb-member-name">${escHtml(p.name)}</div>
              <div class="lb-member-sub">${p.chamber || '—'} · ${p.state || '—'}</div>
            </div>
          </div>
          <div class="lb-progress-wrap"><div class="lb-progress-bar"><div class="lb-progress-fill" style="width:${pct}%"></div></div></div>
          <div class="lb-count-val">${p.trade_count} trades</div>
        </div>`;
    }).join('');

    container.innerHTML = `<div class="leaderboard-list">${html}</div>`;
    container.dataset.loaded = 'true';
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading leaderboard.</div>';
  }
}

/* ── Stock Watchlist ────────────────────────────────── */
async function loadWatchlist() {
  const container = document.getElementById('watchlist-container');
  if (!container || container.dataset.loaded === 'true') return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div></div>';

  try {
    const data = await fetch(`${API}/api/trades/top-tickers?limit=32`).then(r => r.json());
    if (!data.length) { container.innerHTML = '<div class="empty-state-box">No watchlist data available.</div>'; return; }

    const max = data[0]?.count || 1;
    const html = data.map(t => {
      const pct = Math.round((t.count / max) * 100);
      return `
        <div class="watchlist-card" onclick="filterByTicker('${escHtml(t.ticker)}')">
          <div class="ticker-symbol">${escHtml(t.ticker)}</div>
          <div class="ticker-trades-count">${t.count} disclosure${t.count !== 1 ? 's' : ''}</div>
          <div class="ticker-mini-bar"><div class="ticker-mini-fill" style="width:${pct}%"></div></div>
        </div>`;
    }).join('');

    container.innerHTML = `<div class="watchlist-grid">${html}</div>`;
    container.dataset.loaded = 'true';
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading stock watchlist.</div>';
  }
}

function filterByTicker(ticker) { navigateTo('feed'); document.getElementById('filter-ticker').value = ticker; currentPage = 1; loadFeed(); }

/* ── CEO & Corporate Insiders ───────────────────────── */
async function loadCEOs() {
  const container = document.getElementById('ceo-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Loading Form 4 SEC disclosures…</div></div>';

  const search = document.getElementById('ceo-search')?.value || '';
  const ticker = document.getElementById('ceo-ticker')?.value || '';
  const type   = document.getElementById('ceo-type')?.value || '';

  try {
    let url = `${API}/api/ceo-trades?page=1&per_page=30`;
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (ticker) url += `&ticker=${encodeURIComponent(ticker)}`;
    if (type === 'purchase') url += `&buys_only=true`;

    const data = await fetch(url).then(r => r.json());
    const trades = data.results || [];

    if (!trades.length) { container.innerHTML = '<div class="empty-state-box">No CEO insider trades match your criteria.</div>'; return; }

    const html = trades.map(t => {
      const isBuy = t.transaction_type === 'purchase';
      const tc = isBuy ? 'purchase' : 'sale';
      const actionText = isBuy ? 'BUY' : 'SELL';
      const planTag = t.is_10b5_1 ? `<span style="font-size:0.68rem;color:var(--text-muted);background:rgba(255,255,255,0.06);padding:2px 6px;border-radius:4px">10b5-1 Plan</span>` : `<span style="font-size:0.68rem;color:#34d399;background:rgba(16,185,129,0.12);padding:2px 6px;border-radius:4px">Discretionary</span>`;
      return `
        <div class="trade-card ${tc}">
          <div class="trade-pol-column">
            <div class="trade-pol-name">${escHtml(t.ceo_name)}</div>
            <div class="trade-pol-meta"><span>${escHtml(t.company)}</span></div>
          </div>
          <div class="trade-asset-column">
            <div class="ticker-pill">${escHtml(t.ticker)}</div>
            <div class="asset-details">
              <div class="asset-title">${fmtNum(t.shares)} shares @ ${fmtCurrency(t.price_per_share)}</div>
              <div class="asset-type-tag">${planTag}</div>
            </div>
          </div>
          <div class="trade-badge-wrap"><span class="action-badge ${tc}">${actionText}</span></div>
          <div class="trade-value-column">
            <div class="trade-val-amount ${isBuy ? 'text-green' : 'text-red'}">${fmtCurrency(t.total_value)}</div>
            <div class="trade-val-dates">Filing: ${fmtDate(t.filing_date)}</div>
            ${t.sec_form_4_url ? `<a href="${t.sec_form_4_url}" target="_blank" style="font-size:0.7rem;color:var(--accent-cyan);text-decoration:none">View Form 4</a>` : ''}
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `<div class="trade-feed">${html}</div>`;
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading CEO insider data.</div>';
  }
}

/* ── Trump Inner Circle & Network ───────────────────── */
async function loadTrumpNetwork() {
  const container = document.getElementById('trump-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Loading Trump network disclosures…</div></div>';

  const search = document.getElementById('trump-search')?.value || '';
  const role   = document.getElementById('trump-role')?.value || '';

  try {
    let url = `${API}/api/trump-trades?page=1&per_page=35`;
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (role)   url += `&role_category=${encodeURIComponent(role)}`;

    const data = await fetch(url).then(r => r.json());
    const trades = data.results || [];

    if (!trades.length) { container.innerHTML = '<div class="empty-state-box">No network disclosures match filters.</div>'; return; }

    const html = trades.map(t => {
      const roleTag = t.role_category === 'Family' ? 'Trump Family / Org' : t.role_category === 'Government/DOGE' ? 'DOGE & Gov Advisor' : 'Wall St & CEO Ally';
      const catCls = (t.asset_category || 'Equities').replace(/\s*\/\s*/g, '-').replace(/\s+/g, '-');
      const amtDisplay = t.amount_low && t.amount_high ? `${fmtCurrency(t.amount_low)} – ${fmtCurrency(t.amount_high)}` : t.raw_amount || 'Disclosed';
      return `
        <div class="trade-card purchase" style="grid-template-columns: 240px 1fr 180px">
          <div class="trade-pol-column">
            <div class="trade-pol-name">${escHtml(t.member_name)}</div>
            <div class="trade-pol-meta"><span>${roleTag}</span></div>
          </div>
          <div class="trade-asset-column">
            <div class="ticker-pill">${escHtml(t.ticker || 'DEAL')}</div>
            <div class="asset-details">
              <div class="asset-title">${escHtml(t.asset_name)}</div>
              <div class="asset-type-tag"><span class="asset-category-tag ${catCls}">${escHtml(t.asset_category)}</span></div>
            </div>
          </div>
          <div class="trade-value-column">
            <div class="trade-val-amount text-green">${amtDisplay}</div>
            <div class="trade-val-dates">Disclosed: ${fmtDate(t.trade_date)}</div>
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `<div class="trade-feed">${html}</div>`;
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading network data.</div>';
  }
}

/* ── Smart Money — Hedge Funds & Sovereign Wealth ──── */
async function loadSmartMoney() {
  const container = document.getElementById('smartmoney-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Loading institutional data…</div></div>';

  const view = document.getElementById('smart-view')?.value || 'hedge_funds';

  try {
    if (view === 'hedge_funds') {
      const funds = await fetch(`${API}/api/hedge-funds`).then(r => r.json());
      const html = funds.map(f => `
        <div class="hf-card" onclick="loadFundHoldings(${f.id})">
          <div class="hf-header">
            <div class="hf-name">${escHtml(f.name)}</div>
            <div class="hf-aum">${fmtCurrency(f.aum)} AUM</div>
          </div>
          <div class="hf-meta">
            <span>Manager: ${escHtml(f.manager)}</span>
            <span class="strategy-tag">${escHtml(f.strategy || 'Multi')}</span>
            <span>${escHtml(f.hq_location || '')}</span>
          </div>
          <div class="hf-holdings-count">${f.holding_count} disclosed holdings — Click for 13F details</div>
        </div>`).join('');
      container.innerHTML = `<div class="hf-grid">${html}</div>`;

    } else if (view === 'sovereign') {
      const funds = await fetch(`${API}/api/sovereign-funds`).then(r => r.json());
      const html = funds.map(f => `
        <div class="hf-card" onclick="loadSWFAllocations(${f.id})">
          <div class="hf-header">
            <div class="hf-name">${escHtml(f.name)}</div>
            <div class="hf-aum">${fmtCurrency(f.aum)}</div>
          </div>
          <div class="hf-meta">
            <span>Country: ${escHtml(f.country)}</span>
            <span class="strategy-tag">${escHtml(f.fund_type || '')}</span>
            <span>Source: ${escHtml(f.source_of_wealth || '')}</span>
          </div>
          <div class="hf-holdings-count">${f.allocation_count} allocation sectors — Click for details</div>
        </div>`).join('');
      container.innerHTML = `<div class="hf-grid">${html}</div>`;

    } else if (view === 'top_holdings') {
      const holdings = await fetch(`${API}/api/hedge-funds/top-holdings?limit=20`).then(r => r.json());
      const html = holdings.map((h, i) => `
        <div class="trade-card purchase" style="grid-template-columns: 60px 100px 1fr 160px; cursor:default">
          <span class="timeline-year-chip">#${i + 1}</span>
          <div class="ticker-pill">${escHtml(h.ticker)}</div>
          <div class="asset-details">
            <div class="asset-title">${escHtml(h.company)}</div>
            <div class="asset-type-tag">Held by ${h.fund_count} fund${h.fund_count > 1 ? 's' : ''}</div>
          </div>
          <div class="trade-value-column">
            <div class="trade-val-amount text-green">${fmtCurrency(h.total_value)}</div>
            <div class="trade-val-dates">${fmtNum(h.total_shares)} total shares</div>
          </div>
        </div>`).join('');
      container.innerHTML = `<div class="trade-feed">${html}</div>`;
    }
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading institutional data.</div>';
  }
}

async function loadFundHoldings(fundId) {
  const container = document.getElementById('smartmoney-container');
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div></div>';

  try {
    const data = await fetch(`${API}/api/hedge-funds/${fundId}/holdings`).then(r => r.json());
    const fund = data.fund;
    const backBtn = `<button class="btn-action" onclick="loadSmartMoney()" style="margin-bottom:16px">← Back to All Funds</button>`;
    const headerHtml = `<div class="hf-detail-header"><h2>${escHtml(fund.name)}</h2><p>${escHtml(fund.manager)} · ${escHtml(fund.strategy)} · ${fmtCurrency(fund.aum)} AUM</p></div>`;

    const holdingsHtml = data.holdings.map(h => {
      const changeColor = h.change_type === 'new_position' ? 'text-cyan' : h.change_type === 'increased' ? 'text-green' : h.change_type === 'decreased' ? 'text-red' : h.change_type === 'sold_all' ? 'text-red' : 'text-muted';
      return `
        <div class="trade-card purchase" style="grid-template-columns: 100px 1fr 120px 160px; cursor:default">
          <div class="ticker-pill">${escHtml(h.ticker)}</div>
          <div class="asset-details">
            <div class="asset-title">${escHtml(h.company_name)}</div>
            <div class="asset-type-tag"><span class="sector-tag">${h.sector || 'Mixed'}</span> ${h.portfolio_pct ? h.portfolio_pct.toFixed(1) + '% of portfolio' : ''}</div>
          </div>
          <div style="text-align:center">
            <span class="${changeColor}">${escHtml(h.change_type.replace('_', ' '))}</span>
            ${h.change_pct ? `<div style="font-size:0.7rem;color:var(--text-muted)">${h.change_pct > 0 ? '+' : ''}${h.change_pct}%</div>` : ''}
          </div>
          <div class="trade-value-column">
            <div class="trade-val-amount text-green">${fmtCurrency(h.market_value)}</div>
            <div class="trade-val-dates">${fmtNum(h.shares)} shares</div>
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `${backBtn}${headerHtml}<div class="trade-feed">${holdingsHtml}</div>`;
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading fund holdings.</div>';
  }
}

async function loadSWFAllocations(fundId) {
  const container = document.getElementById('smartmoney-container');
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div></div>';

  try {
    const data = await fetch(`${API}/api/sovereign-funds/${fundId}/allocations`).then(r => r.json());
    const fund = data.fund;
    const backBtn = `<button class="btn-action" onclick="loadSmartMoney()" style="margin-bottom:16px">← Back to All Funds</button>`;
    const headerHtml = `<div class="hf-detail-header"><h2>${escHtml(fund.name)}</h2><p>${escHtml(fund.country)} · ${escHtml(fund.fund_type)} · ${fmtCurrency(fund.aum)}</p></div>`;

    const allocsHtml = data.allocations.map(a => {
      const trendColor = a.trend === 'increasing' ? 'text-green' : a.trend === 'decreasing' ? 'text-red' : 'text-muted';
      return `
        <div class="trade-card purchase" style="grid-template-columns: 1fr 120px 160px; cursor:default">
          <div class="asset-details">
            <div class="asset-title">${escHtml(a.asset_class.replace('_', ' '))} ${a.sector ? '— ' + escHtml(a.sector) : ''}</div>
            <div class="asset-type-tag">${a.region ? `<span class="sector-tag">${a.region}</span>` : ''}${a.notable_holdings ? `<span style="font-size:0.75rem;color:var(--text-muted);margin-left:8px">${escHtml(a.notable_holdings)}</span>` : ''}</div>
          </div>
          <div style="text-align:center">
            <div style="font-weight:800;font-size:1.1rem;color:var(--accent-cyan)">${a.allocation_pct}%</div>
            <span class="${trendColor}">${escHtml(a.trend || 'stable')}</span>
          </div>
          <div class="trade-value-column">
            <div class="trade-val-amount text-green">${fmtCurrency(a.market_value)}</div>
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `${backBtn}${headerHtml}<div class="trade-feed">${allocsHtml}</div>`;
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading SWF allocations.</div>';
  }
}

/* ── Global Events Timeline (Fixed Formatting & No Emoji Clutter) ── */
async function loadEvents() {
  const container = document.getElementById('events-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Loading events…</div></div>';

  const eventType = document.getElementById('event-type')?.value || 'legislation';

  try {
    if (eventType === 'legislation') {
      const events = await fetch(`${API}/api/events/legislation`).then(r => r.json());
      const html = events.map(e => {
        const impactColor = e.market_impact === 'bullish' ? 'text-green' : e.market_impact === 'bearish' ? 'text-red' : 'text-amber';

        // Properly format tickers and sectors with spacing
        const sectorsHtml = (e.affected_sectors || '').split(',').map(s => s.trim()).filter(s => s).map(s => `<span class="sector-tag">${s}</span>`).join(' ');
        const tickersHtml = (e.affected_tickers || '').split(',').map(t => t.trim()).filter(t => t).map(t => `<span class="ticker-mini-tag">${t}</span>`).join(' ');

        return `
          <div class="event-card">
            <div class="event-header">
              <div class="event-title">${escHtml(e.bill_name)}</div>
              <span class="event-status status-${e.status}">${escHtml(e.status.replace('_', ' '))}</span>
            </div>
            <div class="event-desc">${escHtml(e.description)}</div>
            <div class="event-meta">
              <span>Bill: ${escHtml(e.bill_number || 'N/A')}</span>
              <span>Introduced: ${fmtDate(e.introduced_date)}</span>
              ${e.signed_date ? `<span>Signed: ${fmtDate(e.signed_date)}</span>` : ''}
              <span class="${impactColor}">Impact: ${escHtml(e.market_impact)} (${e.impact_magnitude}/10)</span>
            </div>
            <div class="event-tags">
              ${sectorsHtml}
              ${tickersHtml}
            </div>
          </div>`;
      }).join('');
      container.innerHTML = html || '<div class="empty-state-box">No legislation events found.</div>';

    } else if (eventType === 'fed') {
      const events = await fetch(`${API}/api/events/fed-policy`).then(r => r.json());
      const html = events.map(e => {
        const changeText = e.rate_change_bps > 0 ? `+${e.rate_change_bps} bps` : e.rate_change_bps < 0 ? `${e.rate_change_bps} bps` : 'No change';
        const changeColor = e.rate_change_bps > 0 ? 'text-red' : e.rate_change_bps < 0 ? 'text-green' : 'text-amber';
        return `
          <div class="event-card">
            <div class="event-header">
              <div class="event-title">Federal Reserve — ${escHtml(e.event_type.replace('_', ' '))}</div>
              <span class="fed-rate">${e.fed_funds_rate}% Target</span>
            </div>
            <div class="event-desc">${escHtml(e.description)}</div>
            <div class="event-meta">
              <span>Date: ${fmtDate(e.event_date)}</span>
              <span class="${changeColor}">Rate Change: ${changeText}</span>
              <span>S&P 500 Reaction: ${e.sp500_reaction_pct > 0 ? '+' : ''}${e.sp500_reaction_pct}%</span>
            </div>
          </div>`;
      }).join('');
      container.innerHTML = html || '<div class="empty-state-box">No Fed policy events found.</div>';

    } else if (eventType === 'geopolitical') {
      const events = await fetch(`${API}/api/events/geopolitical`).then(r => r.json());
      const html = events.map(e => {
        const sectorsHtml = (e.affected_sectors || '').split(',').map(s => s.trim()).filter(s => s).map(s => `<span class="sector-tag">${s}</span>`).join(' ');
        const tickersHtml = (e.affected_tickers || '').split(',').map(t => t.trim()).filter(t => t).map(t => `<span class="ticker-mini-tag">${t}</span>`).join(' ');

        return `
          <div class="event-card">
            <div class="event-header">
              <div class="event-title">${escHtml(e.event_name)}</div>
              <span class="event-status status-${e.category}">${escHtml(e.category)}</span>
            </div>
            <div class="event-desc">${escHtml(e.description)}</div>
            <div class="event-meta">
              <span>Date: ${fmtDate(e.event_date)}</span>
              <span>Region: ${escHtml(e.region || 'Global')}</span>
              <span>Severity: ${e.severity}/10</span>
            </div>
            <div class="event-tags">
              ${sectorsHtml}
              ${tickersHtml}
            </div>
          </div>`;
      }).join('');
      container.innerHTML = html || '<div class="empty-state-box">No geopolitical events found.</div>';
    }
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading events.</div>';
  }
}

/* ── Suspicion Alerts & Lobbying Conflicts ──────────── */
async function loadAlerts() {
  const container = document.getElementById('alerts-container');
  if (!container) return;
  container.innerHTML = '<div class="loading-box"><div class="spinner-ring"></div><div class="loading-msg">Scanning for suspicious patterns…</div></div>';

  const view = document.getElementById('alert-view')?.value || 'suspicion';

  try {
    if (view === 'suspicion') {
      const alerts = await fetch(`${API}/api/analytics/suspicion-alerts?min_score=25`).then(r => r.json());
      const html = alerts.map(t => {
        const tc = tradeTypeClass(t.transaction_type);
        const flags = t.suspicion_flags ? JSON.parse(t.suspicion_flags) : [];
        return `
          <div class="alert-card">
            <div class="alert-header">
              <div class="alert-score">${suspicionBadge(t.suspicion_score)}</div>
              <div class="alert-pol">${escHtml(t.politician_name)}</div>
              <div class="ticker-pill">${escHtml(t.ticker || 'N/A')}</div>
              <span class="action-badge ${tc}">${tc === 'purchase' ? 'BUY' : 'SELL'}</span>
            </div>
            <div class="alert-details">
              <span>${escHtml(t.asset_description || '')}</span>
              <span class="sector-tag">${escHtml(t.sector || '')}</span>
              <span>${t.raw_amount || fmtCurrency(t.amount_high)}</span>
              <span>Traded: ${fmtDate(t.trade_date)}</span>
              ${t.option_type ? `<span class="option-tag">${t.option_type.toUpperCase()} OPTION</span>` : ''}
            </div>
            <div class="alert-flags">
              ${flags.map(f => `<div class="alert-flag">WARNING: ${escHtml(f)}</div>`).join('')}
            </div>
          </div>`;
      }).join('');
      container.innerHTML = html || '<div class="empty-state-box">No suspicious trades detected.</div>';

    } else if (view === 'lobbying') {
      const conflicts = await fetch(`${API}/api/analytics/lobbying-conflicts`).then(r => r.json());
      const html = conflicts.map(c => {
        const sevColor = c.severity === 'high' ? 'text-red' : c.severity === 'medium' ? 'text-amber' : 'text-green';
        return `
          <div class="alert-card">
            <div class="alert-header">
              <span class="${sevColor}">${escHtml(c.severity.toUpperCase())} CONFLICT</span>
              <div class="alert-pol">${escHtml(c.politician_name)}</div>
              <span style="color:var(--text-muted)">—</span>
              <div class="alert-pol">${escHtml(c.company)}</div>
              <div class="ticker-pill">${escHtml(c.ticker)}</div>
            </div>
            <div class="alert-details">
              <span>Lobbying Spend: ${fmtCurrency(c.lobbying_amount)} (${c.lobbying_year})</span>
              <span>${c.matching_trades} matching trade(s) by member</span>
              <span class="sector-tag">${escHtml(c.issue_area || '')}</span>
              <span>Target: ${escHtml(c.target_agency || 'Congress')}</span>
            </div>
          </div>`;
      }).join('');
      container.innerHTML = html || '<div class="empty-state-box">No lobbying conflicts detected.</div>';
    }
  } catch (e) {
    container.innerHTML = '<div class="empty-state-box">Failed loading alerts.</div>';
  }
}

/* ── Analytics Visualizations ───────────────────────── */
async function loadAnalytics() {
  if (document.getElementById('page-analytics').dataset.loaded === 'true') return;

  Chart.defaults.color = '#94a3b8';
  Chart.defaults.font.family = 'Plus Jakarta Sans, sans-serif';
  Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';

  try {
    const [byType, topTickers, stats, sectorFlow] = await Promise.all([
      fetch(`${API}/api/trades/by-type`).then(r => r.json()),
      fetch(`${API}/api/trades/top-tickers?limit=8`).then(r => r.json()),
      fetch(`${API}/api/stats`).then(r => r.json()),
      fetch(`${API}/api/analytics/sector-flow`).then(r => r.json()),
    ]);

    const buySellEl = document.getElementById('chart-buy-sell');
    if (buySellEl) {
      destroyChart('buy-sell');
      const purchases = byType.find(t => t.type?.includes('purchase'))?.count || 0;
      const sales = byType.find(t => t.type?.includes('sale'))?.count || 0;
      const others = byType.filter(t => !t.type?.includes('purchase') && !t.type?.includes('sale')).reduce((s, t) => s + t.count, 0);
      charts['buy-sell'] = new Chart(buySellEl, {
        type: 'doughnut',
        data: { labels: ['Purchases', 'Sales', 'Exchanges/Other'], datasets: [{ data: [purchases, sales, others], backgroundColor: ['#10b981', '#ef4444', '#f59e0b'], borderWidth: 0, hoverOffset: 6 }] },
        options: { responsive: true, maintainAspectRatio: false, cutout: '70%', plugins: { legend: { position: 'bottom', labels: { padding: 18, usePointStyle: true, font: { size: 13, weight: '600' } } } } }
      });
    }

    const tickerEl = document.getElementById('chart-top-tickers');
    if (tickerEl && topTickers.length) {
      destroyChart('top-tickers');
      charts['top-tickers'] = new Chart(tickerEl, {
        type: 'bar',
        data: { labels: topTickers.map(t => t.ticker), datasets: [{ label: 'Trades Disclosed', data: topTickers.map(t => t.count), backgroundColor: 'rgba(59, 130, 246, 0.65)', borderColor: '#3b82f6', borderWidth: 1.5, borderRadius: 6 }] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid: { color: 'rgba(255,255,255,0.05)' }, beginAtZero: true } } }
      });
    }

    const chamberEl = document.getElementById('chart-chamber');
    if (chamberEl) {
      destroyChart('chamber');
      charts['chamber'] = new Chart(chamberEl, {
        type: 'pie',
        data: { labels: ['House of Representatives', 'US Senate'], datasets: [{ data: [stats.house_trades || 0, stats.senate_trades || 0], backgroundColor: ['#8b5cf6', '#06b6d4'], borderWidth: 0 }] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom', labels: { padding: 18, usePointStyle: true, font: { size: 13, weight: '600' } } } } }
      });
    }

    const lateEl = document.getElementById('chart-late');
    if (lateEl) {
      destroyChart('late');
      const totalTrades = stats.total_trades || 1;
      const lateCount = stats.late_disclosures || 0;
      charts['late'] = new Chart(lateEl, {
        type: 'doughnut',
        data: { labels: ['On-Time (≤45d)', 'Late (>45d)'], datasets: [{ data: [Math.max(0, totalTrades - lateCount), lateCount], backgroundColor: ['#10b981', '#f59e0b'], borderWidth: 0 }] },
        options: { responsive: true, maintainAspectRatio: false, cutout: '70%', plugins: { legend: { position: 'bottom', labels: { padding: 18, usePointStyle: true, font: { size: 13, weight: '600' } } } } }
      });
    }

    const heatmapEl = document.getElementById('sector-heatmap-container');
    if (heatmapEl && sectorFlow.length) {
      const maxAbs = Math.max(...sectorFlow.map(s => Math.abs(s.net_flow)), 1);
      const heatHtml = sectorFlow.map(s => {
        const intensity = Math.min(Math.abs(s.net_flow) / maxAbs, 1);
        const bg = s.net_flow > 0
          ? `rgba(16, 185, 129, ${0.15 + intensity * 0.55})`
          : `rgba(239, 68, 68, ${0.15 + intensity * 0.55})`;
        return `
          <div class="heatmap-cell" style="background:${bg}">
            <div class="heatmap-sector">${escHtml(s.sector)}</div>
            <div class="heatmap-flow ${s.net_flow > 0 ? 'text-green' : 'text-red'}">${s.net_flow > 0 ? '+' : ''}${fmtCurrency(s.net_flow)}</div>
            <div class="heatmap-counts">${s.buy_count} buys · ${s.sell_count} sells</div>
          </div>`;
      }).join('');
      heatmapEl.innerHTML = `<div class="heatmap-grid">${heatHtml}</div>`;
    }

    document.getElementById('page-analytics').dataset.loaded = 'true';
  } catch (e) {
    console.error('Analytics chart render error:', e);
  }
}

function destroyChart(key) { if (charts[key]) { charts[key].destroy(); delete charts[key]; } }

/* ── Data Refresh Trigger ───────────────────────────── */
async function triggerRefresh() {
  const btn = document.getElementById('refresh-btn');
  btn.classList.add('spinning');
  showToast('Fetching latest disclosures from all sources…', 'info');
  try {
    await fetch(`${API}/api/refresh`, { method: 'POST' });
    await new Promise(r => setTimeout(r, 2500));
    await loadStats();
    currentPage = 1;
    await loadFeed();
    ['leaderboard-container', 'watchlist-container'].forEach(id => {
      const el = document.getElementById(id);
      if (el) delete el.dataset.loaded;
    });
    document.getElementById('page-analytics')?.removeAttribute('data-loaded');
    showToast('All data sources refreshed!', 'success');
  } catch (e) {
    showToast('Data refresh failed.', 'error');
  } finally {
    btn.classList.remove('spinning');
  }
}

/* ── Escaping HTML Safety ───────────────────────────── */
function escHtml(str) {
  if (!str) return '';
  return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

/* ── Initialize Application ──────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  loadStats();
  loadFeed();
});
