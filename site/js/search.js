/* Cross-site instant search modal (Ctrl+K or header button) */
(() => {
  const INDEX_URL = './data/search_index.json';
  const MAX_RESULTS = 18;
  let indexData = null;
  let loadPromise = null;
  let dialogEl = null;
  let inputEl = null;
  let resultsEl = null;
  let statusEl = null;
  let activeFilter = 'all';

  const FILTERS = [
    ['all', 'Всё'],
    ['Летопись', 'Летопись'],
    ['Фото', 'Фото'],
    ['Видео', 'Видео'],
    ['Новость', 'Новости'],
    ['Школа', 'Школа'],
    ['Путеводитель', 'Путеводитель'],
  ];

  function ensureIndex() {
    if (indexData) return Promise.resolve(indexData);
    if (loadPromise) return loadPromise;
    loadPromise = fetch(INDEX_URL)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status))))
      .then((data) => {
        indexData = Array.isArray(data) ? data : [];
        return indexData;
      })
      .catch(() => {
        indexData = [];
        return indexData;
      });
    return loadPromise;
  }

  function buildModal() {
    if (dialogEl) return dialogEl;

    const wrap = document.createElement('div');
    wrap.id = 'vg-search-modal';
    wrap.setAttribute('role', 'dialog');
    wrap.setAttribute('aria-modal', 'true');
    wrap.setAttribute('aria-label', 'Поиск по всему порталу Верхнегрушевский');
    wrap.hidden = true;
    wrap.style.cssText =
      'position:fixed;inset:0;z-index:1200;display:flex;align-items:flex-start;justify-content:center;padding:clamp(16px,7vh,64px) 16px 24px;background:rgba(15,41,32,0.52);backdrop-filter:blur(6px);';

    const panel = document.createElement('div');
    panel.style.cssText =
      'width:100%;max-width:680px;max-height:82vh;display:flex;flex-direction:column;background:var(--color-surface,#ffffff);color:var(--color-ink,#13201a);border:1px solid var(--color-rule,#d5e2da);border-radius:20px;box-shadow:0 24px 64px rgba(15,41,32,0.28);overflow:hidden;';

    const top = document.createElement('div');
    top.style.cssText =
      'display:flex;align-items:center;gap:10px;padding:14px 16px;border-bottom:1px solid var(--color-rule,#d5e2da);';

    const input = document.createElement('input');
    input.type = 'search';
    input.placeholder = 'Поиск: Ксагорарис, совхоз, 1943, почта, Ozon, часовня...';
    input.setAttribute('aria-label', 'Поисковый запрос');
    input.style.cssText =
      'flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--color-ink,#13201a);font-family:inherit;font-size:16px;padding:6px 4px;';

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.textContent = 'Закрыть';
    closeBtn.setAttribute('aria-label', 'Закрыть поиск');
    closeBtn.style.cssText =
      'border:1px solid var(--color-rule,#d5e2da);background:var(--color-paper-2,#f3f7f4);color:var(--color-ink,#13201a);border-radius:999px;padding:6px 12px;font-family:inherit;font-size:13px;font-weight:600;cursor:pointer;';
    closeBtn.addEventListener('click', closeSearch);

    top.append(input, closeBtn);

    const chips = document.createElement('div');
    chips.style.cssText =
      'display:flex;flex-wrap:wrap;gap:6px;padding:10px 16px;border-bottom:1px solid var(--color-rule,#d5e2da);background:var(--color-paper-2,#f3f7f4);';
    FILTERS.forEach(([key, label]) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = label;
      b.dataset.vgSearchFilter = key;
      b.setAttribute('aria-pressed', key === activeFilter ? 'true' : 'false');
      b.style.cssText =
        'border:1px solid var(--color-rule,#d5e2da);border-radius:999px;padding:4px 10px;font-size:12px;font-weight:600;cursor:pointer;font-family:inherit;background:' +
        (key === activeFilter ? 'var(--color-accent,#1d6f42)' : 'var(--color-surface,#ffffff)') +
        ';color:' +
        (key === activeFilter ? '#ffffff' : 'var(--color-ink,#13201a)') +
        ';';
      b.addEventListener('click', () => {
        activeFilter = key;
        chips.querySelectorAll('button').forEach((btn) => {
          const on = btn.dataset.vgSearchFilter === activeFilter;
          btn.setAttribute('aria-pressed', on ? 'true' : 'false');
          btn.style.background = on ? 'var(--color-accent,#1d6f42)' : 'var(--color-surface,#ffffff)';
          btn.style.color = on ? '#ffffff' : 'var(--color-ink,#13201a)';
        });
        renderResults();
      });
      chips.appendChild(b);
    });

    const status = document.createElement('div');
    status.setAttribute('aria-live', 'polite');
    status.style.cssText =
      'padding:8px 16px;font-size:12px;color:var(--color-muted,#5b6e64);';

    const list = document.createElement('ul');
    list.style.cssText =
      'list-style:none;margin:0;padding:0 12px 14px;overflow-y:auto;display:grid;gap:6px;';

    panel.append(top, chips, status, list);
    wrap.appendChild(panel);
    wrap.addEventListener('click', (e) => {
      if (e.target === wrap) closeSearch();
    });
    input.addEventListener('input', renderResults);
    document.body.appendChild(wrap);

    dialogEl = wrap;
    inputEl = input;
    resultsEl = list;
    statusEl = status;
    return wrap;
  }

  function renderResults() {
    if (!resultsEl || !statusEl || !inputEl) return;
    const raw = inputEl.value.trim().toLowerCase();
    const tokens = raw ? raw.split(/\s+/).filter(Boolean) : [];
    const pool = (indexData || []).filter((item) => {
      if (activeFilter !== 'all' && item.type !== activeFilter) return false;
      if (!tokens.length) return true;
      const hay = `${item.title} ${item.snippet} ${item.year} ${item.type}`.toLowerCase();
      return tokens.every((t) => hay.includes(t));
    });

    resultsEl.innerHTML = '';
    if (!indexData) {
      statusEl.textContent = 'Загрузка индекса поиска...';
      return;
    }
    const shown = pool.slice(0, MAX_RESULTS);
    statusEl.textContent = raw
      ? `Найдено: ${pool.length}${pool.length > MAX_RESULTS ? ` (показаны первые ${MAX_RESULTS})` : ''}`
      : `Всего записей в поиске: ${indexData.length}. Начните вводить запрос (или нажмите Esc).`;

    if (!shown.length) {
      const li = document.createElement('li');
      li.style.cssText = 'padding:16px;text-align:center;color:var(--color-muted,#5b6e64);font-size:14px;';
      li.textContent = 'Ничего не найдено. Попробуйте более короткое слово.';
      resultsEl.appendChild(li);
      return;
    }

    shown.forEach((item) => {
      const li = document.createElement('li');
      const a = document.createElement('a');
      const href = item.url || './index.html';
      a.href = href;
      if (/^https?:\/\//i.test(href)) {
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
      }
      a.style.cssText =
        'display:block;padding:10px 12px;border-radius:12px;text-decoration:none;color:var(--color-ink,#13201a);border:1px solid transparent;background:var(--color-paper-2,#f3f7f4);transition:border-color 0.18s ease,background-color 0.18s ease;';
      a.addEventListener('mouseenter', () => {
        a.style.borderColor = 'var(--color-accent,#1d6f42)';
      });
      a.addEventListener('mouseleave', () => {
        a.style.borderColor = 'transparent';
      });
      a.addEventListener('click', () => {
        if (!/^https?:\/\//i.test(href)) closeSearch();
      });

      const meta = document.createElement('div');
      meta.style.cssText =
        'display:flex;align-items:center;gap:8px;font-size:11px;font-weight:700;letter-spacing:0.03em;text-transform:uppercase;color:var(--color-accent,#1d6f42);margin-bottom:2px;';
      meta.textContent = item.year ? `${item.type} · ${item.year}` : item.type;

      const title = document.createElement('div');
      title.style.cssText = 'font-weight:600;font-size:14px;line-height:1.35;';
      title.textContent = item.title;

      a.append(meta, title);
      if (item.snippet) {
        const sn = document.createElement('div');
        sn.style.cssText = 'font-size:12px;color:var(--color-muted,#5b6e64);margin-top:2px;line-height:1.4;';
        sn.textContent = item.snippet;
        a.appendChild(sn);
      }
      li.appendChild(a);
      resultsEl.appendChild(li);
    });
  }

  function openSearch() {
    const m = buildModal();
    m.hidden = false;
    m.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    ensureIndex().then(renderResults);
    setTimeout(() => inputEl && inputEl.focus(), 20);
  }

  function closeSearch() {
    if (!dialogEl) return;
    dialogEl.hidden = true;
    dialogEl.style.display = 'none';
    document.body.style.overflow = '';
  }

  function wireTriggers() {
    // Auto-inject button into .nav-actions if not already present
    document.querySelectorAll('.nav-actions').forEach((actions) => {
      if (actions.querySelector('[data-open-search]')) return;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'a11y-btn';
      btn.setAttribute('data-open-search', '1');
      btn.setAttribute('aria-label', 'Поиск по сайту (Ctrl+K)');
      btn.title = 'Поиск по сайту (Ctrl+K)';
      btn.textContent = 'Поиск';
      btn.style.width = 'auto';
      btn.style.padding = '0 10px';
      btn.style.fontSize = '13px';
      actions.insertBefore(btn, actions.firstChild);
    });

    document.querySelectorAll('[data-open-search]').forEach((btn) => {
      if (btn.dataset.vgBound) return;
      btn.dataset.vgBound = '1';
      btn.addEventListener('click', openSearch);
    });
  }

  document.addEventListener('DOMContentLoaded', wireTriggers);
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openSearch();
    } else if (e.key === 'Escape' && dialogEl && !dialogEl.hidden) {
      closeSearch();
    }
  });

  window.VGSearch = { open: openSearch, close: closeSearch };
})();
