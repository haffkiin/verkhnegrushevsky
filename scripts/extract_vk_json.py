"""Extract full embedded JSON data from research/vk_ssh33.html, research/vk_octobdonland.html,
plus probe public VK wall/albums pages and Telegram history pagination (t.me/s/octobdonland?before=...).
"""
import hashlib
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
        enc = "cp1251" if b"windows-1251" in raw[:4000].lower() else "utf-8"
        return raw.decode(enc, errors="replace")


def parse_vk_embedded(slug: str):
    txt = (RESEARCH / f"vk_{slug}.html").read_text(encoding="utf-8", errors="replace")
    print(f"\n=== EMBEDDED JSON: vk_{slug}.html ===")
    # Extract cover, description, address, contacts, links, subscribers, posts!
    for field in ["name", "screen_name", "description", "status", "site", "members_count", "addresses", "contacts", "links"]:
        hits = re.findall(rf'"{field}":("[^"]{{1,350}}"|\d+|\[[^\]]{{0,400}}\])', txt)
        if hits:
            sample = hits[0][:300]
            if field in ("name", "screen_name", "description", "status", "site", "members_count"):
                print(f"  {field}: {sample}")

    # Extract all embedded posts with text & photos
    # Look for "post_type":"post" or "owner_id":-211382737,"id":...
    gid_m = re.search(r'"id":(\d+),"name":"[^"]*(?:СОШ|Октябрьск)', txt)
    print("  group header hit:", gid_m.group(0)[:180] if gid_m else None)

    # Extract ALL unique text fields belonging to posts (longer than 40 chars containing Cyrillic)
    post_texts = []
    seen_t = set()
    for m in re.finditer(r'"date":(\d{9,10}).{0,120}"text":"((?:\\.|[^"\\]){20,2500})"', txt):
        ts = int(m.group(1))
        raw_t = m.group(2)
        try:
            t = json.loads(f'"{raw_t}"')
        except Exception:
            t = raw_t
        t_clean = re.sub(r"\s+", " ", unescape(t)).strip()
        if t_clean and t_clean not in seen_t and ts > 1600000000:
            seen_t.add(t_clean)
            import datetime
            dt = datetime.datetime.fromtimestamp(ts).strftime("%d.%m.%Y")
            post_texts.append({"date": dt, "ts": ts, "text": t_clean})

    print(f"  extracted embedded posts: {len(post_texts)}")
    for p in post_texts[:15]:
        print(f"    [{p['date']}] {p['text'][:180]}")

    # Extract max.ru / t.me / vk.ru links inside JSON
    for label, pat in [
        ("max", r"max\.ru\\?/[A-Za-z0-9_./-]+"),
        ("tg", r"t\.me\\?/[A-Za-z0-9_]+"),
        ("vk_links", r"vk\.(?:com|ru)\\?/(?:ssh33|octobdonland|album-\d+_\d+|club\d+|public\d+|[a-z0-9_]{4,25})"),
    ]:
        hits = sorted(set(x.replace("\\/", "/") for x in re.findall(pat, txt, re.I)))
        if hits:
            print(f"  {label}: {hits[:20]}")

    # Extract photo URLs grouped by base photo ID, picking largest width!
    best_photos = {}
    for m in re.finditer(r'"url":"(https?:\\?/\\?/sun\d+-\d+\.userapi\.com\\?/[^"]+)","width":(\d+),"height":(\d+)', txt):
        u = m.group(1).replace("\\/", "/").replace("&amp;", "&")
        w, h = int(m.group(2)), int(m.group(3))
        if w < 500 or h < 300:
            continue
        # Key by path before ?
        key = u.split("?")[0]
        if key not in best_photos or w * h > best_photos[key]["w"] * best_photos[key]["h"]:
            best_photos[key] = {"url": u, "w": w, "h": h}
    # Also fallback impf cover/large URLs
    print(f"  high-res embedded photos (>=500x300): {len(best_photos)}")
    for k, v in list(best_photos.items())[:8]:
        print(f"    {v['w']}x{v['h']} {v['url'][:120]}")
    return {"posts": post_texts, "photos": list(best_photos.values())}


def probe_vk_wall_widget(gid: str, label: str):
    u = f"https://vk.com/widget_community.php?gid={gid}&mode=4&wide=1&height=600"
    try:
        html = fetch(u)
        (RESEARCH / f"vk_widget_{gid}.html").write_text(html, encoding="utf-8")
        print(f"\n=== WIDGET {label} ({gid}): {len(html)} chars ===")
        posts = re.findall(r'class="wall_post_text[^"]*"[^>]*>(.*?)</div>', html, re.S | re.I)
        print(f"  widget wall_post_text: {len(posts)}")
        for p in posts[:10]:
            print("   WPOST:", re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", p)))[:200])
        uapi = sorted(set(re.findall(r'https?://sun\d+-\d+\.userapi\.com/[^"\'<> \n)]+', html)))
        print(f"  widget imgs: {len(uapi)}")
        return uapi
    except Exception as e:
        print(f"  widget ERR {gid}: {e}")
        return []


def crawl_tg_octobdonland_pages(max_pages: int = 8):
    print("\n=== TG PAGINATION: octobdonland ===")
    before = None
    all_msgs = {}
    for pg in range(max_pages):
        url = f"https://t.me/s/octobdonland" + (f"?before={before}" if before else "")
        try:
            html = fetch(url)
        except Exception as e:
            print(f"  TG page {pg} ERR: {e}")
            break
        blocks = re.findall(r'data-post="([^"]+)"(.*?)(?=data-post="|$)', html, re.S)
        if not blocks:
            break
        ids = []
        for post_id, chunk in blocks:
            num = re.search(r"/(\d+)$", post_id)
            if num:
                ids.append(int(num.group(1)))
            txt_m = re.findall(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S | re.I)
            txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", txt_m[0]))).strip() if txt_m else ""
            dt_m = re.findall(r'datetime="([^"]+)"', chunk)
            dt = dt_m[0][:10] if dt_m else ""
            if post_id not in all_msgs and txt:
                all_msgs[post_id] = {"id": post_id, "url": f"https://t.me/{post_id}", "date": dt, "text": txt[:600]}
        if not ids:
            break
        before = min(ids)
        time.sleep(0.2)
    vg_hits = [m for m in all_msgs.values() if any(k in m["text"].lower() for k in ["верхнегруш", "сош № 33", "сош 33", "сош №33", "ксагорарис", "солнышко", "семейный", "совхоз-10", "коммунарск", "новосветлов"])]
    print(f"  TG total scanned={len(all_msgs)}, VG/Komm hits={len(vg_hits)}")
    for h in vg_hits[:10]:
        print(f"    [{h['date']}] {h['url']} -> {h['text'][:160]}")
    return list(all_msgs.values()), vg_hits


def main():
    ssh33 = parse_vk_embedded("ssh33")
    octob = parse_vk_embedded("octobdonland")
    w1 = probe_vk_wall_widget("211382737", "ssh33")
    w2 = probe_vk_wall_widget("148361848", "octobdonland")
    tg_all, tg_vg = crawl_tg_octobdonland_pages(10)

    # Also test max.ru/id6125011930_gos
    try:
        mhtml = fetch("https://max.ru/id6125011930_gos")
        mt = re.findall(r"<title[^>]*>(.*?)</title>", mhtml, re.S | re.I)
        print(f"\n=== MAX.RU: id6125011930_gos -> {len(mhtml)} chars title={mt} ===")
    except Exception as e:
        print(f"\n=== MAX.RU ERR: {e} ===")

    out = {
        "ssh33": ssh33,
        "octobdonland": octob,
        "widget_ssh33_imgs": w1,
        "widget_octob_imgs": w2,
        "tg_octobdonland_vg": tg_vg,
        "tg_octobdonland_sample": tg_all[-10:],
    }
    (RESEARCH / "vk_tg_extracted.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nSAVED research/vk_tg_extracted.json")


if __name__ == "__main__":
    main()
