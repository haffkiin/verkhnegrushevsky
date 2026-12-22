import json
import re
import time
import urllib.request
from html import unescape
from pathlib import Path

OUT_FILE = Path("research/tg_kommunarskoe_hits.json")
KEYWORDS = [
    "верхнегруш", "грушевск", "сош 33", "сош №33", "сош № 33",
    "школ №33", "школы №33", "школа № 33", "школы № 33", "ксагорарис",
    "совхоз-10", "совхоз 10", "солнышк", "д/с №22", "дс 22", "д/с 22",
    "семейн", "часовн", "весов", "железнодорож", "коротк", "1 мая",
    "чернышов", "бондар", "гургенян", "скрибцов", "касьянов", "степаненко",
    "зеленый", "зелёный", "точка роста", "точки роста", "обелиск"
]

def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))

def parse_page(html):
    blocks = html.split('<div class="tgme_widget_message_wrap')
    posts = []
    min_id = None
    for b in blocks[1:]:
        m_id = re.search(r'data-post="kommunarskoe_sp/(\d+)"', b)
        if not m_id:
            continue
        pid = int(m_id.group(1))
        if min_id is None or pid < min_id:
            min_id = pid
        m_dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', b)
        dt = m_dt.group(1) if m_dt else ""
        m_txt = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>([\s\S]*?)</div>', b)
        raw_txt = m_txt.group(1) if m_txt else ""
        txt = re.sub(r'<br\s*/?>', ' ', raw_txt)
        txt = unescape(re.sub(r'<[^>]+>', ' ', txt))
        txt = re.sub(r'\s+', ' ', txt).strip()
        imgs = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", b)
        posts.append({
            "id": f"kommunarskoe_sp/{pid}",
            "num_id": pid,
            "url": f"https://t.me/kommunarskoe_sp/{pid}",
            "date": dt,
            "text": txt,
            "image_urls": imgs,
        })
    return posts, min_id

hits = []
seen = set()
before = None
total = 0
oldest = ""
for page_num in range(1, 35):
    u = "https://t.me/s/kommunarskoe_sp" + (f"?before={before}" if before else "")
    try:
        html = fetch(u)
    except Exception as e:
        print(f"STOP at page {page_num}: {e}")
        break
    posts, min_id = parse_page(html)
    if not posts:
        print(f"No posts on page {page_num}")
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
    if page_num % 5 == 0 or page_num == 1:
        print(f"  page {page_num}: total={total} oldest={oldest} hits={len(hits)}")
    if before == min_id or not min_id:
        break
    before = min_id
    if oldest and oldest < "2023-01-01":
        break
    time.sleep(0.35)

OUT_FILE.write_text(json.dumps({"oldest": oldest, "scanned": total, "hits": hits}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE kommunarskoe_sp: scanned={total} oldest={oldest} hits={len(hits)}")
for h in hits[:30]:
    print(f"  [{h['date']}] {h['url']} ({len(h['image_urls'])} img) -> {h['text'][:130]}")
