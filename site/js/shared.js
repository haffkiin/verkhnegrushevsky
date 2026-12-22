/* Shared helpers for Верхнегрушевский village portal */
(() => {
  const LARGE_KEY = 'vg_large_text';
  const root = document.documentElement;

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

    // Live Open-Meteo weather (real coordinates 47.5961, 40.1547)
    const wEl = document.querySelector('[data-weather-temp]');
    const wDesc = document.querySelector('[data-weather-desc]');
    const wMeta = document.querySelector('[data-weather-meta]');
    if (wEl) {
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
          wEl.textContent = `${Math.round(cur.temperature_2m)} °C`;
          if (wDesc) wDesc.textContent = codeMap[cur.weather_code] || 'Наблюдение по координатам посёлка';
          if (wMeta) wMeta.textContent = `Ветер ${Math.round(cur.wind_speed_10m)} км/ч, влажность ${Math.round(cur.relative_humidity_2m)}%`;
        })
        .catch(() => {
          wEl.textContent = 'Нет связи';
          if (wDesc) wDesc.textContent = 'Прогноз Open-Meteo временно недоступен офлайн';
          if (wMeta) wMeta.textContent = 'Координаты 47.5961° с. ш., 40.1547° в. д.';
        });
    }
  });
})();
