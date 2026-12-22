import hashlib
import io
import json
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "assets" / "photos"

existing_sha = {hashlib.sha256(fp.read_bytes()).hexdigest() for fp in OUT_DIR.glob("*") if fp.is_file() and fp.stat().st_size > 0}

files_to_scan = [
    ("research/tg_kommunarskoe_hits.json", "t.me/kommunarskoe_sp", "tg-ksp"),
    ("research/tg_kommunarskoe_2024_2025_hits.json", "t.me/kommunarskoe_sp", "tg-ksp"),
    ("research/tg_octob_2025_hits.json", "t.me/octobdonland", "tg-oct"),
]

# Skip generic spam/regional non-village posts unless they mention village/school/kindergarten/park/monument/road/water/health
STRICT_KW = [
    "верхнегруш", "сош 33", "сош №33", "сош № 33", "школа № 33", "школы №33", "школы № 33",
    "ксагорарис", "совхоз-10", "совхоз 10", "солнышк", "д/с №22", "д/с 22", "дс 22",
    "семейн", "часовн", "сквер", "весов", "коротк", "обелиск", "дон помнит",
    "древонасажден", "субботник", "парке", "парковой", "сход граждан", "1 мая",
    "чернышов", "бондар", "гургенян", "скрибцов", "касьянов", "степаненко",
    "точка роста", "точки роста", "монолит 161", "семейная зарница", "донские горизонты",
    "зеленый", "зелёный", "фап", "маммограф", "день здоровья"
]
EXCLUDE_KW = ["чернобыль", "двойняшки", "королевской двойни", "бесплатные лекарства", "мошенник", "зарплате в конверте", "паводк", "бпла", "ярмарка трудоустройства", "телефон доверия", "госюробюро", "крещение"]

added = []
seen_urls = set()
for rel, src_site, prefix in files_to_scan:
    p = ROOT / rel
    if not p.exists():
        continue
    data = json.loads(p.read_text(encoding="utf-8"))
    for h in data.get("hits", []):
        txt = (h.get("text") or "").lower()
        if any(ek in txt for ek in EXCLUDE_KW):
            continue
        if not any(sk in txt for sk in STRICT_KW):
            continue
        # Require village or school or park context (avoid generic district-only posts like Kamesh/Marievka)
        if not any(vk in txt for vk in ["верхнегруш", "сош 33", "сош №33", "сош № 33", "школа № 33", "школы №33", "школы № 33", "ксагорарис", "совхоз-10", "совхоз 10", "семейный сквер", "семейном сквере", "сквера", "парке", "парковой", "№22", "№ 22", "монолит 161", "древонасажден", "1 мая"]):
            continue
        dt = (h.get("date") or "").replace("-", "")
        pid = h.get("id", "").split("/")[-1]
        for idx, url in enumerate(h.get("image_urls", []), 1):
            if url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                raw = urllib.request.urlopen(req, timeout=20).read()
                if len(raw) < 12000:
                    continue
                sha = hashlib.sha256(raw).hexdigest()
                if sha in existing_sha:
                    continue
                with Image.open(io.BytesIO(raw)) as im:
                    w, ht = im.size
                if w < 360 or ht < 240:
                    continue
                existing_sha.add(sha)
                fname = f"{prefix}-{dt}-{pid}-{idx}-{sha[:8]}.jpg"
                (OUT_DIR / fname).write_bytes(raw)
                added.append({
                    "file": f"assets/photos/{fname}",
                    "date": h.get("date", ""),
                    "url": h.get("url", ""),
                    "source_site": src_site,
                    "text": (h.get("text") or "")[:300],
                    "width": w,
                    "height": ht,
                })
            except Exception:
                continue

Path(ROOT / "research" / "tg_extra_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE TG EXTRA: +{len(added)} NEW unique photos")
for a in added[:15]:
    print(f"  [{a['date']}] {a['file']} ({a['width']}x{a['height']}) -> {a['text'][:80]}")
