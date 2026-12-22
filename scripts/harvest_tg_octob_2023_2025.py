import hashlib
import io
import json
import re
import time
import urllib.request
from html import unescape
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "assets" / "photos"
existing_sha = {hashlib.sha256(fp.read_bytes()).hexdigest() for fp in OUT_DIR.glob("*") if fp.is_file() and fp.stat().st_size > 0}

KW = [
    "верхнегруш", "сош 33", "сош №33", "сош № 33", "школа № 33", "школы №33", "школы № 33",
    "ксагорарис", "совхоз-10", "совхоз 10", "№22", "№ 22", "солнышк", "семейн", "сквер",
    "монолит 161", "степаненко", "горбенко", "весов", "железнодорожн", "коротк",
    "коммунарск", "часовн", "обелиск"
]
EXCLUDE = ["чернобыль", "двойняшки", "бпла", "мошенник", "зарплате в конверте", "телефон доверия", "госюробюро", "ярмарка трудоустройства", "призыв", "подписывайтесь", "аварийно-диспетчерская", "внимание! отключение", "вниманию водителей"]

def fetch(url):
    for a in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        except Exception:
            if a == 2:
                return ""
            time.sleep(2 * (a + 1))
    return ""

# Start below octobdonland oldest from last run (around 12700 — inspect or compute dynamically)
prev = json.loads((ROOT / "research" / "tg_deep_2022_2025_hits.json").read_text(encoding="utf-8"))
oct_ids = [int(h["id"].split("/")[1]) for h in prev if h["id"].startswith("octobdonland/")]
before = min(oct_ids) - 1 if oct_ids else 12800
print(f"Starting octobdonland scan from before={before}", flush=True)

hits, seen = [], set()
oldest = ""
total = 0
for p in range(1, 450):
    u = f"https://t.me/s/octobdonland?before={before}"
    html = fetch(u)
    if not html:
        break
    blocks = html.split('<div class="tgme_widget_message_wrap')
    if len(blocks) <= 1:
        break
    min_id = None
    for b in blocks[1:]:
        m_id = re.search(r'data-post="octobdonland/(\d+)"', b)
        if not m_id:
            continue
        pid = int(m_id.group(1))
        min_id = pid if min_id is None else min(min_id, pid)
        if pid in seen:
            continue
        seen.add(pid)
        total += 1
        m_dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', b)
        dt = m_dt.group(1) if m_dt else ""
        if dt and (not oldest or dt < oldest):
            oldest = dt
        m_txt = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>([\s\S]*?)</div>', b)
        txt = unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<br\s*/?>', ' ', m_txt.group(1) if m_txt else "")))
        txt = re.sub(r'\s+', ' ', txt).strip()
        low = txt.lower()
        # Keep posts strictly about Verkhnegrushevsky, school 33, DS-22 (in Verkhnegrushevsky/kommunarskoe), Semeyny square, Kommunarskoe SP!
        if any(e in low for e in EXCLUDE):
            continue
        if any(k in low for k in ["верхнегруш", "сош 33", "сош №33", "сош № 33", "школа № 33", "школы №33", "школы № 33", "ксагорарис", "совхоз-10", "совхоз 10", "сквер «семейн", "сквере «семейн", "семейный сквер", "семейном сквере", "монолит 161"]) or ("№22" in low and "солнышк" in low) or ("№ 22" in low and "солнышк" in low) or ("коммунарск" in low and any(x in low for x in ["сквер", "парк", "памятник", "обелиск", "субботник", "древонасад", "школ", "сад", "фап", "магазин", "дорог", "часовн", "верхне"])):
            imgs = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", b)
            hits.append({"id": f"octobdonland/{pid}", "url": f"https://t.me/octobdonland/{pid}", "date": dt, "text": txt, "image_urls": imgs})
    if p % 25 == 0:
        print(f"  p{p}: total={total} oldest={oldest} hits={len(hits)}", flush=True)
    if not min_id or min_id == before or (oldest and oldest < "2023-06-01"):
        break
    before = min_id
    time.sleep(0.2)

Path(ROOT / "research" / "tg_octob_2023_2025_hits.json").write_text(json.dumps(hits, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"SCANNED octobdonland 2023-2025: total={total} oldest={oldest} hits={len(hits)}", flush=True)

added = []
for h in hits:
    pid = h["id"].split("/")[1]
    dt = (h.get("date") or "").replace("-", "")
    for idx, url in enumerate(h.get("image_urls", []), 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=20).read()
            if len(raw) < 14000:
                continue
            sha = hashlib.sha256(raw).hexdigest()
            if sha in existing_sha:
                continue
            with Image.open(io.BytesIO(raw)) as im:
                w, ht = im.size
            if w < 360 or ht < 240:
                continue
            existing_sha.add(sha)
            fname = f"tg-oct-{dt}-{pid}-{idx}-{sha[:8]}.jpg"
            (OUT_DIR / fname).write_bytes(raw)
            added.append({"file": f"assets/photos/{fname}", "date": h["date"], "url": h["url"], "source_site": "t.me/octobdonland", "text": h["text"][:320], "width": w, "height": ht})
        except Exception:
            continue

Path(ROOT / "research" / "tg_octob_2023_2025_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE OCTOB 2023-2025: +{len(added)} NEW unique photos from {len(hits)} hits", flush=True)
