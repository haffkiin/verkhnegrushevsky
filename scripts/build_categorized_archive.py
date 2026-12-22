"""Build a unified, deduplicated, 9-category, year-indexed photo archive (site/data/photos.json)."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
PHOTOS_OUT = ROOT / "site" / "data" / "photos.json"

CATEGORIES = [
    ("school", "Школа"),
    ("kindergarten", "Садик"),
    ("health", "Больница и ФАП"),
    ("shops", "Магазины и инфраструктура"),
    ("activities", "Активности"),
    ("monument", "Памятник и часовня"),
    ("subbotnik", "Субботники"),
    ("village", "Сквер и посёлок"),
    ("archive", "Архив и документы"),
]

IRRELEVANT_SUBSTR = [
    "яново-грушев",
    "коротко о главных событиях",
    "новошахтинск",
    "бессергенев",
    "кривянск",
    "ул. горького",
    "переулок шоссейный",
    "двойняшки",
    "королевской двойни",
    "чернобыль",
    "ярмарка трудоустройства",
    "телефон доверия",
    "госюробюро",
    "зарплате в конверте",
    "мошенник",
    "бпла",
    "детский сад №25",
    "детского сада №25",
    "д/с №25",
    "марьевка",
    "персиановск",
    "заплавск",
    "казачьи лагери",
    "керчик",
    "алексеевка",
    "яндекс",
    "ростовская аэс",
]

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def extract_year(date_str: str, *texts: str):
    blob = " ".join([date_str or "", *texts])
    # Exact YYYY-MM-DD or DD.MM.YYYY
    m = re.search(r'\b(20[12]\d)-\d{2}-\d{2}\b', blob)
    if m:
        return int(m.group(1)), m.group(1)
    m = re.search(r'\b\d{2}\.\d{2}\.(20[12]\d)\b', blob)
    if m:
        return int(m.group(1)), m.group(1)
    m = re.search(r'\b(19[3-9]\d)\b', blob)
    if m:
        y = int(m.group(1))
        if y == 1937 and "1937–2012" in blob or "1937-2012" in blob:
            return 2012, "2012"
        return y, "XX век"
    if "xx век" in blob.lower() or "ранние годы" in blob.lower() or "вторая половина xx" in blob.lower():
        return 1970, "XX век"
    # Any year 2010..2026 in title/date/url
    years = [int(y) for y in re.findall(r'\b(20(?:1\d|2[0-6]))\b', blob)]
    if years:
        y = max(years)
        return y, str(y)
    # 201X in zwonok url slug like _2014_
    m2 = re.search(r'[_/-](20(?:1\d|2[0-6]))[_/-]', blob)
    if m2:
        return int(m2.group(1)), m2.group(1)
    return None, "Год уточняется"

def classify(item: dict) -> str:
    fn = (item.get("file") or "").lower()
    txt = " ".join([
        item.get("title") or "",
        item.get("album") or "",
        item.get("caption_note") or "",
        item.get("source_page") or "",
        item.get("source_site") or "",
    ]).lower()

    # Preserve manually verified archive/health/kindergarten overrides cleanly
    if "ds22" in fn or "public217173712" in txt or any(k in txt for k in ["д/с № 22", "д/с №22", "детский сад № 22", "детский сад №22", "детсад № 22", "солнышко", "группа «капельки»", "группа «теремок»", "группа «звёздочки»", "группа «звездочки»"]):
        return "kindergarten"

    if any(k in txt for k in ["генплан", "паспорт объекта", "инфографика", "карточка «", "карточка акции", "госуслуги моя школа", "моя школа», лист", "официальная обложка", "афиша субботника", "стенд «наши учителя»", "архивное фото учителей", "архивное фото педагогов", "памятк", "требуется разнорабочий"]):
        return "archive"

    if any(k in txt for k in ["фап", "маммограф", "день здоровья", "терапевт", "больниц", "црб", "медсестр", "степаненко", "первой медицинской", "медицин", "привив", "вакцин", "врач", "обж в средствах защиты"]):
        return "health"

    if any(k in txt for k in ["субботник", "древонасад", "посадка деревьев", "посадка саженцев", "высаживают", "высадка", "озеленение", "уборка территории", "убирает плитку", "убирают газоны", "наводят порядок", "наводит порядок", "месячник чистоты", "чистый берег", "чистка стелы", "подметание постамента"]):
        return "subbotnik"

    if any(k in txt for k in ["обелиск", "памятник", "часовн", "могил", "мемориал", "доска", "доску", "бондар", "гургенян", "скрибцов", "касьянов", "свеча памяти", "9 мая", "день победы", "80-летие победы", "79-летие победы", "дон помнит", "велотур «дорога памяти»", "бессмертный полк", "героев отечества", "поход «донские горизонты»", "юнарм", "урок мужества", "вечная память", "возложение", "поздравь воина", "защитник"]):
        # Exclude pure sports/hikes unless memorial
        if ("поход отряда «юный патриот" in txt or "поход «юный патриот" in txt) and "памятник" not in txt:
            return "activities"
        return "monument"

    if any(k in txt for k in ["магазин", "дима", "ozon", "пвз", "водовод", "водопровод", "водоснаб", "отключение воды", "дорог", "весовой", "коротк", "пер. зелёный", "пер. зеленый", "ул. новая", "асфальт", "автобус", "маршрут № 412", "совхоз-10", "платформ", "почт", "346490", "сход граждан", "жкх", "отоплени", "канализац", "переезд", "электроснаб", "освещени", "ремонт кровли", "ваканс"]):
        return "shops"

    if any(k in txt for k in ["сквер", "семейный", "семейном", "река грушевка", "каменоломни", "сельский клуб", "дом культуры", "сдк", "стройплощадка", "строительство сквера", "укладка тротуарной", "экскаватор", "планерка на стройке", "выездное совещание минжкх", "зоны отдыха", "детская площадка сквера", "свято-михайловский"]):
        return "village"

    if any(k in txt for k in ["поход", "лагерь", "экоград", "зарниц", "спорт", "кросс", "футбол", "волейбол", "шахмат", "спартакиад", "пожарно-приклад", "конкурс", "олимпиад", "фестиваль", "смотр строя", "концерт", "праздник", "дед мороз", "новый год", "новогодн", "маслениц", "викторин", "юид", "next", "флешмоб", "квест", "эстафет", "велотур", "командные игры", "мастерская", "цветик", "день россии", "день матери", "8 марта", "23 февраля", "акция", "ты не один", "рисунок", "поездк", "экскурси", "театр", "квн", "выставк", "поздравлен", "день знаний", "выпускной", "последний звонок"]):
        return "activities"

    if any(k in txt for k in ["архивн", "xx век", "советск", "истори"]):
        return "archive"

    # Check zwonok/ssh33 default
    if any(k in txt for k in ["zwonok", "сош", "школ", "точка роста", "урок", "учител", "1 сентября", "столов", "фойе", "фасад", "вход", "класс", "образован", "питани", "библиотек", "экзамен", "егэ", "огэ", "разговоры о важном", "музей", "ученик"]):
        return "school"

    return "village"

def clean_title(raw: str, fallback: str) -> str:
    t = re.sub(r'\s+', ' ', (raw or "")).strip()
    t = re.sub(r'^https?://\S+$', '', t).strip()
    t = re.sub(r'[—–]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    if not t or len(t) < 4 or t.lower().startswith("просмотры:"):
        return fallback
    return t[:140]

def main():
    records = []
    seen_files = set()
    seen_sha = set()

    def try_add(rec: dict, check_irrelevant: bool = False):
        rel_file = rec.get("file", "").replace("\\", "/")
        if not rel_file or rel_file in seen_files:
            return False
        fp = ROOT / "site" / rel_file
        if not fp.exists() or fp.stat().st_size < 8000:
            return False
        if check_irrelevant:
            blob = " ".join([rec.get("title", ""), rec.get("caption_note", ""), rec.get("album", "")]).lower()
            if any(bad in blob for bad in IRRELEVANT_SUBSTR):
                return False
            # Also require explicit Verkhnegrushevsky / School 33 / DS 22 / Semeyny / Kommunarskoe anchor for district TG posts
            if rec.get("source_site") == "t.me/octobdonland":
                if not any(ok in blob for ok in ["верхнегруш", "сош № 33", "сош №33", "сош 33", "школа № 33", "школы № 33", "школы №33", "ксагорарис", "совхоз-10", "совхоз 10", "семейн", "сквер", "№ 22", "№22", "монолит 161", "степаненко", "горбенко", "весов", "коротк", "железнодорож", "донские горизонты", "коммунарск", "маммограф", "фап"]):
                    return False
        sha = sha256_file(fp)
        if sha in seen_sha:
            return False
        seen_files.add(rel_file)
        seen_sha.add(sha)
        yr, yr_label = extract_year(rec.get("date", ""), rec.get("title", ""), rec.get("caption_note", ""), rec.get("source_page", ""), rec.get("album", ""))
        rec["file"] = rel_file
        rec["category"] = classify(rec)
        rec["year"] = yr
        rec["year_label"] = yr_label
        rec["title"] = clean_title(rec.get("title", ""), rec.get("album") or "Снимок посёлка Верхнегрушевский")
        records.append(rec)
        return True

    # 1. Existing curated photos.json (keeps all 75 visually verified captions!)
    if PHOTOS_OUT.exists():
        old = json.loads(PHOTOS_OUT.read_text(encoding="utf-8"))
        for p in old:
            try_add(dict(p), check_irrelevant=False)
    print(f"After existing photos.json: {len(records)}")

    # 2. DS-22 Solnyshko VK batch
    p_ds = ROOT / "research" / "vk_ds22_batch.json"
    if p_ds.exists():
        added = 0
        for i, it in enumerate(json.loads(p_ds.read_text(encoding="utf-8")), 1):
            rec = {
                "id": f"ph-ds22-{i:03d}",
                "file": it["file"],
                "title": it.get("title") or "МБДОУ д/с № 22 «Солнышко»",
                "album": "ВК МБДОУ № 22 Солнышко",
                "date": it.get("date", ""),
                "source_site": "vk.ru/public217173712",
                "source_page": it.get("post_url", "https://vk.ru/public217173712"),
                "source_url": it.get("post_url", "https://vk.ru/public217173712"),
                "caption_note": "Подпись по тексту поста официального сообщества детского сада № 22 «Солнышко» п. Верхнегрушевский.",
                "verified_caption": False,
                "width": it.get("width", 540),
                "height": it.get("height", 405),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After DS-22 VK batch: +{added} -> {len(records)}")

    # 3. VK Portion 2 (Patriot + ssh33) if present
    p_vk2 = ROOT / "research" / "vk_patriot_ssh33_batch.json"
    if p_vk2.exists():
        added = 0
        for i, it in enumerate(json.loads(p_vk2.read_text(encoding="utf-8")), 1):
            rec = {
                "id": f"ph-vkp2-{i:03d}",
                "file": it["file"],
                "title": it.get("title") or it.get("album") or "Фото ВКонтакте",
                "album": it.get("album") or "ВКонтакте школы № 33",
                "date": it.get("date", ""),
                "source_site": it.get("source_site", "vk.ru/ssh33"),
                "source_page": it.get("post_url", "https://vk.ru/ssh33"),
                "source_url": it.get("post_url", "https://vk.ru/ssh33"),
                "caption_note": it.get("caption_note", "Подпись по тексту публикации ВКонтакте."),
                "verified_caption": False,
                "width": it.get("width", 640),
                "height": it.get("height", 480),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After VK Patriot/ssh33 batch: +{added} -> {len(records)}")

    # 3b. VK ssh33 deep wall batches (research/vk_ssh33_wall_b*.json)
    for pf in sorted((ROOT / "research").glob("vk_ssh33_wall_b*.json")):
        added = 0
        tag = pf.stem.replace("vk_ssh33_wall_", "")
        for i, it in enumerate(json.loads(pf.read_text(encoding="utf-8")), 1):
            rec = {
                "id": f"ph-s33{tag}-{i:03d}",
                "file": it["file"],
                "title": it.get("title") or "Фото со стены МБОУ СОШ № 33",
                "album": it.get("album") or "ВКонтакте МБОУ СОШ № 33",
                "date": it.get("date", ""),
                "source_site": it.get("source_site", "vk.ru/ssh33"),
                "source_page": it.get("post_url", "https://vk.ru/ssh33"),
                "source_url": it.get("post_url", "https://vk.ru/ssh33"),
                "caption_note": it.get("caption_note", "Подпись по тексту поста vk.ru/ssh33."),
                "verified_caption": False,
                "width": it.get("width", 1280),
                "height": it.get("height", 960),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After {pf.name}: +{added} -> {len(records)}")

    # 4. TG batches (strictly filtered for village relevance!)
    for rel, tag in [
        ("research/tg_extra_photos.json", "tgx"),
        ("research/tg_deep_2022_2025_photos.json", "tgd"),
        ("research/tg_octob_2023_2025_photos.json", "tgo"),
    ]:
        pf = ROOT / rel
        if not pf.exists():
            continue
        added = 0
        for i, it in enumerate(json.loads(pf.read_text(encoding="utf-8")), 1):
            raw_txt = (it.get("text") or "").replace("\n", " ").strip()
            short = raw_txt[:115].rstrip(" ,.;:")
            if len(raw_txt) > 115:
                short += "…"
            src = it.get("source_site", "t.me/octobdonland")
            alb = "Telegram kommunarskoe_sp" if "kommunarskoe" in src else "Telegram octobdonland"
            rec = {
                "id": f"ph-{tag}-{i:03d}",
                "file": it["file"],
                "title": short or f"Публикация {src}",
                "album": alb,
                "date": it.get("date", ""),
                "source_site": src,
                "source_page": it.get("url", f"https://{src}"),
                "source_url": it.get("url", f"https://{src}"),
                "caption_note": f"Автоматически извлечено из текста поста {src}: {raw_txt[:220]}",
                "verified_caption": False,
                "width": it.get("width", 800),
                "height": it.get("height", 600),
            }
            if try_add(rec, check_irrelevant=True):
                added += 1
        print(f"After {rel}: +{added} -> {len(records)}")

    # 5. Zwonok/Kommunarskoe JSON extra
    p_zk = ROOT / "research" / "zw_km_extra_photos.json"
    if p_zk.exists():
        added = 0
        for i, it in enumerate(json.loads(p_zk.read_text(encoding="utf-8")), 1):
            src = it.get("source_site", "zwonok.ucoz.ru")
            pt = it.get("page_title") or ""
            rec = {
                "id": f"ph-zke-{i:03d}",
                "file": it["file"],
                "title": pt or f"Материал со страницы {src}",
                "album": "Школьный сайт zwonok.ucoz.ru" if "zwonok" in src else "Сайт kommunarskoe.ru",
                "date": "",
                "source_site": src,
                "source_page": it.get("source_page", f"https://{src}/"),
                "source_url": it.get("source_url", f"https://{src}/"),
                "caption_note": f"Подпись по странице-источнику: {it.get('source_page', '')}",
                "verified_caption": False,
                "width": it.get("width", 800),
                "height": it.get("height", 600),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After zw_km_extra_photos.json: +{added} -> {len(records)}")

    # 6. Zwonok deep /index/ crawl (huge batch!)
    p_zi = ROOT / "research" / "zwonok_index_extra_photos.json"
    if p_zi.exists():
        added = 0
        for i, it in enumerate(json.loads(p_zi.read_text(encoding="utf-8")), 1):
            pt = (it.get("page_title") or "").strip()
            alt = (it.get("alt") or "").strip()
            title = alt if (len(alt) >= 6 and not alt.lower().endswith(".jpg")) else (pt or "Страница сайта школы № 33")
            # Derive clean album from page URL or title
            sp = it.get("source_page", "")
            alb = "Школа № 33 (архив страниц)"
            if "tochka" in sp.lower() or "точка роста" in pt.lower():
                alb = "Точка роста (zwonok.ucoz.ru)"
            elif "2026" in sp or "2026" in pt:
                alb = "Школа № 33 (2026)"
            elif "2025" in sp or "2025" in pt:
                alb = "Школа № 33 (2025)"
            elif "2024" in sp or "2024" in pt:
                alb = "Школа № 33 (2024)"
            elif "2014" in sp or "2014" in pt or "2013" in sp or "2012" in sp:
                alb = "Школа № 33 (архив 2012–2015)"
            rec = {
                "id": f"ph-zwi-{i:04d}",
                "file": it["file"],
                "title": title,
                "album": alb,
                "date": "",
                "source_site": "zwonok.ucoz.ru",
                "source_page": sp or "https://zwonok.ucoz.ru/",
                "source_url": it.get("source_url", sp),
                "caption_note": f"Из раздела «{pt}» на сайте МБОУ СОШ № 33 ({sp}).",
                "verified_caption": False,
                "width": it.get("width", 800),
                "height": it.get("height", 600),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After zwonok_index_extra_photos.json: +{added} -> {len(records)}")

    # 7. Swarm media-harvester batch (research/swarm_new_photos.json)
    p_sw = ROOT / "research" / "swarm_new_photos.json"
    if p_sw.exists():
        import html as _html
        added = 0
        for i, it in enumerate(json.loads(p_sw.read_text(encoding="utf-8")), 1):
            raw_title = _html.unescape(it.get("title") or "")
            raw_note = _html.unescape(it.get("caption_note") or "")
            raw_note = re.sub(r'[—–]', ' ', raw_note)
            raw_note = re.sub(r'\s+', ' ', raw_note).strip()
            rec = {
                "id": f"ph-sw-{i:03d}",
                "file": it["file"],
                "title": raw_title or "Снимок посёлка Верхнегрушевский",
                "album": it.get("album") or "Добор 2026",
                "date": it.get("date", ""),
                "source_site": it.get("source_site", ""),
                "source_page": it.get("source_page", ""),
                "source_url": it.get("source_url", it.get("source_page", "")),
                "caption_note": raw_note,
                "verified_caption": False,
                "width": it.get("width", 800),
                "height": it.get("height", 600),
            }
            if try_add(rec, check_irrelevant=False):
                added += 1
        print(f"After swarm_new_photos.json: +{added} -> {len(records)}")

    # Sort default: verified first, then newest year desc, then id
    records.sort(key=lambda r: (
        0 if r.get("verified_caption") else 1,
        -(r["year"] if isinstance(r.get("year"), int) else 0),
        r.get("id", ""),
    ))

    PHOTOS_OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    # Summary stats
    cats = Counter(r["category"] for r in records)
    yrs = Counter(r["year_label"] for r in records)
    ver = sum(1 for r in records if r.get("verified_caption"))
    print(f"\n=== FINAL CATEGORIZED ARCHIVE: {len(records)} UNIQUE PHOTOS ({ver} visually verified) ===")
    print("Categories:")
    for key, label in CATEGORIES:
        print(f"  {key:14s} ({label}): {cats.get(key, 0)}")
    print("Years:")
    for k, v in sorted(yrs.items(), key=lambda x: (x[0] == "Год уточняется", x[0] == "XX век", x[0]), reverse=True):
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
