"""
Download real photos discovered in research/zwonok_full.json and research/kommunarskoe_full.json
into site/assets/photos/ with deduplication, size/format verification, and manifest generation.
Run this after crawl_all.py finishes.
"""
import hashlib
import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
DATA_DIR = ROOT / "site" / "data"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
}

SKIP_SUBSTRINGS = [
    "counter", "liveinternet", "banner", "gosuslugi", "coat_of_arms", "logo",
    "icon", "button", "smile", "avatar", "s.gif", "pixel", "widget", "det.telef",
    "kachestvo_pitanija", "zdorov_pitan", "kl.rukovodstvo", "noko-1", "drugoe_delo",
    "polk.png", "80_let_pobedy", "0e1e282e", "risunok1.png",
]


def is_junk(url: str) -> bool:
    low = url.lower()
    return any(s in low for s in SKIP_SUBSTRINGS)


def sniff_image_size(data: bytes):
    # JPEG
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h = int.from_bytes(data[i + 5:i + 7], "big")
                w = int.from_bytes(data[i + 7:i + 9], "big")
                return w, h, ".jpg"
            if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
            else:
                if i + 4 > len(data):
                    break
                ln = int.from_bytes(data[i + 2:i + 4], "big")
                if ln < 2:
                    break
                i += 2 + ln
        return 0, 0, ".jpg"
    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return w, h, ".png"
    # GIF
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        w = int.from_bytes(data[6:8], "little")
        h = int.from_bytes(data[8:10], "little")
        return w, h, ".gif"
    # WEBP
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return 0, 0, ".webp"
    return 0, 0, ""


def download_one(url: str, referer: str = "https://zwonok.ucoz.ru/"):
    hdrs = dict(HEADERS)
    hdrs["Referer"] = referer
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=25, context=CTX) as resp:
        data = resp.read()
        ct = resp.headers.get("Content-Type", "")
        if "text/html" in ct.lower():
            return None
        return data


def categorize(title: str, album: str, page_url: str) -> str:
    txt = f"{title} {album} {page_url}".lower()
    if any(k in txt for k in ["истор", "istor", "архив", "музе", "ветера", "ксагорар", "войн", "побед", "свеч", "солдат", "вахта"]):
        return "history"
    if any(k in txt for k in ["точка роста", "tochka", "лабор", "робот", "технолог", "медиацентр"]):
        return "tochka"
    if any(k in txt for k in ["спорт", "кросс", "президентск", "пожар", "соревнован", "старт"]):
        return "sport"
    if any(k in txt for k in ["1 сентябр", "линейк", "выпуск", "последн", "школ", "урок", "класс"]):
        return "school"
    if any(k in txt for k in ["древо", "субботник", "сквер", "посёл", "посел", "храм", "часов", "природ", "улиц"]):
        return "village"
    if any(k in txt for k in ["праздн", "фестивал", "конкурс", "смотр", "лидер", "акци", "движени", "первы", "галактик", "юид"]):
        return "events"
    return "archive"


def main():
    candidates = []
    zwonok_path = RESEARCH / "zwonok_full.json"
    if zwonok_path.exists():
        zw = json.loads(zwonok_path.read_text(encoding="utf-8"))
        for p in zw.get("resolved_photos", []):
            candidates.append({
                "url": p["full_url"],
                "fallback_url": p.get("thumb_url", ""),
                "source_site": "zwonok.ucoz.ru",
                "source_page": p.get("source_page", "https://zwonok.ucoz.ru/photo/"),
                "album": p.get("album_title", ""),
                "title": p.get("title", ""),
                "date": p.get("date", ""),
                "referer": "https://zwonok.ucoz.ru/",
            })
        for p in zw.get("page_inline_photos", []):
            candidates.append({
                "url": p["full_url"],
                "fallback_url": "",
                "source_site": "zwonok.ucoz.ru",
                "source_page": p.get("source_page", "https://zwonok.ucoz.ru/"),
                "album": p.get("album_title", ""),
                "title": p.get("title", ""),
                "date": p.get("date", ""),
                "referer": "https://zwonok.ucoz.ru/",
            })

    komm_path = RESEARCH / "kommunarskoe_full.json"
    if komm_path.exists():
        km = json.loads(komm_path.read_text(encoding="utf-8"))
        for path, pdata in km.items():
            for im in pdata.get("images", []):
                candidates.append({
                    "url": im,
                    "fallback_url": "",
                    "source_site": "kommunarskoe.ru",
                    "source_page": pdata.get("url", ""),
                    "album": pdata.get("title", ""),
                    "title": pdata.get("title", ""),
                    "date": "",
                    "referer": "http://www.kommunarskoe.ru/",
                })

    # Optional extra curated list (from shahteparh / octobdonland / obr-octob / wiki)
    extra_path = RESEARCH / "extra_photos.json"
    if extra_path.exists():
        for item in json.loads(extra_path.read_text(encoding="utf-8")):
            candidates.append(item)

    print(f"Total photo candidates: {len(candidates)}")
    seen_urls = set()
    seen_hashes = set()
    manifest = []
    ok_count = 0
    for idx, c in enumerate(candidates):
        u = c["url"].strip()
        if not u or u in seen_urls or is_junk(u):
            continue
        seen_urls.add(u)
        try:
            data = download_one(u, c.get("referer", u))
            if (not data or len(data) < 6000) and c.get("fallback_url"):
                u = c["fallback_url"]
                data = download_one(u, c.get("referer", u))
            if not data or len(data) < 6000:
                continue
            h = hashlib.sha256(data).hexdigest()
            if h in seen_hashes:
                continue
            w, ht, ext = sniff_image_size(data)
            if not ext or ext == ".gif":
                continue
            if w and ht and (w < 260 or ht < 180):
                continue
            seen_hashes.add(h)
            slug = f"vg-{ok_count + 1:03d}-{h[:8]}{ext}"
            out_file = PHOTOS_DIR / slug
            out_file.write_bytes(data)
            title = re.sub(r"\s+", " ", (c.get("title") or "").strip())
            album = re.sub(r"\s+", " ", (c.get("album") or "").strip())
            # Remove boilerplate suffixes
            title = re.sub(r"\s*[-|–—]\s*(МОУ СОШ|МБОУ СОШ|Официальный сайт).*$", "", title, flags=re.I).strip()
            album = re.sub(r"\s*[-|–—]\s*(МОУ СОШ|МБОУ СОШ|Официальный сайт).*$", "", album, flags=re.I).strip()
            if not title:
                title = album or f"Архивное фото ({c['source_site']})"
            cat = categorize(title, album, c.get("source_page", ""))
            manifest.append({
                "id": f"ph-{ok_count + 1:03d}",
                "file": f"assets/photos/{slug}",
                "width": w,
                "height": ht,
                "bytes": len(data),
                "title": title,
                "album": album,
                "date": c.get("date", ""),
                "category": cat,
                "source_site": c["source_site"],
                "source_page": c.get("source_page", ""),
                "source_url": u,
                "sha256": h[:16],
                "verified_caption": bool(c.get("title") and c["title"].strip()),
            })
            ok_count += 1
            if ok_count % 10 == 0:
                print(f"  downloaded {ok_count} photos...")
            time.sleep(0.05)
            if ok_count >= 140:
                break
        except Exception as e:
            pass

    (DATA_DIR / "photos.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: saved {len(manifest)} verified unique photos to {PHOTOS_DIR} and manifest to site/data/photos.json")


if __name__ == "__main__":
    main()
