# Волна 3: Баг-хантинг и аудит портала (локально + GitHub Pages)

Дата: 22 декабря 2026 г.  
Инструмент: `scratch/w3_bug_hunt.py` (Playwright + Chrome headless), `scripts/verify_assets.py`, `sloplint.mjs`.

---

## 1. Сводка проверок

- **Матрица 6 страниц × 4 разрешения (`375x812`, `768x1024`, `1280x800`, `1440x900`) локально:**
  - `overflow`: `false` на всех 24 комбинациях (0 горизонтальных переполнений).
  - `console_errors`: `[]`, `page_errors`: `[]`, `local_404s`: `[]` на всех 24 комбинациях.
  - Мобильное меню (`375x812`, `scratch/w3_audit/mobile_index.png`): шапка 64px, кнопки `A+` и `Меню` не наезжают на заголовок, без переполнения.
- **Глубокая проверка `site/archive.html`:**
  - Переключение **`Оригинал` ↔ `Улучшенное (AI)`** работает корректно: `src` меняется между `./assets/photos/tg-20260326-park-1-bdf4c65b.jpg` (`naturalWidth: 800`) и `./assets/photos_upscaled/tg-20260326-park-1-bdf4c65b_up.jpg` (`naturalWidth: 1920`), `complete: true`.
  - Полноэкранный режим (`На весь экран` / `.lightbox--fullscreen`): работает (`fullscreen_active: true`).
  - `page_errors: []`.
- **Локальный `site/videos.html`:**
  - Все 55 `<video>` видимы (`visible_videos: 55`, `visible_fallbacks: 0`), локальные `.mp4` работают без фолбэка.
- **Живой GitHub Pages (`https://haffkiin.github.io/verkhnegrushevsky/`):**
  - Все 6 страниц (`index.html`, `history.html`, `archive.html`, `videos.html`, `school.html`, `guide.html`) возвращают **HTTP 200**, `non_mp4_404s: []`, `page_errors: []`.
  - На `videos.html` срабатывает ровно 1 `HEAD`-проверка (1× 404 на `.mp4`), после чего все 55 карточек переключаются в красивый фолбэк с кнопкой «Смотреть видео на ВК» (`visible_vk_btns: 55`, проверено визуально по `scratch/w3_audit/gh_pages_videos_1440.png`).

---

## 2. Найденные баги и точечные улучшения (для `@site-integrator`)

### Баг / недочёт № 1 (низкий приоритет): 1 из 55 карточек на `videos.html` без `<img>`-постера в фолбэке
- **Где:** `site/videos.html` / `site/data/videos.json`
- **Что обнаружено:** на живом `https://haffkiin.github.io/verkhnegrushevsky/videos.html` зафиксировано `visible_vk_btns: 55`, но `visible_posters: 54`.
- **Рекомендация:** проверить `site/data/videos.json` и рендер фолбэка в `site/videos.html` — убедиться, что у всех 55 записей рендерится `<img>` с `v.thumb` (если у одной карточки нет `<img>`, добавить).

### Улучшение № 2 (sloplint WARN): `measure 44ch` в `site/styles.css`
- **Где:** `site/styles.css`, строка ~502 (`.section-head p`)
- **Сообщение `sloplint.mjs`:** `WARN 25 :502 measure 44ch on .section-head p (45-75ch range)`
- **Рекомендация:** заменить `44ch` на `46ch` (уберёт 1 из 4 WARN без визуального вреда).

### Остальные 3 WARN в `sloplint.mjs` (оценка — НЕ ломать!)
1. `site/styles.css:1` — `2 container widths on one page (1080, 1440px)`: допустимо для editorial-макета с полноширинной галереей/картой.
2. `site/history.html:1` — `506 visible words on the page (450 at most)`: летопись посёлка намеренно содержит документальные факты и устную память — текст не резать.
3. `site/guide.html:46` — `two filled buttons side by side in the hero`: возрастные вкладки путеводителя (`0 до 6`, `7 до 17`), часть функционала.

---

## 3. Итог

Критических багов, 404-ошибок по ресурсам, поломок вёрстки или консольных ошибок ни локально, ни на живом GitHub Pages не обнаружено. После применения правок из `research/swarm_w3_photo_audit.json` и 2 точечных пунктов выше портал готов к финальной перепроверке и пушу.
