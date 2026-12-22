import json
import re
import ssl
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"}

# 1. Inspect saved vk_ssh33.html for embedded group metadata, 'верхнегруш', userapi URLs, album/wall IDs
for slug in ["ssh33", "octobdonland"]:
    txt = (RESEARCH / f"vk_{slug}.html").read_text(encoding="utf-8", errors="replace")
    print(f"\n=== INSPECT vk_{slug}.html ({len(txt)} chars) ===")
    for m in re.finditer(r"верхнегруш.{0,120}", txt, re.I):
        print("  VG HIT:", re.sub(r"\s+", " ", m.group(0)))
    # Check userapi domains
    uapi = re.findall(r"https?:\\?/\\?/[a-z0-9.-]*userapi\.com\\?/[^\"'<>\s)]+", txt, re.I)
    print(f"  raw userapi hits: {len(uapi)}")
    for sample in uapi[:8]:
        print("   ", sample.replace("\\/", "/")[:140])
    # Check group id / screen name / albums / max / telegram
    gids = sorted(set(re.findall(r'"group_id":(\d+)|club(\d+)|public(\d+)', txt)))
    flat_gids = sorted(set(x for tup in gids for x in tup if x))
    print("  group IDs:", flat_gids[:15])
    for pat_name, pat in [
        ("tg", r"t\.me\\?/[A-Za-z0-9_]+"),
        ("max", r"max\.ru\\?/[A-Za-z0-9_./-]+"),
        ("albums", r"album-\d+_\d+"),
        ("walls", r"wall-\d+_\d+"),
    ]:
        hits = sorted(set(x.replace("\\/", "/") for x in re.findall(pat, txt, re.I)))
        if hits:
            print(f"  {pat_name} ({len(hits)}):", hits[:12])

# 2. Check m.vk.com/ssh33 (mobile SSR often works much cleaner!)
for url in ["https://m.vk.com/ssh33", "https://m.vk.ru/ssh33"]:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            raw = r.read()
            enc = "cp1251" if b"windows-1251" in raw[:4000].lower() else "utf-8"
            html = raw.decode(enc, errors="replace")
            (RESEARCH / "vk_mobile_ssh33.html").write_text(html, encoding="utf-8")
            title = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            wall_items = re.findall(r'class="wall_item[^"]*"|data-post-id="([^"]+)"', html)
            print(f"\n=== MOBILE {url} -> {len(raw)}B enc={enc} title={title} wall_items={len(wall_items)} ===")
            # Check texts
            posts = re.findall(r'class="pi_text[^"]*"[^>]*>(.*?)</div>', html, re.S | re.I)
            print(f"  pi_text posts: {len(posts)}")
            for p in posts[:5]:
                print("   POST:", re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", p)))[:200])
            imgs = re.findall(r'https?://sun\d+-\d+\.userapi\.com/[^"\'<> \n)]+', html)
            print(f"  mobile userapi imgs: {len(imgs)}")
            for im in imgs[:5]:
                print("   IMG:", im[:140])
            break
    except Exception as e:
        print(f"  MOBILE ERR {url}: {e}")
