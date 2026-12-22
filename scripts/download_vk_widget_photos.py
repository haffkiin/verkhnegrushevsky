"""Download full-resolution photos from vk_widget_211382737.html (ssh33 December 2026 posts)
and vk_ssh33.html cover image.
"""
import hashlib
import json
import re
import ssl
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0"}


def dl(url: str, name_prefix: str):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            data = r.read()
            if len(data) < 12000:
                return None
            h = hashlib.sha256(data).hexdigest()[:8]
            ext = ".jpg" if data[:2] == b"\xff\xd8" else ".png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ""
            if not ext:
                return None
            fn = f"{name_prefix}-{h}{ext}"
            (PHOTOS_DIR / fn).write_bytes(data)
            # parse JPEG size
            w = ht = 0
            if ext == ".jpg":
                i = 2
                while i + 9 < len(data):
                    if data[i] != 0xFF:
                        i += 1
                        continue
                    m = data[i + 1]
                    if m in (0xC0, 0xC1, 0xC2):
                        ht = int.from_bytes(data[i + 5:i + 7], "big")
                        w = int.from_bytes(data[i + 7:i + 9], "big")
                        break
                    if m in (0xD8, 0xD9, 0x01) or 0xD0 <= m <= 0xD7:
                        i += 2
                    else:
                        ln = int.from_bytes(data[i + 2:i + 4], "big")
                        if ln < 2:
                            break
                        i += 2 + ln
            return fn, w, ht, len(data)
    except Exception as e:
        return None


def main():
    saved = []
    # 1. Cover from vk_ssh33.html
    vk_html = (RESEARCH / "vk_ssh33.html").read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r'(https?:\\?/\\?/sun\d+-\d+\.userapi\.com\\?/impf\\?/[^"]+?size=1920x768[^"]*)', vk_html):
        u = unescape(m.group(1)).replace("\\/", "/").replace("&amp;", "&")
        res = dl(u, "vk-ssh33-cover")
        if res:
            print("COVER:", res)
            saved.append({"file": f"assets/photos/{res[0]}", "width": res[1], "height": res[2], "bytes": res[3], "title": "Обложка сообщества МБОУ СОШ № 33 ВКонтакте", "source_url": u, "source_page": "https://vk.ru/ssh33", "album": "Сообщество vk.ru/ssh33", "date": "2026"})
        break

    # 2. Photos from school-own posts in vk_widget_211382737.html
    wh = (RESEARCH / "vk_widget_211382737.html").read_text(encoding="utf-8", errors="replace")
    chunks = re.findall(r'id="post(-?\d+_\d+)"(.*?)(?=id="post-?\d+_\d+"|$)', wh, re.S)
    for pid, ch in chunks:
        txt_m = re.findall(r'class="wall_post_text[^"]*"[^>]*>(.*?)</div>', ch, re.S | re.I)
        txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", txt_m[0]))).strip() if txt_m else ""
        if not any(k in txt.lower() for k in ["мбоу сош № 33", "мбоу сош №33", "верхнегруш", "ксагорар"]):
            continue
        dt_m = re.findall(r'class="rel_date"[^>]*>(.*?)</span>', ch, re.S | re.I)
        dt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", dt_m[0]))).strip() if dt_m else "12.2026"
        # Grab ig2 URLs and upgrade cs= param to 1080x0 (or inspect raw)
        ig_urls = sorted(set(unescape(u).replace("&amp;", "&") for u in re.findall(r'https://sun\d+-\d+\.userapi\.com/s/v1/ig2/[^"\'<>\s)]+', ch) if "ava=1" not in u))
        print(f"Post {pid} ({dt}): {len(ig_urls)} ig2 urls | {txt[:90]}")
        for idx, iu in enumerate(ig_urls):
            # Request largest size by swapping cs=... if present
            big = re.sub(r"&cs=\d+x\d+", "&cs=1080x0", iu)
            res = dl(big, f"vk-ssh33-{pid.split('_')[1]}-{idx+1}")
            if not res:
                res = dl(iu, f"vk-ssh33-{pid.split('_')[1]}-{idx+1}")
            if res:
                print("  SAVED:", res)
                saved.append({
                    "file": f"assets/photos/{res[0]}",
                    "width": res[1],
                    "height": res[2],
                    "bytes": res[3],
                    "title": txt[:110],
                    "source_url": big,
                    "source_page": f"https://vk.ru/wall{pid}",
                    "album": "Сообщество vk.ru/ssh33 (декабрь 2026)",
                    "date": dt,
                })

    (RESEARCH / "vk_downloaded.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"TOTAL VK PHOTOS SAVED: {len(saved)}")


if __name__ == "__main__":
    main()
