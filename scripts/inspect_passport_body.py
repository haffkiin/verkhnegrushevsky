import urllib.request
import re
from pathlib import Path

OUT = Path("research/passport_inspect.txt")
urls = [
    "http://www.kommunarskoe.ru/settlement/pasport/",
    "http://www.kommunarskoe.ru/index.php?id=170",
]
lines = []
for u in urls:
    lines.append(f"=== {u} ===")
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "VerkhnegrushevskyPortalBot/1.0 (+local village history archive)"})
        raw = urllib.request.urlopen(req, timeout=20).read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("windows-1251", "replace")
        lines.append(f"bytes={len(raw)}")
        # Find all links mentioning pasport, doc, pdf, xls, download, скачать, 2024, 2025, 2026
        for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>', text, re.I):
            href = m.group(1)
            label = re.sub(r'<[^>]+>', ' ', m.group(2))
            label = re.sub(r'\s+', ' ', label).strip()
            low = (href + " " + label).lower()
            if any(k in low for k in ["pasport", "паспорт", ".doc", ".pdf", ".xls", ".zip", ".rar", "download", "скачат", "2025", "2024", "2026", "upload", "files", "media"]):
                lines.append(f"  LINK: {href} || {label[:140]}")
        # Also print text around "паспорт" or "верхнегруш"
        plain = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', text, flags=re.I)
        plain = re.sub(r'<[^>]+>', ' ', plain)
        plain = re.sub(r'\s+', ' ', plain)
        for kw in ["Паспорт", "Верхнегрушевск", "численност", "населен", "дворов", "хозяйств"]:
            idx = plain.lower().find(kw.lower())
            if idx != -1:
                lines.append(f"  CTX[{kw}]: {plain[max(0,idx-120):idx+300]}")
    except Exception as e:
        lines.append(f"  ERR: {e}")

OUT.write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines[:120]))
