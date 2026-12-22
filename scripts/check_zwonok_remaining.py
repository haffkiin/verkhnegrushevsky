import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Check zwonok.ucoz.ru/photo/ raw HTML for album links /_ph/
req = urllib.request.Request("https://zwonok.ucoz.ru/photo/", headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
print("zwonok /photo/ bytes:", len(html))
print("sample /photo/ links:", sorted(set(re.findall(r'/photo/[^"\'\s?#<>]+', html)))[:30])
print("sample /_ph/ links:", sorted(set(re.findall(r'/_ph/[^"\'\s?#<>]+', html)))[:20])

# Also check how many photos exist in research/zwonok_full.json + research/zwonok_monthly.json
for rel in ["research/zwonok_full.json", "research/zwonok_monthly.json"]:
    p = ROOT / rel
    if p.exists():
        txt = p.read_text(encoding="utf-8", errors="replace")
        urls = set(re.findall(r'https?://[^"\'\s]+\.(?:jpg|jpeg|png)', txt, re.I))
        print(f"{rel}: {len(urls)} image urls")
