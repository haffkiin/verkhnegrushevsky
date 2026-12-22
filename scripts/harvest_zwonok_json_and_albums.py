import hashlib
import io
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "assets" / "photos"
existing_sha = {hashlib.sha256(fp.read_bytes()).hexdigest() for fp in OUT_DIR.glob("*") if fp.is_file() and fp.stat().st_size > 0}

HEADERS = {"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"}
BAD_SUBSTR = ["ucoz", "counter", "informer", "banner", "avatar", "smiles", "favicon", "logo_gov", "gosuslugi", "max.ru", "sferum", "button", "icon", ".gif", "yandex", "mail.ru", "liveinternet", "top100", "qr"]

def collect_urls():
    found = {}  # url -> (source_page, ctx_title)
    for rel in ["research/zwonok_full.json", "research/zwonok_monthly.json", "research/kommunarskoe_full.json"]:
        p = ROOT / rel
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        # recursively walk strings
        def walk(obj, page_url="", page_title=""):
            if isinstance(obj, dict):
                pu = obj.get("url") or obj.get("source_url") or page_url
                pt = obj.get("title") or page_title
                for k, v in obj.items():
                    if k in ("images", "photos", "img_urls", "imgs") and isinstance(v, list):
                        for item in v:
                            if isinstance(item, str) and item.startswith("http"):
                                found.setdefault(item, (pu, pt))
                            elif isinstance(item, dict):
                                u = item.get("url") or item.get("src") or ""
                                if u.startswith("http"):
                                    found.setdefault(u, (pu, item.get("alt") or pt))
                    else:
                        walk(v, pu, pt)
            elif isinstance(obj, list):
                for it in obj:
                    walk(it, page_url, page_title)
            elif isinstance(obj, str):
                for u in re.findall(r'https?://[^\s"\'<>\\]+\.(?:jpg|jpeg|png)', obj, re.I):
                    found.setdefault(u, (page_url, page_title))
        walk(data)
    return found

def get_html(url):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return ""

urls = collect_urls()
print(f"Found {len(urls)} image URLs across research/*.json")

# Also crawl zwonok /index/2024, 2025, 2026 subpages linked from zwonok_monthly or homepage!
for root_p in ["https://zwonok.ucoz.ru/", "https://zwonok.ucoz.ru/photo/1", "https://zwonok.ucoz.ru/photo/2", "https://zwonok.ucoz.ru/photo/zhizn_shkoly_v_foto/3", "https://zwonok.ucoz.ru/photo/zdorovesberegajushhie_tekhnologii_v_nachalnoj_shkole/4", "https://zwonok.ucoz.ru/photo/shkola/5"]:
    html = get_html(root_p)
    if not html:
        continue
    m_t = re.search(r'<title>([\s\S]*?)</title>', html, re.I)
    pt = re.sub(r'\s+', ' ', m_t.group(1)).strip() if m_t else ""
    for m in re.findall(r'["\']((?:https?://zwonok\.ucoz\.ru)?/(?:_ph|_nw|_ld|_si)/[^"\']+\.(?:jpg|jpeg|png))["\']', html, re.I):
        fu = m if m.startswith("http") else "https://zwonok.ucoz.ru" + m
        # upgrade /_ph/X/2/Y.jpg or /_ph/X/1/Y.jpg -> /_ph/X/Y.jpg
        fu_big = re.sub(r'(/_ph/\d+)/[12]/', r'\1/', fu)
        urls.setdefault(fu_big, (root_p, pt))
        urls.setdefault(fu, (root_p, pt))
    # Also check pagination pages 2..6 of each album
    if "/photo/" in root_p:
        for pg in range(2, 7):
            h2 = get_html(f"{root_p}-{pg}")
            if not h2 or "/_ph/" not in h2:
                break
            for m in re.findall(r'["\']((?:https?://zwonok\.ucoz\.ru)?/_ph/[^"\']+\.(?:jpg|jpeg|png))["\']', h2, re.I):
                fu = m if m.startswith("http") else "https://zwonok.ucoz.ru" + m
                fu_big = re.sub(r'(/_ph/\d+)/[12]/', r'\1/', fu)
                urls.setdefault(fu_big, (f"{root_p}-{pg}", pt))

print(f"After album crawl: {len(urls)} candidate URLs")

# Normalize uCoz URLs to avoid downloading both /_ph/X/1/Y.jpg and /_ph/X/Y.jpg
clean_urls = {}
for u, meta in urls.items():
    low = u.lower()
    if any(b in low for b in BAD_SUBSTR):
        continue
    if "/_ph/" in u:
        u_norm = re.sub(r'(/_ph/\d+)/[12]/', r'\1/', u)
        clean_urls.setdefault(u_norm, meta)
    else:
        clean_urls.setdefault(u, meta)

print(f"Filtered unique URLs: {len(clean_urls)}")

added = []
dup = 0
small = 0
err = 0
for u, (pu, pt) in clean_urls.items():
    # skip non-photo domains like random external widgets
    if not any(d in u.lower() for d in ["zwonok.ucoz.ru", "kommunarskoe.ru", "userapi.com", "vkuserphoto.ru", "octobdonland", "selvest.ru", "shahteparh.ru", "obr-octob.ru"]):
        continue
    try:
        req = urllib.request.Request(u, headers=HEADERS)
        raw = urllib.request.urlopen(req, timeout=18).read()
    except Exception:
        err += 1
        continue
    if len(raw) < 12000:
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
    if w < 320 or ht < 220:
        small += 1
        continue
    existing_sha.add(sha)
    ext = ".png" if raw[:4] == b"\x89PNG" else ".jpg"
    src_tag = "zw-ext" if "zwonok" in u.lower() else "km-ext"
    fname = f"{src_tag}-{sha[:8]}{ext}"
    (OUT_DIR / fname).write_bytes(raw)
    added.append({
        "file": f"assets/photos/{fname}",
        "source_page": pu,
        "page_title": pt,
        "source_url": u,
        "source_site": "zwonok.ucoz.ru" if "zwonok" in u.lower() else "kommunarskoe.ru",
        "width": w,
        "height": ht,
        "bytes": len(raw),
    })

Path(ROOT / "research" / "zw_km_extra_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE ZW/KM EXTRA: +{len(added)} NEW (dup={dup}, small={small}, err={err})")
