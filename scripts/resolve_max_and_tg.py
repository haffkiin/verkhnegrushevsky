import json
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0"}

# 1. Resolve clck.ru links to real max.ru URLs
for label, url in [
    ("Коммунарское поселение (MAX)", "https://clck.ru/3SNY3U"),
    ("Октябрьский район (MAX)", "https://clck.ru/3QVeAj"),
]:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15, context=CTX) as r:
            print(f"{label}: {url} -> {r.geturl()} ({r.status})")
    except Exception as e:
        print(f"{label}: ERR {e}")

# 2. List downloaded TG photos from research/tg_octob_vg_hits.json
tg = json.loads((RESEARCH / "tg_octob_vg_hits.json").read_text(encoding="utf-8"))
print(f"\nDownloaded TG photos: {len(tg['downloaded_photos'])}")
for p in tg["downloaded_photos"]:
    print(f"  {p['file']} | {p['date']} | {p['bytes']//1024}KB | {p['post_url']} | {p['post_title'][:80]}")
