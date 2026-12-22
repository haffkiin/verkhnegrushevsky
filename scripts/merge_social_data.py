"""Merge verified VK (vk.ru/ssh33) and Telegram (t.me/octobdonland) photos and 2026 events
into site/data/photos.json and site/data/news.json cleanly with deduplication.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
DATA_DIR = ROOT / "site" / "data"

# 1. Merge photos into site/data/photos.json
photos = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
# Remove any previous tg-/vk- entries so script is idempotent
photos = [p for p in photos if not p["id"].startswith(("ph-vk-", "ph-tg-"))]

new_photos = [
    {
        "id": "ph-vk-cover",
        "file": "assets/photos/vk-ssh33-cover-087c418f.jpg",
        "width": 1920,
        "height": 768,
        "bytes": (ROOT / "site/assets/photos/vk-ssh33-cover-087c418f.jpg").stat().st_size,
        "title": "Официальная обложка сообщества МБОУ СОШ № 33 им. Н. П. Ксагорариса (ВК)",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "2026",
        "category": "archive",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/ssh33",
        "source_url": "https://vk.ru/ssh33",
        "caption_note": "Обложка группы МБОУ СОШ № 33 им. ветерана ВОВ Н. П. Ксагорариса (365 подписчиков, 2 148 записей на 22.12.2026).",
        "verified_caption": True,
    },
    {
        "id": "ph-tg-health-20261126-1",
        "file": "assets/photos/tg-20261126-1-3c5366e2.jpg",
        "width": 800,
        "height": 800,
        "bytes": (ROOT / "site/assets/photos/tg-20261126-1-3c5366e2.jpg").stat().st_size,
        "title": "День здоровья в п. Верхнегрушевский: передвижной маммограф у ФАПа",
        "album": "Новости района 2026 (Telegram)",
        "date": "26.11.2026",
        "category": "village",
        "source_site": "t.me/octobdonland",
        "source_page": "https://t.me/octobdonland/19187",
        "source_url": "https://t.me/octobdonland/19187",
        "caption_note": "26 ноября 2026 года: маммографическая установка приняла 20 пациенток прямо в посёлке.",
        "verified_caption": True,
    },
    {
        "id": "ph-tg-health-20261126-2",
        "file": "assets/photos/tg-20261126-2-61189975.jpg",
        "width": 800,
        "height": 800,
        "bytes": (ROOT / "site/assets/photos/tg-20261126-2-61189975.jpg").stat().st_size,
        "title": "Приём врача-терапевта ЦРБ в ФАПе п. Верхнегрушевский",
        "album": "Новости района 2026 (Telegram)",
        "date": "26.11.2026",
        "category": "village",
        "source_site": "t.me/octobdonland",
        "source_page": "https://t.me/octobdonland/19187",
        "source_url": "https://t.me/octobdonland/19187",
        "caption_note": "26 ноября 2026 года: терапевт осмотрел 27 жителей (ранее 16 июля 2026 года — 31 житель и 16 ЭКГ).",
        "verified_caption": True,
    },
    {
        "id": "ph-tg-water-20260806",
        "file": "assets/photos/tg-20260806-1-96cf157e.jpg",
        "width": 800,
        "height": 800,
        "bytes": (ROOT / "site/assets/photos/tg-20260806-1-96cf157e.jpg").stat().st_size,
        "title": "Пер. Зелёный в п. Верхнегрушевский (ремонт водопровода)",
        "album": "Новости района 2026 (Telegram)",
        "date": "06.08.2026",
        "category": "village",
        "source_site": "t.me/octobdonland",
        "source_page": "https://t.me/octobdonland/18704",
        "source_url": "https://t.me/octobdonland/18704",
        "caption_note": "Устранение порыва на водопроводной линии по пер. Зелёному (август 2026 года).",
        "verified_caption": True,
    },
    {
        "id": "ph-tg-water-20260709",
        "file": "assets/photos/tg-20260709-1-02df793e.jpg",
        "width": 800,
        "height": 800,
        "bytes": (ROOT / "site/assets/photos/tg-20260709-1-02df793e.jpg").stat().st_size,
        "title": "Замена 90 метров водовода на ул. Короткой в п. Верхнегрушевский",
        "album": "Новости района 2026 (Telegram)",
        "date": "09.07.2026",
        "category": "village",
        "source_site": "t.me/octobdonland",
        "source_page": "https://t.me/octobdonland/18309",
        "source_url": "https://t.me/octobdonland/18309",
        "caption_note": "Работы филиала ГУП РО УРСВ «Октябрьский» (прокол 18 м под асфальтом и траншея 75 м).",
        "verified_caption": True,
    },
    {
        "id": "ph-vk-dedmoroz-2026",
        "file": "assets/photos/vk-ssh33-2148-1-7b2468ac.jpg",
        "width": 1024,
        "height": 682,
        "bytes": (ROOT / "site/assets/photos/vk-ssh33-2148-1-7b2468ac.jpg").stat().st_size,
        "title": "Карточка акции «Российский детский Дед Мороз» (поздравление ФАПа)",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "12.2026",
        "category": "archive",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2148",
        "source_url": "https://vk.ru/wall-211382737_2148",
        "caption_note": "Иллюстрация из поста школы № 33 о поздравлении сотрудников ФАПа п. Верхнегрушевский с наступающим 2027 годом.",
        "verified_caption": True,
    },
    {
        "id": "ph-vk-windows-2026",
        "file": "assets/photos/vk-ssh33-2140-1-9e58cf48.jpg",
        "width": 960,
        "height": 635,
        "bytes": (ROOT / "site/assets/photos/vk-ssh33-2140-1-9e58cf48.jpg").stat().st_size,
        "title": "Карточка акции «Новогодние окна» в школе № 33",
        "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
        "date": "16.12.2026",
        "category": "archive",
        "source_site": "vk.ru/ssh33",
        "source_page": "https://vk.ru/wall-211382737_2140",
        "source_url": "https://vk.ru/wall-211382737_2140",
        "caption_note": "Информационная карточка из поста МБОУ СОШ № 33 им. Н. П. Ксагорариса во ВКонтакте.",
        "verified_caption": True,
    },
]

# Keep Wikimedia landscapes first, then fresh 2026 village photos, then archive!
merged_photos = photos[:2] + new_photos + photos[2:]
(DATA_DIR / "photos.json").write_text(json.dumps(merged_photos, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"photos.json updated: {len(merged_photos)} total ({sum(1 for p in merged_photos if p.get('verified_caption'))} verified captions)")

# 2. Merge verified 2026 VK/TG/MAX events into site/data/news.json
news = json.loads((DATA_DIR / "news.json").read_text(encoding="utf-8"))
fresh_events = [
    {
        "date": "22.12.2026",
        "title": "Акция «Российский детский Дед Мороз»: ученики школы № 33 поздравили сотрудников ФАПа п. Верхнегрушевский",
        "source": "vk.ru/ssh33",
        "url": "https://vk.ru/wall-211382737_2148",
        "scope": "Школа № 33 и ФАП",
    },
    {
        "date": "16.12.2026",
        "title": "Учащиеся МБОУ СОШ № 33 приняли участие в акции «Новогодние окна»",
        "source": "vk.ru/ssh33",
        "url": "https://vk.ru/wall-211382737_2140",
        "scope": "Школа № 33",
    },
    {
        "date": "26.11.2026",
        "title": "День здоровья в п. Верхнегрушевский: терапевт осмотрел 27 человек, маммограф принял 20 пациенток",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/19187",
        "scope": "Посёлок Верхнегрушевский",
    },
    {
        "date": "13.11.2026",
        "title": "Главой Коммунарского сельского поселения назначен Алексей Точеный (сменил Ольгу Безрукавую)",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/19138",
        "scope": "Коммунарское поселение",
    },
    {
        "date": "01.10.2026",
        "title": "Официальные каналы 12 поселений Октябрьского района (включая Коммунарское) открыты в MAX",
        "source": "t.me/octobdonland",
        "url": "https://max.ru/id6125023692_gos",
        "scope": "Коммунарское поселение",
    },
    {
        "date": "01.09.2026",
        "title": "Прямой эфир главы района: в детском саду № 22 п. Верхнегрушевский отремонтирована канализация и колодцы",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18957",
        "scope": "Посёлок Верхнегрушевский",
    },
    {
        "date": "06.08.2026",
        "title": "Устранён аварийный порыв водопроводной линии по пер. Зелёному",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18704",
        "scope": "ЖКХ",
    },
    {
        "date": "27.07.2026",
        "title": "Устранена утечка в водопроводном колодце на ул. Новой",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18596",
        "scope": "ЖКХ",
    },
    {
        "date": "16.07.2026",
        "title": "Выездной приём ЦРБ «Малые хутора»: 31 житель осмотрен, 16 выполнена ЭКГ",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18442",
        "scope": "Посёлок Верхнегрушевский",
    },
    {
        "date": "13.07.2026",
        "title": "Двухдневный марш-бросок «Донские горизонты» юнармейцев прошёл к п. Верхнегрушевский (>12 км)",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18388",
        "scope": "Память и спорт",
    },
    {
        "date": "10.07.2026",
        "title": "Юнармейскому отряду школы № 33 «Юный патриот им. А. К. Гургеняна» рассмотрен вопрос обновления инвентаря",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18323",
        "scope": "Школа № 33",
    },
    {
        "date": "09.07.2026",
        "title": "Заменён аварийный участок водовода протяжённостью 90 м на ул. Короткой",
        "source": "t.me/octobdonland",
        "url": "https://t.me/octobdonland/18309",
        "scope": "ЖКХ",
    },
]

seen = set()
merged_news = []
for it in fresh_events + news:
    k = it["title"].strip().lower()[:60]
    if k not in seen:
        seen.add(k)
        merged_news.append(it)
(DATA_DIR / "news.json").write_text(json.dumps(merged_news, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"news.json updated: {len(merged_news)} total events")
