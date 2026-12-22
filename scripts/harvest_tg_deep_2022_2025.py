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
    "ксагорарис", "совхоз-10", "совхоз 10", "№22", "№ 22", "сквер «семейн", "сквере «семейн",
    "семейный сквер", "семейном сквере", "монолит 161", "степаненко", "горбенко", "весов",
    "железнодорожн", "коротк"
]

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

def scan_channel(chan, start_before, min_date, max_pages):
    hits, seen = [], set()
    before = start_before
    oldest = ""
    total = 0
    for p in range(1, max_pages + 1):
        u = f"https://t.me/s/{chan}" + (f"?before={before}" if before else "")
        html = fetch(u)
        if not html:
            break
        blocks = html.split('<div class="tgme_widget_message_wrap')
        if len(blocks) <= 1:
            break
        min_id = None
        for b in blocks[1:]:
            m_id = re.search(rf'data-post="{chan}/(\d+)"', b)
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
            if any(k in low for k in KW):
                imgs = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", b)
                hits.append({"id": f"{chan}/{pid}", "url": f"https://t.me/{chan}/{pid}", "date": dt, "text": txt, "image_urls": imgs})
        if p % 20 == 0:
            print(f"  {chan} p{p}: total={total} oldest={oldest} hits={len(hits)}", flush=True)
        if not min_id or min_id == before or (oldest and oldest < min_date):
            break
        before = min_id
        time.sleep(0.25)
    print(f"SCANNED {chan}: total={total} oldest={oldest} hits={len(hits)}", flush=True)
    return hits

oct_hits = scan_channel("octobdonland", 15135, "2025-01-01", 220)
ksp_old_hits = scan_channel("kommunarskoe_sp", 500, "2022-01-01", 60)

all_hits = oct_hits + ksp_old_hits
Path(ROOT / "research" / "tg_deep_2022_2025_hits.json").write_text(json.dumps(all_hits, ensure_ascii=False, indent=2), encoding="utf-8")

# Download photos from genuine hits
added = []
for h in all_hits:
    chan = h["id"].split("/")[0]
    pid = h["id"].split("/")[1]
    dt = (h.get("date") or "").replace("-", "")
    pref = "tg-oct" if chan == "octobdonland" else "tg-ksp"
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
            if w < 380 or ht < 250:
                continue
            existing_sha.add(sha)
            fname = f"{pref}-{dt}-{pid}-{idx}-{sha[:8]}.jpg"
            (OUT_DIR / fname).write_bytes(raw)
            added.append({
                "file": f"assets/photos/{fname}",
                "date": h["date"],
                "url": h["url"],
                "source_site": f"t.me/{chan}",
                "text": h["text"][:320],
                "width": w,
                "height": ht,
            })
        except Exception:
            continue

Path(ROOT / "research" / "tg_deep_2022_2025_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE DEEP TG 2022-2025: +{len(added)} NEW unique photos from {len(all_hits)} hits", flush=True)
