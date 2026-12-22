import hashlib
import io
import json
import re
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "assets" / "photos"
existing_sha = {hashlib.sha256(fp.read_bytes()).hexdigest() for fp in OUT_DIR.glob("*") if fp.is_file() and fp.stat().st_size > 0}

# Test widget pagination via al_widget_community or widget_community.php?act=a_get_posts
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://vk.com/"}

GROUPS = [
    (217173712, "ds22", "vk.ru/public217173712", "ВК МБДОУ № 22 Солнышко"),
    (216890469, "patriot", "vk.ru/public216890469", "ВК Отряд Юный Патриот СОШ № 33"),
    (211382737, "ssh33", "vk.ru/ssh33", "ВКонтакте школы № 33"),
    (212596723, "ksp", "vk.ru/public212596723", "ВК Коммунарского СП"),
    (211826121, "molodezh", "vk.ru/public211826121", "ВК Молодёжь Коммунарского СП"),
]

# Also search widget HTML for big image URLs (size >= 400 or quality=95 with full url)
def parse_widget_photos(html, gid):
    # VK widget embeds wall posts with <a ... onclick="showPhoto(...)"> or background-image / img src
    # Best full URLs are in data-src_big or background-image or img src without size=75x / 130x
    items = []
    # Split by post block
    blocks = re.split(r'(?=<div[^>]*class="[^"]*wcommunity_post[^"]*")', html)
    for b in blocks:
        m_post = re.search(rf'wall-{gid}_(\d+)', b)
        post_url = f"https://vk.ru/wall-{gid}_{m_post.group(1)}" if m_post else f"https://vk.ru/public{gid}"
        m_txt = re.search(r'<div[^>]*class="[^"]*wall_post_text[^"]*"[^>]*>([\s\S]*?)</div>', b)
        txt = unescape(re.sub(r'<[^>]+>', ' ', m_txt.group(1))) if m_txt else ""
        txt = re.sub(r'\s+', ' ', txt).strip()[:260]
        m_dt = re.search(r'class="[^"]*wcommunity_post_date[^"]*"[^>]*>([\s\S]*?)<', b)
        dt = unescape(m_dt.group(1)).strip() if m_dt else ""
        # Collect all URLs from this block
        raw_urls = re.findall(r'https://sun[\w.-]+\.(?:userapi|vkuserphoto)\.ru/[^\s"\'&<>\\)]+(?:\?[^\s"\'<>\\)]*)?', b)
        seen_base = set()
        for u in raw_urls:
            u = unescape(u).rstrip(")")
            # Skip tiny square thumbnails (75x, 130x, 100x, 50x, 200x)
            if re.search(r'size=(?:[1-9]\d|1\d\d|2\d\d)x', u):
                continue
            if "type=album" in u and "size=" in u:
                m_s = re.search(r'size=(\d+)x', u)
                if m_s and int(m_s.group(1)) < 350:
                    continue
            if "crop=0,0,2557" in u or "crop=28,11,1223" in u:
                continue  # community cover
            base = u.split("?")[0]
            if base in seen_base:
                continue
            seen_base.add(base)
            items.append((post_url, dt, txt, u))
    return items

added = []
for gid, slug, src_site, album in GROUPS:
    # First get initial widget HTML (also grab any hash or offset)
    url = f"https://vk.com/widget_community.php?gid={gid}&mode=4&wide=1&height=2000"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        raw = urllib.request.urlopen(req, timeout=20).read()
        html = raw.decode("cp1251", "replace")
    except Exception as e:
        print(f"ERR {slug}: {e}")
        continue
    items = parse_widget_photos(html, gid)
    print(f"{slug}: initial items={len(items)}")
    # Test pagination via widget_community.php POST act=load_posts (standard VK embed button!)
    for offset in [10, 20, 30, 40, 50]:
        try:
            body = urllib.parse.urlencode({"act": "load_posts", "al": "1", "gid": str(gid), "offset": str(offset)}).encode("utf-8")
            req2 = urllib.request.Request(
                "https://vk.com/widget_community.php",
                data=body,
                headers={**HEADERS, "Content-Type": "application/x-www-form-urlencoded", "X-Requested-With": "XMLHttpRequest"},
            )
            r2 = urllib.request.urlopen(req2, timeout=20).read().decode("cp1251", "replace")
            if "sun" not in r2 or len(r2) < 400:
                break
            more = parse_widget_photos(r2, gid)
            if not more:
                break
            items.extend(more)
            print(f"  {slug} offset={offset}: +{len(more)}")
        except Exception as e:
            print(f"  {slug} offset={offset} err: {e}")
            break

    # Download unique images
    got = 0
    for post_url, dt, txt, img_u in items:
        # For ksp & molodezh filter to Verkhnegrushevsky/school/park/monument/ds22/subbotnik!
        if slug in ("ksp", "molodezh"):
            low = txt.lower()
            if txt and not any(k in low for k in ["верхнегруш", "сош", "школ", "семейн", "сквер", "парк", "древонасад", "памятник", "обелиск", "субботник", "дон помнит", "солнышк", "ксагорарис"]):
                continue
        try:
            req_i = urllib.request.Request(img_u, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://vk.com/"})
            d = urllib.request.urlopen(req_i, timeout=20).read()
            if len(d) < 14000:
                continue
            sha = hashlib.sha256(d).hexdigest()
            if sha in existing_sha:
                continue
            with Image.open(io.BytesIO(d)) as im:
                w, ht = im.size
            if w < 320 or ht < 220:
                continue
            existing_sha.add(sha)
            fname = f"vkw-{slug}-{sha[:8]}.jpg"
            (OUT_DIR / fname).write_bytes(d)
            added.append({"file": f"assets/photos/{fname}", "group": slug, "source_site": src_site, "album": album, "post_url": post_url, "date_raw": dt, "text": txt, "width": w, "height": ht})
            got += 1
        except Exception:
            continue
    print(f"  {slug}: downloaded +{got} NEW unique photos")

Path(ROOT / "research" / "vk_widget_extra_photos.json").write_text(json.dumps(added, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE VK WIDGET EXTRA: +{len(added)} NEW unique photos")
