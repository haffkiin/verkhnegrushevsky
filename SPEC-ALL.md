# SPEC-ALL.md — Полная мастер-спецификация портала «Верхнегрушевский»

Дата фиксации среза: **22 декабря 2026 года**.  
Документ сводит воедино все источники данных, точные схемы JSON, полный реестр скриптов `scripts/`, подтверждённые метрики и честные пробелы на следующий месяц.

---

## 1. Подтверждённые источники данных

1. **`https://zwonok.ucoz.ru/`** — официальный сайт МБОУ СОШ № 33 им. Н. П. Ксагорариса (39 ключевых страниц, история с 1949 г., гимн, численность, 297 ссылок, архив фото 2012–2026 гг.).
2. **`http://www.kommunarskoe.ru/` + Паспорт МО 2025 (`passport_0.doc`)** — официальная краеведческая справка о совхозе № 10, адреса учреждений, численность 1 389 чел. на 01.01.2025, 410 домовладений, газификация 81 %, 193 ученика СОШ № 33, 65 детей д/с № 22.
3. **`https://t.me/kommunarskoe_sp`** — Администрация Коммунарского СП (1 221+ просканированный пост, фото часовни, стройки сквера «Семейный», обелиска ВОВ 2022/2026, «Точки роста», отчётные собрания с упоминанием ул. Весовая).
4. **`https://t.me/octobdonland`** — Администрация Октябрьского района (1 531+ пост, сквер «Семейный», обелиск ВОВ 2025, «Семейная зарница», «Зарница 2.0», День здоровья и маммограф).
5. **`https://vk.ru/ssh33` (`gid=211382737`)** — школа № 33 (55 видео/клипов с `vkvideo.ru/@ssh33` и стены; живые фото со стены).
6. **Прочие соцсети и порталы:** `vk.ru/public212596723` (Коммунарское СП), `vk.ru/public211826121` (Молодёжь СП), `vk.ru/public217173712` (д/с № 22 «Солнышко»), `vk.ru/public216890469` (отряд «Юный Патриот»), `shahteparh.ru` (часовня, освящение купола, +24 фото в волне роя), `ok.ru/group/70000001030288`.
7. **OpenStreetMap (Overpass API `maps.mail.ru`)** — 4 184 исходных элемента; после обработки 65 дорог (18 именованных улиц), 83 здания, 15 водотоков, пруд, 7 POI.
8. **Википедия / Wikimedia Commons / WarHeroes / Донской временник / библиотеки:** статьи «Верхнегрушевский», «Чернышова, Александра Ивановна», «Грушевка (приток Тузлова)», `lib-kamenolomni.ru`, `obr-octob.ru`, `donvrem.dspl.ru`, `selvest.ru`, `pamyat-naroda.ru`, `selhozproizvoditeli.ru`, `nashtransport.ru`.
9. **Open-Meteo API** — живая погода по координатам `47.5961, 40.1547` (с офлайн-фолбэком).
10. **Отчёты роя (Волна 1):** `research/swarm_infra_2026.json/.md`, `research/swarm_history_deep.json/.md`, `research/swarm_new_photos.json`.

---

## 2. Схемы датасетов (`site/data/`)

### `photos.json` (822 записи, 152 с AI-апскейлом, 66 `verified_caption: true`)
Поля каждой записи:
`id`, `file`, `title`, `album`, `category`, `date`, `source_site`, `source_page`, `source_url`, `caption_note`, `verified_caption`, `width`, `height`, `year`, `year_label`, `upscaled_file`, `upscaled_width`, `upscaled_height`.

Распределение по 9 категориям:
`school` (`395`), `activities` (`129`), `monument` (`79`), `village` (`63`), `kindergarten` (`62`), `subbotnik` (`38`), `shops` (`32`), `health` (`19`), `archive` (`5`).

Распределение по `year_label`:
`2026` (`309`), `Год уточняется` (`190`), `2024` (`175`), `2025` (`89`), `2023` (`23`), `2022` (`16`), `2015` (`10`), `2014` (`6`), `XX век` (`3`), `2012` (`1`).

### `videos.json` (55 записей: 51 `video` + 4 `clip`, локальный объём `1 040,6 МБ`)
Поля: `id`, `kind`, `title`, `duration`, `source_url`, `source_site`, `file`, `thumb`, `size_mb`, `date`.

### `news.json` (68 записей)
Поля: `date`, `title`, `source`, `url`, `scope`.

### `school_links.json` (297 записей)
Поля: `label`, `url`, `group`.

### `map_data.json` (11 верхнеуровневых ключей)
`source`, `bbox` (`4`), `size` (`2`), `boundary` (`2`), `landuses` (`4`), `waters` (`1`), `waterways` (`15`), `railways` (`0`), `roads` (`65`), `buildings` (`83`), `pois` (`7`).

---

## 3. Полная таблица скриптов (`scripts/`, 72 файла)

| Группа | Скрипты | Назначение |
| --- | --- | --- |
| **Сбор и парсинг сайтов** | `crawl_all.py`, `crawl_all_zwonok_index_photos.py`, `check_zwonok_remaining.py`, `harvest_zwonok_deep.py`, `harvest_zwonok_json_and_albums.py`, `harvest_passport_and_tg2025.py`, `get_passport.py`, `download_passports.py`, `parse_passport_doc.py`, `inspect_passport_body.py`, `inspect_sources.py`, `resolve_max_and_tg.py`, `extract_content.py` | Выкачка `zwonok.ucoz.ru`, `kommunarskoe.ru`, паспортов МО, Wikipedia, OSM Overpass |
| **Сбор Telegram** | `harvest_tg_kommunarskoe.py`, `harvest_tg_deep_2022_2025.py`, `harvest_tg_ksp_older.py`, `harvest_tg_octob_2023_2025.py`, `download_tg_ksp.py`, `download_tg_ksp_older.py`, `download_tg_round2.py`, `download_all_tg_extras.py`, `peek_deep_tg.py` | Сканирование постов и загрузка фото из `t.me/kommunarskoe_sp` и `t.me/octobdonland` |
| **Сбор VK (фото и видео)** | `crawl_vk_tg.py`, `harvest_social.py`, `harvest_vk_widgets_deep.py`, `download_vk_batch_file.py`, `download_vk_browser_photos.py`, `download_vk_ds22_80.py`, `download_vk_patriot_ssh33.py`, `download_vk_round2_final.py`, `download_vk_widget_photos.py`, `download_ssh33_videos.py`, `download_ssh33_wall_videos.py`, `extract_b1.py`, `extract_vk_json.py`, `recover_b1_from_sublog.py`, `patch_vk_browser_data.py`, `list_b1_posts.py`, `test_vk_offset_and_zwonok.py`, `test_wall_videos.py`, `check_env_and_ssh33.py`, `debug_vk_widget_post.py`, `inspect_vk_html.py`, `inspect_vk_widget_format.py`, `peek_widget_more.py`, `probe_vk_widgets.py` | Выкачка стен, виджетов и всех 55 видео/клипов VK |
| **Очистка, дедуп и категоризация** | `build_data.py`, `build_categorized_archive.py`, `merge_social_data.py`, `merge_round2_data.py`, `merge_vk_r2_final.py`, `enrich_photos_and_news.py`, `enrich_zwonok_titles_and_cats.py`, `map_zwonok_years_and_titles.py`, `fix_11_titles.py`, `fix_zhukov_cap.py`, `dedup_perceptual.py`, `apply_perceptual_dedup.py`, `detect_graphics_and_slop.py`, `audit_archive_quality.py`, `audit_slop_photos.py`, `purge_non_photos.py`, `purge_bee_flagged.py`, `make_contact_sheets.py`, `inspect_photos.py`, `download_photos.py`, `list_verified_and_streets.py` | Сборка единого `photos.json`, удаление открыток/инфографики/ИИ-слопа, перцептивная дедупликация |
| **AI-апскейл** | `upscale_lowres_gpu.py` | Real-ESRGAN `realesrgan-x4plus` на RTX 4060 для кадров `<= 720px` и Старого архива |
| **Утилиты и верификация** | `serve.py`, `update_all.py`, `clean_punctuation.py`, `verify_assets.py`, `visual_check.py` | Локальный сервер, очистка тире, проверка ссылок/ассетов, Playwright-скриншоты |

---

## 4. Честные пробелы (на следующий заход)

1. **Закрытые альбомы `vk.ru/ssh33`:** недоступны настройками приватности ВК (стена, видео и клипы открыты).
2. **`ok.ru/group/70000001030288`:** подтверждён в паспорте МО 2025, ещё не выкачан.
3. **Подлинные советские снимки совхоза № 10 (1936–1987):** нужны сканы из краеведческого музея МБОУ СОШ № 33 и личных альбомов старожилов.
4. **Архивная проверка устных свидетельств:** запросы в школьный музей СОШ № 33, журналы боевых действий 40-й гв. сд / 119-го гв. сп / 258-й сд / 315-й сд (`pamyat-naroda.ru`) за 10–15.02.1943, ОБД «Мемориал» и фонды ГАРО/ЦДНИРО (1943–1946 гг., сбор латунных гильз и сельпо).
5. **Инфраструктурные уточнения:** официального подтверждения закрытия/выездного режима Почты `346490` и фамилии фельдшера Степаненко в открытых реестрах нет (требуется очное уточнение в администрации Коммунарского СП / Октябрьской ЦРБ).
6. **Анти-бот сайты:** `selvest.ru`, `don24.ru` и `octobdonland.ru` периодически закрыты anti-bot challenge; обход не выполнялся.

---

## 5. План развития на месяц

Подробная понедельная разбивка хранится в [`ROADMAP_30_DAYS.md`](ROADMAP_30_DAYS.md):
- **Неделя 1:** ручная довыверка подписей `verified_caption` (сейчас 66 из 822), расписание электричек СКППК по платформе «Совхоз-10» и автобуса № 412.
- **Неделя 2:** добор краеведческих материалов (директора школы 1981–1985, статьи о Чернышовой и «Донской Ниве»), страница «Память и герои».
- **Неделя 3:** расширение викторины до 20 вопросов, игра по карте улиц, printable-версия для старшего поколения, PWA/офлайн-режим (Service Worker).
- **Неделя 4:** оптимизация изображений в WebP при сохранении оригиналов, проверка внешних ссылок на 404, выпуск юбилейного сборника «Верхнегрушевский — 90 лет (1936–2026)».
