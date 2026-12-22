import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path
from PIL import Image
import io

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "assets" / "photos"
META_FILE = ROOT / "research" / "zwonok_extra_photos.json"

BASE = "https://zwonok.ucoz.ru"
HEADERS = {"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"}

def fetch(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        except Exception as e:
            if i == 2:
                return ""
            time.sleep(1.5 * (i + 1))
    return ""

# Build set of existing SHA256 hashes (8-hex prefix AND full sha256)
existing_sha = set()
for fp in OUT_DIR.glob("*"):
    if fp.is_file() and fp.stat().st_size > 0:
        existing_sha.add(hashlib.sha256(fp.read_bytes()).hexdigest())
print(f"Existing unique file hashes: {len(existing_sha)}")

# Discover ALL albums and pages on zwonok.ucoz.ru/photo/
visited_pages = set()
album_urls = set()
photo_pages = set()

queue = [f"{BASE}/photo/"]
while queue:
    u = queue.pop(0)
    if u in visited_pages or len(visited_pages) > 80:
        continue
    visited_pages.add(u)
    html = fetch(u)
    if not html:
        continue
    # Find album links (/photo/1, /photo/2, /photo/12, /photo/1-2, /photo/slug/12)
    for m in re.findall(r'href=["\'](/photo/[^"\'#?]+)["\']', html):
        full = BASE + m
        if re.search(r'/photo/\d+$', m) or re.search(r'/photo/[^/]+/\d+$', m):
            if full not in visited_pages:
                queue.append(full)
                album_urls.add(full)
        elif re.search(r'/photo/\d+-\d+$', m) or re.search(r'/photo/[^/]+/\d+-\d+$', m):
            # pagination page like /photo/1-2 or /photo/slug/1-2
            if full not in visited_pages:
                queue.append(full)
        elif re.search(r'/photo/[^/]+/\d+-0-\d+$', m):
            photo_pages.add(full)
        elif re.search(r'/photo/\d+-0-\d+$', m):
            photo_pages.add(full)
    # Also detect /_ph/ image URLs directly on listing pages (with original full URL)
    time.sleep(0.15)

# Also check root pagination /photo/0-2, /photo/0-3 ... /photo/1-2
for p in range(2, 20):
    u = f"{BASE}/photo/0-{p}"
    html = fetch(u)
    if not html or ("/_ph/" not in html):
        break
    visited_pages.add(u)
    for m in re.findall(r'href=["\'](/photo/[^"\'#?]*\d+-0-\d+)["\']', html):
        photo_pages.add(BASE + m)

print(f"Crawled {len(visited_pages)} listing pages, found {len(album_urls)} albums, {len(photo_pages)} photo detail pages")

# Also extract album names from /photo/
root_html = fetch(f"{BASE}/photo/")
album_names = {}
for m in re.finditer(r'<a[^>]*href=["\'](/photo/(\d+))["\'][^>]*>([\s\S]*?)</a>', root_html):
    aid = m.group(2)
    lbl = unescape(re.sub(r'<[^>]+>', ' ', m.group(3))).strip()
    lbl = re.sub(r'\s+', ' ', lbl)
    if lbl and len(lbl) > 2:
        album_names[aid] = lbl
print(f"Albums found ({len(album_names)}):")
for k, v in sorted(album_names.items(), key=lambda x: int(x[0])):
    print(f"  [{k}] {v}")

# Fetch each album's pages and collect /_ph/ original URLs (strip thumbnail prefix)
candidates = {}  # full_img_url -> {page, album_id, album_name, title}

def record_img(img_url, page_url, aid, title=""):
    # On uCoz, /_ph/1/2/123456.jpg is thumb, /_ph/1/123456.jpg is full OR /_ph/1/2/ is actually displayed large
    m = re.search(r'(/_ph/\d+/(?:2/)?[^"\'\s?]+\.(?:jpg|jpeg|png|webp))', img_url, re.I)
    if not m:
        return
    path = m.group(1)
    # prefer non-/2/ full-size candidate too
    orig = path.replace("/2/", "/") if "/2/" in path else path
    full_u = BASE + orig
    if full_u not in candidates:
        candidates[full_u] = {
            "url": full_u,
            "fallback_url": BASE + path,
            "page": page_url,
            "album_id": aid,
            "album_name": album_names.get(aid, f"Альбом {aid} (zwonok.ucoz.ru)"),
            "title": title,
        }

# Parse album pages AND photo detail pages (cap at 500 pages for speed)
all_detail = sorted(photo_pages)
print(f"Inspecting {len(all_detail)} detail pages...")
for idx, pu in enumerate(all_detail, 1):
    m_aid = re.search(r'/photo/(?:[^/]+/)?(\d+)-0-\d+', pu)
    aid = m_aid.group(1) if m_aid else "0"
    html = fetch(pu)
    if not html:
        continue
    m_t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', html, re.I)
    if not m_t:
        m_t = re.search(r'<title>([\s\S]*?)</title>', html, re.I)
    title = unescape(re.sub(r'<[^>]+>', ' ', m_t.group(1) if m_t else "")).strip()
    title = re.sub(r'\s+', ' ', title)
    # clean site suffix
    title = re.sub(r'\s*-\s*(?:Фотоальбом|МБОУ СОШ|Сайт).*$', '', title).strip()
    imgs = re.findall(r'(?:src|href)=["\']((?:https?://zwonok\.ucoz\.ru)?/_ph/[^"\']+\.(?:jpg|jpeg|png|webp))["\']', html, re.I)
    for im in imgs:
        record_img(im, pu, aid, title)
    if idx % 50 == 0:
        print(f"  detail {idx}/{len(all_detail)}: candidates={len(candidates)}")
    time.sleep(0.08)

print(f"Total unique /_ph/ image candidates: {len(candidates)}")

# Download new unique images
added = []
skipped_dup = 0
skipped_small = 0
skipped_err = 0

for idx, (url, info) in enumerate(candidates.items(), 1):
    data = None
    for try_u in [info["url"], info["fallback_url"]]:
        try:
            req = urllib.request.Request(try_u, headers=HEADERS)
            d = urllib.request.urlopen(req, timeout=20).read()
            if len(d) > 8000:
                data = d
                break
        except Exception:
            continue
    if not data:
        skipped_err += 1
        continue
    sha = hashlib.sha256(data).hexdigest()
    if sha in existing_sha:
        skipped_dup += 1
        continue
    try:
        with Image.open(io.BytesIO(data)) as im:
            w, h = im.size
    except Exception:
        skipped_err += 1
        continue
    if w < 300 or h < 200:
        skipped_small += 1
        continue
    existing_sha.add(sha)
    ext = ".png" if data[:4] == b"\x89PNG" else ".jpg"
    fname = f"zw-a{info['album_id']}-{sha[:8]}{ext}"
    (OUT_DIR / fname).write_bytes(data)
    added.append({
        "file": f"assets/photos/{fname}",
        "album_id": info["album_id"],
        "album_name": info["album_name"],
        "title": info["title"],
        "page": info["page"],
        "url": url,
        "width": w,
        "height": h,
        "bytes": len(data),
    })
    if len(added) % 25 == 0:
        print(f"  downloaded new={len(added)} (dup={skipped_dup}, small={skipped_small}, err={skipped_err})")

META_FILE.write_text(json.dumps({"albums": album_names, "added": added}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE ZWONOK: +{len(added)} NEW unique photos (dup={skipped_dup}, small={skipped_small}, err={skipped_err})")
