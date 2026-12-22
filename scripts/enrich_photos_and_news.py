"""Fetch missing 2024-2026 zwonok pages + add clean captions + Wikimedia images to site/data/photos.json."""
import json
import re
import ssl
import time
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
DATA_DIR = ROOT / "site" / "data"
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        raw = r.read()
        enc = "cp1251" if b"windows-1251" in raw[:5000].lower() else "utf-8"
        return raw.decode(enc, errors="replace"), r.geturl()


def strip_html(html):
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
    html = re.sub(r"</(p|div|li|h[1-6]|tr)>", "\n", html, flags=re.I)
    txt = unescape(re.sub(r"<[^>]+>", " ", html))
    return "\n".join(re.sub(r"\s+", " ", ln).strip() for ln in txt.split("\n") if ln.strip())


def extract_ucoz_main(html):
    m = re.search(r"<!--\s*<body>\s*-->(.*?)<!--\s*</body>\s*-->", html, re.S | re.I)
    return m.group(1) if m else html


# 1. Fetch missing monthly/recent zwonok pages
extra_pages = [
    "/index/tochka_rosta/0-469",
    "/index/rezhim_zanjatij_centra_obrazovanija_tochka_rosta/0-490",
    "/index/sentjabr/0-513",
    "/index/oktjabr/0-515",
    "/index/nojabr/0-516",
    "/index/janvar/0-498",
    "/index/fevral/0-499",
    "/index/mart/0-500",
    "/index/aprel/0-505",
    "/index/janvar/0-520",
    "/index/fevral/0-522",
    "/index/mart/0-524",
    "/index/dekabr/0-544",
    "/index/gia_2026/0-545",
    "/index/akkreditacionnyj_monitoring_2026/0-560",
]
monthly = {}
for p in extra_pages:
    try:
        html, fin = fetch("https://zwonok.ucoz.ru" + p)
        body = extract_ucoz_main(html)
        tm = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        title = re.sub(r"\s+", " ", unescape(tm[0])).strip() if tm else p
        txt = strip_html(body)[:6000]
        imgs = sorted(set(
            ("https://zwonok.ucoz.ru" + s if s.startswith("/") else s)
            for s in re.findall(r'src=["\']([^"\']+\.(?:jpg|jpeg|png))["\']', body, re.I)
            if "/.s/" not in s and "/Banner/" not in s
        ))
        monthly[p] = {"url": fin, "title": title, "text": txt, "images": imgs}
        print(f"[month] {p} chars={len(txt)} imgs={len(imgs)} title={title}")
        time.sleep(0.12)
    except Exception as e:
        print(f"[month ERR] {p}: {e}")

(RESEARCH / "zwonok_monthly.json").write_text(json.dumps(monthly, ensure_ascii=False, indent=2), encoding="utf-8")

# 2. Clean up captions in site/data/photos.json & add Wikimedia Commons real landscapes
ps = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
# Remove any existing wikimedia entries before re-adding
ps = [p for p in ps if p.get("source_site") != "commons.wikimedia.org"]

# Map album titles to clean Russian labels
album_map = {
    "shckola - Фотоальбомы": "Школа и территория",
    "МОУ СОШ №33 - Галерея Центра «Точка роста»": "Центр «Точка роста»",
    "МОУ СОШ №33 - Мероприятия": "Школьные мероприятия и кружки",
    "МОУ СОШ №33 - ЮИД": "Отряд ЮИД «NEXT»",
    "МОУ СОШ №33 - Календарь к 80-й годовщине Победы советского народа в Великой Отечественной Войне 1941-1945.": "Календарь 80-летия Победы",
    "МОУ СОШ №33 - 1 сентября 2014 года": "1 сентября 2014 года",
    "МОУ СОШ №33 - Праздничные мероприятия посвященные 77-летию Ростовской области": "77-летие Ростовской области",
    "Здоровьесберегающие технологии в начальной школе - Фотоальбомы": "Начальная школа: здоровьесбережение",
    "Жизнь школы в фото - Фотоальбомы": "Жизнь школы в фотографиях",
    "МОУ СОШ №33 - Педагогический состав": "Педагогический состав",
    "МОУ СОШ №33 - Акция «Свеча памяти»": "Акция «Свеча памяти»",
    "Культура — Коммунарское сельское поселение": "Культура Коммунарского поселения",
    "Мои фотографии - Фотоальбомы": "Архивный альбом школы",
    "МОУ СОШ №33 - Навигаторы детства": "Навигаторы детства",
    "МОУ СОШ №33 - август": "Хроника августа 2026 года",
    "МОУ СОШ №33 - День древонасаждений": "День древонасаждений",
    "МОУ СОШ №33 - Кросс нации - 2013": "Кросс нации — 2013",
    "Неделя английского языка - Фотоальбомы": "Неделя английского языка",
    "МОУ СОШ №33 - Музейный урок \"Вахта памяти воинской славы\"": "Музейный урок «Вахта памяти»",
    "МОУ СОШ №33 - Фотографии": "Школьный фотоархив",
}

album_counters = {}
for p in ps:
    raw_alb = (p.get("album") or "").strip()
    clean_alb = album_map.get(raw_alb, re.sub(r"^МОУ СОШ №33\s*-\s*", "", raw_alb).strip() or "Школьный фотоархив")
    p["album"] = clean_alb
    album_counters[clean_alb] = album_counters.get(clean_alb, 0) + 1
    n = album_counters[clean_alb]
    t = (p.get("title") or "").strip()
    # Replace boilerplate "Просмотры: ... | Размеры: ..." or raw page titles with clean numbered album captions
    if not t or "Просмотры:" in t or "Размеры:" in t or t.startswith("МОУ СОШ") or t.endswith("Фотоальбомы") or t == raw_alb:
        p["title"] = f"{clean_alb}, кадр {n}"
        p["caption_note"] = "Снимок из официального альбома источника без индивидуальной подписи на исходной странице."
    else:
        p["title"] = re.sub(r"\s*-\s*Фотоальбомы.*$", "", t).strip()
    # Fix category for clearly historical/school albums
    if clean_alb in ("Школа и территория", "Жизнь школы в фотографиях", "1 сентября 2014 года"):
        p["category"] = "school"
    elif clean_alb in ("Центр «Точка роста»",):
        p["category"] = "tochka"
    elif clean_alb in ("Календарь 80-летия Победы", "Акция «Свеча памяти»", "Музейный урок «Вахта памяти»"):
        p["category"] = "history"
    elif clean_alb in ("Кросс нации — 2013",):
        p["category"] = "sport"
    elif clean_alb in ("День древонасаждений", "Культура Коммунарского поселения"):
        p["category"] = "village"
    elif clean_alb in ("Отряд ЮИД «NEXT»", "Навигаторы детства", "77-летие Ростовской области", "Школьные мероприятия и кружки", "Неделя английского языка"):
        p["category"] = "events"

# Prepend Wikimedia Commons landscape photographs (river Grushevka + Kamenolomni district center)
wiki_entries = []
gr_path = PHOTOS_DIR / "vg-river-grushevka.jpg"
if gr_path.exists() and gr_path.stat().st_size > 20000:
    wiki_entries.append({
        "id": "ph-wiki-grushevka",
        "file": "assets/photos/vg-river-grushevka.jpg",
        "width": 1280,
        "height": 857,
        "bytes": gr_path.stat().st_size,
        "title": "Река Грушевка у посёлка Молодёжный (бассейн Тузлова и Дона)",
        "album": "Река Грушевка и округа",
        "date": "Wikimedia Commons",
        "category": "village",
        "source_site": "commons.wikimedia.org",
        "source_page": "https://ru.wikipedia.org/wiki/%D0%93%D1%80%D1%83%D1%88%D0%B5%D0%B2%D0%BA%D0%B0_(%D0%BF%D1%80%D0%B8%D1%82%D0%BE%D0%BA_%D0%A2%D1%83%D0%B7%D0%BB%D0%BE%D0%B2%D0%B0)",
        "source_url": "https://upload.wikimedia.org/wikipedia/commons/1/1c/Grushevka_River_near_Molodyozhny.JPG",
        "caption_note": "Река, протекающая через п. Верхнегрушевский и давшая ему название. Фото: Wikimedia Commons (CC).",
        "verified_caption": True,
    })

km_path = PHOTOS_DIR / "vg-kamenolomni.jpg"
if km_path.exists() and km_path.stat().st_size > 20000:
    wiki_entries.append({
        "id": "ph-wiki-kamenolomni",
        "file": "assets/photos/vg-kamenolomni.jpg",
        "width": 1280,
        "height": 765,
        "bytes": km_path.stat().st_size,
        "title": "Рабочий посёлок Каменоломни, административный центр Октябрьского района",
        "album": "Река Грушевка и округа",
        "date": "Wikimedia Commons",
        "category": "village",
        "source_site": "commons.wikimedia.org",
        "source_page": "https://ru.wikipedia.org/wiki/%D0%9E%D0%BA%D1%82%D1%8F%D0%B1%D1%80%D1%8C%D1%81%D0%BA%D0%B8%D0%B9_%D1%80%D0%B0%D0%B9%D0%BE%D0%BD_(%D0%A0%D0%BE%D1%81%D1%82%D0%BE%D0%B2%D1%81%D0%BA%D0%B0%D1%8F_%D0%BE%D0%B1%D0%BB%D0%B0%D1%81%D1%82%D1%8C)",
        "source_url": "https://upload.wikimedia.org/wikipedia/commons/d/db/%D0%9A%D0%B0%D0%BC%D0%B5%D0%BD%D0%BE%D0%BB%D0%BE%D0%BC%D0%BD%D0%B83.jpg",
        "caption_note": "Районный центр в ~9 км от Верхнегрушевского. Фото: Wikimedia Commons (CC).",
        "verified_caption": True,
    })

final_ps = wiki_entries + ps
(DATA_DIR / "photos.json").write_text(json.dumps(final_ps, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: photos.json updated with {len(final_ps)} cleaned, categorized photos!")
