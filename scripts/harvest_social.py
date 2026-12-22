"""Deep-harvest public Telegram channel t.me/s/octobdonland for posts & photos about
Верхнегрушевский, школа № 33, д/с № 22 Солнышко, сквер Семейный, Ксагорарис, Коммунарское.
Also extracts full post texts and photos from vk.com/widget_community.php?gid=211382737 (ssh33).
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

VG_RE = re.compile(
    r"верхнегруш|сош\s*№?\s*33|школ[а-я]*\s*№?\s*33|ксагорарис|д/?с\s*№?\s*22|детсад[а-я]*\s*№?\s*22|«солнышко»|совхоз-?10|железнодорожн[а-я]+\s+в\s+п\.?\s*верхнегруш|сквер[а-я]*\s*«семейный»|коммунарск",
    re.I,
)


def fetch(url, retries: int = 3):
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
                raw = r.read()
                enc = "cp1251" if b"windows-1251" in raw[:4000].lower() else "utf-8"
                return raw.decode(enc, errors="replace")
        except Exception as e:
            last_err = e
            time.sleep(0.6 * (attempt + 1))
    raise last_err


def download_img(url: str, prefix: str):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            data = r.read()
            if len(data) < 10000:
                return None
            h = hashlib.sha256(data).hexdigest()[:8]
            ext = ".jpg" if data[:2] == b"\xff\xd8" else ".png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ""
            if not ext:
                return None
            fn = f"{prefix}-{h}{ext}"
            out = PHOTOS_DIR / fn
            if not out.exists():
                out.write_bytes(data)
            return fn, len(data)
    except Exception:
        return None


def harvest_tg_octobdonland(max_pages: int = 80):
    print(f"=== DEEP TG HARVEST: octobdonland (up to {max_pages} pages) ===")
    before = None
    seen = set()
    hits = []
    oldest_date = ""
    for pg in range(max_pages):
        url = "https://t.me/s/octobdonland" + (f"?before={before}" if before else "")
        try:
            html = fetch(url)
        except Exception as e:
            print(f"  page {pg} ERR: {e}")
            break
        blocks = re.findall(r'data-post="([^"]+)"(.*?)(?=data-post="|$)', html, re.S)
        if not blocks:
            break
        ids = []
        for post_id, chunk in blocks:
            num = re.search(r"/(\d+)$", post_id)
            if num:
                ids.append(int(num.group(1)))
            if post_id in seen:
                continue
            seen.add(post_id)
            txt_m = re.findall(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S | re.I)
            txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", txt_m[0]))).strip() if txt_m else ""
            dt_m = re.findall(r'datetime="([^"]+)"', chunk)
            dt = dt_m[0][:10] if dt_m else ""
            if dt and (not oldest_date or dt < oldest_date):
                oldest_date = dt
            if txt and VG_RE.search(txt):
                bg_imgs = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", chunk)
                hits.append({
                    "id": post_id,
                    "url": f"https://t.me/{post_id}",
                    "date": dt,
                    "text": txt[:900],
                    "image_urls": bg_imgs[:6],
                })
        if not ids:
            break
        new_before = min(ids)
        if before is not None and new_before >= before:
            break
        before = new_before
        if (pg + 1) % 10 == 0:
            print(f"  page {pg+1}: scanned={len(seen)} oldest={oldest_date} hits={len(hits)}", flush=True)
        time.sleep(0.08)

    # Sort newest first
    hits.sort(key=lambda x: x["date"], reverse=True)
    # Download photos for Verkhnegrushevsky hits (specifically prioritize Верхнегрушевский/школа 33/сквер/д/с 22)
    downloaded_photos = []
    for h in hits:
        low = h["text"].lower()
        is_direct_vg = any(k in low for k in ["верхнегруш", "сош № 33", "сош 33", "сош №33", "ксагорарис", "семейный", "солнышко", "д/с № 22"])
        if not is_direct_vg:
            continue
        for i, iu in enumerate(h["image_urls"][:3]):
            res = download_img(iu, f"tg-{h['date'].replace('-','')}-{i+1}")
            if res:
                fn, nb = res
                downloaded_photos.append({
                    "file": f"assets/photos/{fn}",
                    "bytes": nb,
                    "date": h["date"],
                    "post_url": h["url"],
                    "post_title": h["text"][:140],
                    "source_site": "t.me/octobdonland",
                    "source_url": iu,
                })

    print(f"  DONE TG: scanned={len(seen)} oldest={oldest_date} hits={len(hits)} direct_vg_photos={len(downloaded_photos)}")
    for h in hits[:20]:
        print(f"    [{h['date']}] {h['url']} ({len(h['image_urls'])} img) -> {h['text'][:140]}")
    out = {
        "oldest_date": oldest_date,
        "scanned_count": len(seen),
        "hits": hits,
        "downloaded_photos": downloaded_photos,
    }
    (RESEARCH / "tg_octob_vg_hits.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


def harvest_vk_ssh33_widget():
    print("\n=== VK SSH33 WIDGET FULL PARSE ===")
    html = (RESEARCH / "vk_widget_211382737.html").read_text(encoding="utf-8", errors="replace")
    # Split posts cleanly
    chunks = re.findall(r'id="post(-?\d+_\d+)"(.*?)(?=id="post-?\d+_\d+"|$)', html, re.S)
    posts = []
    downloaded = []
    for pid, ch in chunks:
        txt_m = re.findall(r'class="wall_post_text[^"]*"[^>]*>(.*?)</div>', ch, re.S | re.I)
        txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", txt_m[0]))).strip() if txt_m else ""
        dt_m = re.findall(r'class="rel_date"[^>]*>(.*?)</span>', ch, re.S | re.I)
        dt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", dt_m[0]))).strip() if dt_m else ""
        imgs = sorted(set(re.findall(r'https?://sun\d+-\d+\.userapi\.com/[^"\'<> \n)]+', ch)))
        # Keep only posts mentioning school 33 / Verkhnegrushevsky OR unique non-repost school posts
        is_vg = any(k in txt.lower() for k in ["33", "ксагорар", "верхнегруш", "наши ребята", "наши ученики", "учащиеся мбоу"])
        pobj = {
            "id": pid,
            "url": f"https://vk.com/wall{pid}",
            "date": dt,
            "is_school_own": is_vg,
            "text": txt[:600],
            "imgs": imgs[:4],
        }
        posts.append(pobj)
        if is_vg:
            for i, iu in enumerate(imgs[:3]):
                res = download_img(iu, f"vk-ssh33-{pid.split('_')[1]}-{i+1}")
                if res:
                    fn, nb = res
                    downloaded.append({
                        "file": f"assets/photos/{fn}",
                        "bytes": nb,
                        "date": dt,
                        "post_url": f"https://vk.com/wall{pid}",
                        "post_title": txt[:140],
                        "source_site": "vk.ru/ssh33",
                        "source_url": iu,
                    })
    print(f"  parsed={len(posts)} school_own_photos_downloaded={len(downloaded)}")
    (RESEARCH / "vk_ssh33_posts.json").write_text(json.dumps({"posts": posts, "downloaded_photos": downloaded}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    harvest_vk_ssh33_widget()
    harvest_tg_octobdonland(max_pages=60)
