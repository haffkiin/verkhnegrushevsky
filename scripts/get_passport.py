import re
import ssl
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
        return r.read(), r.geturl(), r.headers.get("Content-Type", "")


raw, fin, ct = fetch("http://www.kommunarskoe.ru/settlement/pasport/")
enc = "cp1251" if b"windows-1251" in raw[:4000].lower() else "utf-8"
html = raw.decode(enc, errors="replace")
# Print ALL hrefs containing pasport, upload, download, files, or 2025
hits = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)))
interesting = [h for h in hits if any(k in h.lower() for k in ["pasport", "upload", "down", "file", "doc", "pdf", "2025", "get"])]
print("Interesting links on /settlement/pasport/:")
for h in interesting[:30]:
    print(" ", h)

# Also look for Скачать anchors
for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.S | re.I):
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(m.group(2)))).strip()
    if "скач" in txt.lower() or "паспорт" in txt.lower() or "doc" in txt.lower():
        print("  ANCHOR:", txt[:60], "->", m.group(1))
