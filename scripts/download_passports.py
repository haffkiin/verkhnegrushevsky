import urllib.request
import re
from pathlib import Path

OUT_DIR = Path("research/passports")
OUT_DIR.mkdir(parents=True, exist_ok=True)

url = "http://www.kommunarskoe.ru/settlement/pasport/"
req = urllib.request.Request(url, headers={"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"})
raw = urllib.request.urlopen(req, timeout=20).read()
text = raw.decode("utf-8", "replace")

matches = list(re.finditer(r'href=["\'](/netcat_files/167/198/[^"\']+)["\']', text, re.I))
print(f"Found {len(matches)} passport files:")
results = []
for i, m in enumerate(matches):
    href = m.group(1)
    ctx_raw = text[max(0, m.start() - 500): m.end() + 120]
    ctx = re.sub(r'<[^>]+>', ' ', ctx_raw)
    ctx = re.sub(r'\s+', ' ', ctx).strip()
    print(f"  [{i}] {href} || {ctx[-220:]}")
    results.append((i, href, ctx))

# Download the newest 3 (or all 10 if small)
for i, href, ctx in results[:4]:
    furl = "http://www.kommunarskoe.ru" + href
    try:
        r = urllib.request.Request(furl, headers={"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"})
        with urllib.request.urlopen(r, timeout=25) as resp:
            cd = resp.headers.get("Content-Disposition", "")
            ct = resp.headers.get("Content-Type", "")
            data = resp.read()
        ext = ".bin"
        if data[:4] == b"%PDF":
            ext = ".pdf"
        elif data[:4] == b"PK\x03\x04":
            ext = ".docx"
        elif data[:4] == b"\xd0\xcf\x11\xe0":
            ext = ".doc"
        elif b"rtf" in data[:16].lower():
            ext = ".rtf"
        p = OUT_DIR / f"passport_{i}{ext}"
        p.write_bytes(data)
        print(f"  DOWNLOADED [{i}] -> {p.name} ({len(data)} bytes) ct={ct} cd={cd}")
    except Exception as e:
        print(f"  ERR [{i}]: {e}")
