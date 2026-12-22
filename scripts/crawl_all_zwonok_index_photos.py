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
HEADERS = {"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"}

# Collect ALL zwonok.ucoz.ru page URLs from homepage + school_links.json
page_urls = {}  # url -> hint_title
def fetch(u):
    for a in range(2):
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            return urllib.request.urlopen(req, timeout=18).read().decode("utf-8", "replace")
        except Exception:
            if a == 1:
                return ""
            time.sleep(0.8)
    return ""

links_file = ROOT / "site" / "data" / "school_links.json"
if links_file.exists():
    for it in json.loads(links_file.read_text(encoding="utf-8")):
        u = (it.get("url") or "").strip()
        if u.startswith("//"):
            u = "https:" + u
        if u.startswith("https://zwonok.ucoz.ru/") or u.startswith("http://zwonok.ucoz.ru/"):
            u = u.replace("http://", "https://").split("#")[0]
            if re.search(r'\.(pdf|doc|docx|xls|xlsx|zip|rar|ppt|pptx|jpg|png|gif)$', u, re.I):
                continue
            page_urls[u] = it.get("title") or it.get("text") or ""

# Discover extra links from homepage + /index/arkhiv/0-496 + /index/2024/0-497 + /index/2025/0-519 + /index/2026/0-557
seed = [
    "https://zwonok.ucoz.ru/",
    "https://zwonok.ucoz.ru/index/arkhiv/0-496",
    "https://zwonok.ucoz.ru/index/2024/0-497",
    "https://zwonok.ucoz.ru/index/2025/0-519",
    "https://zwonok.ucoz.ru/index/2026/0-557",
    "https://zwonok.ucoz.ru/index/vospitatelnaja_rabota/0-61",
    "https://zwonok.ucoz.ru/index/novosti/0-2",
]
for s in seed:
    h = fetch(s)
    if not h:
        continue
    for m in re.findall(r'href=["\']((?:https?://zwonok\.ucoz\.ru|//zwonok\.ucoz\.ru)?/index/[^"\'#?]+)["\']', h):
        fu = ("https:" + m) if m.startswith("//") else (m if m.startswith("http") else "https://zwonok.ucoz.ru" + m)
        fu = fu.replace("http://", "https://")
        page_urls.setdefault(fu, "")

# Also skip pure document/legal pages unlikely to have photos unless needed — actually keep up to 240 pages, fast!
print(f"Total zwonok.ucoz.ru pages to scan: {len(page_urls)}", flush=True)

BAD_SUB = ["counter", "banner", "informer", "logo", "favicon", "smiles", "ucoz.ru/t/", "ucoz.ru/.s/", "qr", "gosuslugi", "max.ru", "sferum", "button", "icon"]
cand = {}  # img_url -> (page_url, page_title, alt_text)

scanned = 0
for pu, hint in sorted(page_urls.items()):
    if scanned >= 260:
        break
    h = fetch(pu)
    scanned += 1
    if not h:
        continue
    m_t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', h, re.I) or re.search(r'<title>([\s\S]*?)</title>', h, re.I)
    pt = unescape(re.sub(r'<[^>]+>', ' ', m_t.group(1) if m_t else hint)).strip()
    pt = re.sub(r'\s+', ' ', pt)
    pt = re.sub(r'\s*-\s*(?:МБОУ СОШ|Сайт|Главная).*$', '', pt).strip()
    # Restrict search to body content (exclude shared sidebar/header banners!)
    body = h
    m_main = re.search(r'<div[^>]*id=["\'](?:content|main|news|entry)["\'][^>]*>([\s\S]*)', h, re.I)
    if m_main:
        body = m_main.group(1)
    # Grab all local zwonok image URLs (/_si/, /_ph/, /_nw/, /_ld/, /photo/, /img/) AND external hosted photos inside content (e.g. yandex/sun*/userapi)
    for m_img in re.finditer(r'<img\b([^>]+)>', body, re.I):
        attrs = m_img.group(1)
        m_src = re.search(r'src=["\']([^"\']+\.(?:jpg|jpeg|png))(?:\?[^"\']*)?["\']', attrs, re.I)
        if not m_src:
            continue
        src = m_src.group(1)
        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            src = "https://zwonok.ucoz.ru" + src
        if any(b in src.lower() for b in BAD_SUB):
            continue
        if "zwonok.ucoz.ru" not in src.lower() and not any(d in src.lower() for d in ["userapi.com", "vkuserphoto.ru", "ucoz"]):
            continue
        # prefer full size for /_ph/
        if "/_ph/" in src:
            src = re.sub(r'(/_ph/\d+)/[12]/', r'\1/', src)
        m_alt = re.search(r'alt=["\']([^"\']*)["\']', attrs, re.I)
        alt = unescape(m_alt.group(1)).strip() if m_alt else ""
        # skip sidebar repeats by tracking how often an image appears across pages? We handle by SHA256!
        cand.setdefault(src, (pu, pt, alt))
    # Also grab href="*.jpg" lightbox links inside page content
    for href in re.findall(r'href=["\']((?:https?:|//)?[^"\']*/(?:_si|_ph|_nw|_ld)/[^"\']+\.(?:jpg|jpeg|png))["\']', body, re.I):
        if href.startswith("//"):
            href = "https:" + href
        elif href.startswith("/"):
            href = "https://zwonok.ucoz.ru" + href
        if "/_ph/" in href:
            href = re.sub(r'(/_ph/\d+)/[12]/', r'\1/', href)
        cand.setdefault(href, (pu, pt, ""))
    if scanned % 40 == 0:
        print(f"  scanned {scanned}/{min(260, len(page_urls))}: img candidates={len(cand)}", flush=True)
    time.sleep(0.06)

print(f"Total unique image candidates on zwonok /index/ pages: {len(cand)}", flush=True)

# Download NEW unique images (filter out tiny icons < 300px or < 14KB, and deduplicate by SHA256)
added = []
dup = 0
small = 0
err = 0
for i, (u, (pu, pt, alt)) in enumerate(cand.items(), 1):
    try:
        req = urllib.request.Request(u, headers=HEADERS)
        raw = urllib.request.urlopen(req, timeout=18).read()
    except Exception:
        err += 1
        continue
    if len(raw) < 14000:
        small += 1
        continue
    sha = hashlib.sha256(raw).hexdigest()
    if sha in existing_sha:
        dup += 1
        continue
    try:
        with Image.open(io.BytesIO(raw)) as im:
            w, ht = im.size
    except Exception:
        err += 1
        continue
    if w < 360 or ht < 240:
        small += 1
        continue
    existing_sha.add(sha)
    ext = ".png" if raw[:4] == b"\x89PNG" else ".jpg"
    fname = f"zw-idx-{sha[:8]}{ext}"
    (OUT_DIR / fname).write_bytes(raw)
    added.append({
        "file": f"assets/photos/{fname}",
        "source_page": pu,
        "page_title": pt,
        "alt": alt,
        "source_url": u,
        "width": w,
        "height": ht,
        "bytes": len(raw),
    })
    if len(added) % 25 == 0:
        print(f"  downloaded new={len(added)} (dup={dup}, small={small}, err={err})", flush=True)

Path(ROOT / "research" / "zwonok_index_extra_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE ZWONOK INDEX DEEP: +{len(added)} NEW unique photos (dup={dup}, small={small}, err={err})", flush=True)
