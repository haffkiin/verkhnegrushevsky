# AGENTS.md — Инструкция для агентов и контрибьюторов

Рабочая папка: `c:\Users\haffkin\Documents\верхнегрушевский`.  
Портал: **п. Верхнегрушевский** (Октябрьский район, Ростовская область, индекс 346490; бывш. центральная усадьба совхоза № 10).  
Дата актуализации: **22 декабря 2026 года**.

---

## 1. Главные запреты и принципы достоверности

1. **Запрет на выдуманные факты:** никогда не придумывай даты, адреса, фамилии, телефоны, расписания, численность населения, ссылки, архивные кадры или подписи. Если данных нет в проверенных файлах/источниках — честно пиши «требует проверки» или «отмечено со слов жителей».
2. **Не путать населённые пункты:** исключать **ст. Грушевская** (Аксайский район) и **х. Яново-Грушевский** (Октябрьский район).
3. **Запрещённая внешняя зона:** никогда не открывать и не изменять папки ролки в Obsidian (`d:\Obsidian\...`).
4. **Разделение правды и устной памяти:** документально подтверждённые факты (архивы, реестры, СМИ, паспорта МО) и устные рассказы старожилов (например, о молочном комбинате или пулях на бугру) всегда размещаются в разных блоках с явной пометкой статуса.
5. **Обязательная дедупликация и анти-ИИ-слоп:** в `site/assets/photos/` допускаются только реальные живые фотографии (`>= 320px`, `>= 10 КБ`, соотношение сторон `<= 3.2:1`). Никаких нейрогенераций, открыток, памяток, инфографики, клипарта и логотипов.

---

## 2. Структура проекта

```text
верхнегрушевский/
├── site/                    # Статический сайт (публикуется на GitHub Pages)
│   ├── index.html           # Главная страница-альманах
│   ├── history.html         # Летопись, здания совхоза № 10, 1943 г., устная память
│   ├── archive.html         # Фотоархив (1 009 уникальных живых фото, WebP-превью, 141 AI-апскейл)
│   ├── videos.html          # Видеоархив (60 роликов: 57 VK MP4 + 3 YouTube; VK/YouTube iframe на Pages)
│   ├── school.html          # Витрина МБОУ СОШ № 33 им. Н. П. Ксагорариса (297 ссылок)
│   ├── guide.html           # Путеводитель 0–100, службы, OSM-карта, Тетрадь памяти
│   ├── tokens.css           # Дизайн-токены Solstice (:root)
│   ├── base.css             # Базовая типографика и сброс
│   ├── styles.css           # Основной стиль (Hallmark editorial)
│   ├── js/
│   │   ├── shared.js        # Навигация, погода Open-Meteo, TTS, общие утилиты
│   │   └── map.js           # Интерактивная векторная карта OpenStreetMap
│   ├── data/                # Единые JSON-датасеты сайта
│   │   ├── photos.json      # 1 009 записей (с полем thumb)
│   │   ├── videos.json      # 60 записей (57 локальных MP4 + 3 YouTube)
│   │   ├── search_index.json# 1 476 записей сквозного поиска (Ctrl+K)
│   │   ├── news.json        # 68 событий
│   │   ├── school_links.json# 297 ссылок zwonok.ucoz.ru
│   │   └── map_data.json    # Векторы OSM (дороги, здания, водотоки, POI)
│   └── assets/
│       ├── photos/          # Оригиналы 1 009 фото + hero-1..3.webp (1920px)
│       ├── thumbs/          # 1 009 лёгких WebP-превью (480px, ~29 КБ)
│       ├── photos_upscaled/ # 141 чистый AI-апскейл Real-ESRGAN (x4plus, RTX 4060)
│       └── videos/          # 60 JPG-постеров (+ 57 локальных .mp4, исключённых из Git)
├── scripts/                 # Пайплайн сбора, очистки, апскейла и проверок (72 скрипта)
├── research/                # Сырые выгрузки, паспорта, отчёты роя (swarm_*.json/.md)
├── tools/realesrgan/        # Локальный Real-ESRGAN NCNN Vulkan (исключён из Git)
├── .github/workflows/       # GitHub Pages workflow
├── SOURCES.md               # Реестр источников и расхождений
├── ROADMAP_30_DAYS.md       # План развития на 30 дней
├── SPEC.md                  # Актуальная спецификация v2
├── SPEC-ALL.md              # Полная мастер-спецификация схем и скриптов
└── PROGRESS.md              # Хронологический журнал всех этапов
```

---

## 3. Ключевые роли скриптов (`scripts/`)

| Скрипт | Назначение |
| --- | --- |
| `serve.py 4173` | Локальный HTTP-сервер (`http://127.0.0.1:4173/`) для корректной загрузки JSON и локальных MP4 |
| `update_all.py` | Сводное обновление основных источников данных |
| `build_categorized_archive.py` | Сборка `site/data/photos.json` с категориями, годами и слиянием `research/swarm_new_photos.json` |
| `apply_perceptual_dedup.py` | Перцептивная дедупликация с сохранением снимка наибольшего разрешения |
| `purge_non_photos.py` / `purge_bee_flagged.py` | Удаление инфографики, открыток, памяток и клипарта |
| `upscale_lowres_gpu.py` | Генерация AI-апскейлов Real-ESRGAN (`realesrgan-x4plus` на RTX 4060) в `site/assets/photos_upscaled/` |
| `clean_punctuation.py` | Очистка запрещённых длинных/коротких тире (`—`, `–`) в HTML |
| `verify_assets.py` | Главная проверка целостности (фото, апскейлы, видео, ссылки, новости, 0 тире в HTML) |
| `visual_check.py` | Playwright/Chrome-проверка 6 страниц на `1280x800`, `1440x900`, `375x812` + скриншоты |

---

## 4. Правила Hallmark Floor (обязательны для любого PR/правки)

1. **Ни одного длинного или короткого тире (`—`, `–`) в видимом HTML** во всех 6 страницах (`index.html`, `history.html`, `archive.html`, `videos.html`, `school.html`, `guide.html`).
2. **Никакого `transition: all`** в CSS — анимировать только конкретные свойства.
3. **Никаких raw hex-цветов вне `:root` токенов** (`site/tokens.css`).
4. **Линтер обязан проходить с `0 FAIL`:**
   ```powershell
   node C:\Users\haffkin\.gemini\config\skills\hallmark\scripts\sloplint.mjs site/index.html site/history.html site/archive.html site/videos.html site/school.html site/guide.html site/styles.css --genre editorial
   ```

---

## 5. Обязательный чеклист верификации перед коммитом / пушем

```powershell
# 1. Целостность ассетов, JSON и отсутствие тире в HTML
python -u scripts/verify_assets.py

# 2. Hallmark Floor линтер (ожидается exit 0, 0 FAIL)
node C:\Users\haffkin\.gemini\config\skills\hallmark\scripts\sloplint.mjs site/index.html site/history.html site/archive.html site/videos.html site/school.html site/guide.html site/styles.css --genre editorial

# 3. Визуальная и интерактивная проверка в браузере (overflow: false, broken_imgs: [])
python -u scripts/visual_check.py
```

При публикации на GitHub / GitHub Pages обязательно проверять `.gitignore`: `tools/`, `scratch/`, `site/assets/videos/*.mp4`, `site/assets/videos/*.info.json` и `research/*.html` не попадают в репозиторий (лимит GitHub 100 МБ/файл и GitHub Pages 1 ГБ).
