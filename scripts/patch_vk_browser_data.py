import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "site" / "data"
ps = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
for p in ps:
    if p["id"] == "ph-vk-chapel-2023":
        p["title"] = "Карточка «46 местных инициатив» (в посте упомянута часовня Верхнегрушевского)"
        p["category"] = "archive"
        p["caption_note"] = "Инфографика районной администрации о 46 местных инициативах за 6 месяцев 2023 года; в тексте поста перечислены кладка стен и обустройство часовни в п. Верхнегрушевский. Купол часовни виден на фото обелиска 2026 года."
(DATA_DIR / "photos.json").write_text(json.dumps(ps, ensure_ascii=False, indent=2), encoding="utf-8")

news = json.loads((DATA_DIR / "news.json").read_text(encoding="utf-8"))
extras = [
    {"date": "08.10.2026", "title": "Ремонт 600 м автодороги по ул. Весовая в п. Верхнегрушевский (10,5 млн руб.)", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_17323", "scope": "Дороги"},
    {"date": "06.10.2026", "title": "5-км поход юнармейцев «Юный патриот им. А. К. Гургеняна» и «Орлят России» школы № 33", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_17299", "scope": "Школа № 33"},
    {"date": "18.11.2026", "title": "Выездной семинар руководителей учреждений культуры Октябрьского района в п. Верхнегрушевский", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_17679", "scope": "Культура"},
    {"date": "06.08.2026", "title": "Капремонт кровли, водостоков, отмосток и ограждения д/с № 22 «Солнышко»; ремонт отопления в школе № 33", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_16636", "scope": "Образование"},
    {"date": "13.04.2025", "title": "Официальное открытие сквера «Семейный» в п. Верхнегрушевский", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_12533", "scope": "Благоустройство"},
    {"date": "18.11.2024", "title": "Статус «казачье» присвоен д/с № 22 «Солнышко» и школе № 33 им. Н. П. Ксагорариса", "source": "vk.ru/octobdonland", "url": "https://vk.ru/wall-148361848_11499", "scope": "Образование"},
]
seen = {n["title"].strip().lower()[:55] for n in news}
for e in extras:
    if e["title"].strip().lower()[:55] not in seen:
        news.insert(0, e)
        seen.add(e["title"].strip().lower()[:55])
(DATA_DIR / "news.json").write_text(json.dumps(news, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Updated photos={len(ps)} news={len(news)}")
