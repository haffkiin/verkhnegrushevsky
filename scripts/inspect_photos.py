import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
ps = json.loads((ROOT / "site" / "data" / "photos.json").read_text(encoding="utf-8"))

print(f"Total manifest photos: {len(ps)}")
print("Categories:", dict(Counter(p["category"] for p in ps)))
print("Sources:", dict(Counter(p["source_site"] for p in ps)))
print("\nTop albums:")
for a, c in Counter(p["album"] for p in ps).most_common(20):
    print(f"  {c:3d}  {a}")

print("\nLargest 25 photos:")
for p in sorted(ps, key=lambda x: x["width"] * x["height"], reverse=True)[:25]:
    print(f"  {p['id']} | {p['width']}x{p['height']} | {p['bytes']//1024:4d}KB | {p['category']:8s} | {p['file']} | {p['title'][:55]}")

print("\nWikimedia files:")
for fn in ["vg-river-grushevka.jpg", "vg-kamenolomni.jpg"]:
    fp = PHOTOS_DIR / fn
    print(f"  {fn}: exists={fp.exists()} bytes={fp.stat().st_size if fp.exists() else 0}")

print("\nSocial links in zwonok pages:")
zw_html = (ROOT / "research" / "zwonok_home.html").read_text(encoding="utf-8", errors="replace")
pat = r"https?://(?:vk\.com|vk\.ru|t\.me|ok\.ru|max\.ru|youtube\.com|rutube\.ru)[^\"'<> \n]+"
print(" ", sorted(set(re.findall(pat, zw_html, re.I))))

# Also inspect zwonok/index/2026/0-557 and zwonok/news!
for fn in ["zwonok_page_0_557.html", "zwonok_news_root.html", "zwonok_home.html"]:
    h = (ROOT / "research" / fn).read_text(encoding="utf-8", errors="replace")
    soc = sorted(set(re.findall(pat, h, re.I)))
    if soc:
        print(f"  {fn} social:", soc[:20])

# Look for ALL /index/2026 or /index/ links matching month names or school events in zwonok_home.html
zw = json.loads((ROOT / "research" / "zwonok_full.json").read_text(encoding="utf-8"))
print(f"\nzwonok home_links total: {len(zw['home_links'])}")
print("Sample 2024-2026 links:")
for lk in zw["home_links"]:
    if any(k in lk["url"].lower() or k in lk["label"].lower() for k in ["2024", "2025", "2026", "январ", "феврал", "март", "апрел", "май", "мае", "июн", "август", "сентябр", "октябр", "ноябр", "декабр", "истор", "точка"]):
        print(" ", lk["label"][:55], "->", lk["url"])
