/* Shared helpers for Верхнегрушевский village portal */
(() => {
  const LARGE_KEY = 'vg_large_text';
  const root = document.documentElement;
  root.classList.add('js');

  function applyLargeText(on) {
    root.classList.toggle('large-text', on);
    document.querySelectorAll('[data-toggle-large]').forEach((btn) => {
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  let savedLarge = false;
  try {
    savedLarge = localStorage.getItem(LARGE_KEY) === '1';
  } catch (_) {}
  applyLargeText(savedLarge);

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-toggle-large]').forEach((btn) => {
      btn.setAttribute('aria-pressed', root.classList.contains('large-text') ? 'true' : 'false');
      btn.addEventListener('click', () => {
        const next = !root.classList.contains('large-text');
        applyLargeText(next);
        try {
          localStorage.setItem(LARGE_KEY, next ? '1' : '0');
        } catch (_) {}
      });
    });

    // Mobile menu toggle
    const menuBtn = document.querySelector('[data-menu-toggle]');
    const navList = document.querySelector('[data-nav-links]');
    if (menuBtn && navList) {
      menuBtn.addEventListener('click', () => {
        const open = navList.classList.toggle('is-open');
        menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && navList.classList.contains('is-open')) {
          navList.classList.remove('is-open');
          menuBtn.setAttribute('aria-expanded', 'false');
          menuBtn.focus();
        }
      });
    }

    // Live Open-Meteo weather (real coordinates 47.5961, 40.1547) — updates all weather slots
    const wEls = document.querySelectorAll('[data-weather-temp]');
    const wDescs = document.querySelectorAll('[data-weather-desc]');
    const wMetas = document.querySelectorAll('[data-weather-meta]');
    if (wEls.length) {
      const codeMap = {
        0: 'Ясно',
        1: 'Преимущественно ясно',
        2: 'Переменная облачность',
        3: 'Пасмурно',
        45: 'Туман',
        48: 'Изморозь',
        51: 'Слабая морось',
        53: 'Морось',
        61: 'Небольшой дождь',
        63: 'Дождь',
        65: 'Сильный дождь',
        71: 'Небольшой снег',
        73: 'Снег',
        75: 'Сильный снег',
        80: 'Ливень',
        95: 'Гроза',
      };
      fetch('https://api.open-meteo.com/v1/forecast?latitude=47.5961&longitude=40.1547&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code&timezone=Europe%2FMoscow')
        .then((r) => (r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status))))
        .then((d) => {
          const cur = d.current;
          if (!cur) return;
          const tempStr = `${Math.round(cur.temperature_2m)} °C`;
          const descStr = codeMap[cur.weather_code] || 'Наблюдение по координатам посёлка';
          const metaStr = `Ветер ${Math.round(cur.wind_speed_10m)} км/ч, влажность ${Math.round(cur.relative_humidity_2m)}%`;
          wEls.forEach((el) => { el.textContent = tempStr; });
          wDescs.forEach((el) => { el.textContent = descStr; });
          wMetas.forEach((el) => { el.textContent = metaStr; });
        })
        .catch(() => {
          wEls.forEach((el) => { el.textContent = 'Нет связи'; });
          wDescs.forEach((el) => { el.textContent = 'Прогноз Open-Meteo недоступен офлайн'; });
          wMetas.forEach((el) => { el.textContent = 'Координаты 47.5961° с. ш., 40.1547° в. д.'; });
        });
    }

    // Smooth scroll-reveal via IntersectionObserver (respects reduced-motion + immediate viewport fallback)
    const reveals = document.querySelectorAll('.reveal');
    if (reveals.length) {
      const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (reduced || !('IntersectionObserver' in window)) {
        reveals.forEach((el) => el.classList.add('is-visible'));
      } else {
        const vh = window.innerHeight || 900;
        const io = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              io.unobserve(entry.target);
            }
          });
        }, { threshold: 0.08, rootMargin: '0px 0px -24px 0px' });
        reveals.forEach((el) => {
          const rect = el.getBoundingClientRect();
          if (rect.top < vh * 0.96) {
            el.classList.add('is-visible');
          } else {
            io.observe(el);
          }
        });
      }
    }

    // Load cross-site search module on every page without editing all 6 headers
    if (!window.VGSearch && !document.querySelector('script[data-vg-search]')) {
      const sc = document.createElement('script');
      sc.src = './js/search.js';
      sc.defer = true;
      sc.setAttribute('data-vg-search', '1');
      document.head.appendChild(sc);
    }
  });
})();
