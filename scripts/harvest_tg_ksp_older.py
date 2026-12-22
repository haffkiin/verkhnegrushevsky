import json
import re
import time
import urllib.request
from html import unescape
from pathlib import Path

OUT_FILE = Path("research/tg_kommunarskoe_2024_2025_hits.json")
KEYWORDS = [
    "верхнегруш", "сош 33", "сош №33", "сош № 33",
    "школ №33", "школы №33", "школа № 33", "школы № 33", "ксагорарис",
    "совхоз-10", "солнышк", "д/с №22", "дс 22", "д/с 22",
    "семейн", "часовн", "сквер", "весов", "железнодорож", "коротк", "обелиск"
]

def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))

def parse_page(html):
    blocks = html.split('<div class="tgme_widget_message_wrap')
    posts, min_id = [], None
    for b in blocks[1:]:
        m_id = re.search(r'data-post="kommunarskoe_sp/(\d+)"', b)
        if not m_id:
            continue
        pid = int(m_id.group(1))
        min_id = pid if min_id is None else min(min_id, pid)
        m_dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', b)
        dt = m_dt.group(1) if m_dt else ""
        m_txt = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>([\s\S]*?)</div>', b)
        txt = unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<br\s*/?>', ' ', m_txt.group(1) if m_txt else "")))
        txt = re.sub(r'\s+', ' ', txt).strip()
        imgs = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", b)
        posts.append({"id": f"kommunarskoe_sp/{pid}", "url": f"https://t.me/kommunarskoe_sp/{pid}", "date": dt, "text": txt, "image_urls": imgs})
    return posts, min_id

hits, seen = [], set()
before = 1886
total = 0
oldest = ""
for page_num in range(1, 70):
    u = f"https://t.me/s/kommunarskoe_sp?before={before}"
    try:
        html = fetch(u)
    except Exception as e:
        print(f"STOP p{page_num}: {e}")
        break
    posts, min_id = parse_page(html)
    if not posts:
        break
    total += len(posts)
    for p in posts:
        if p["id"] in seen:
            continue
        seen.add(p["id"])
        if p["date"] and (not oldest or p["date"] < oldest):
            oldest = p["date"]
        low = p["text"].lower()
        if any(k in low for k in KEYWORDS):
            hits.append(p)
    if page_num % 10 == 0:
        print(f"  page {page_num}: total={total} oldest={oldest} hits={len(hits)}")
    if not min_id or min_id == before:
        break
    before = min_id
    if oldest and oldest < "2023-09-01":
        break
    time.sleep(0.3)

OUT_FILE.write_text(json.dumps({"oldest": oldest, "scanned": total, "hits": hits}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE KSP 2024-2025: scanned={total} oldest={oldest} hits={len(hits)}")
for h in hits:
    if any(k in h["text"].lower() for k in ["верхнегруш", "сош №33", "сош № 33", "школа № 33", "ксагорарис", "д/с №22", "солнышк", "часовн", "обелиск"]):
        print(f"  [{h['date']}] {h['url']} ({len(h['image_urls'])} img) -> {h['text'][:140]}")
