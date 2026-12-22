"""Download and extract text from the official 2025 Settlement Passport on kommunarskoe.ru,
and scan t.me/s/octobdonland deeper (back to 2025-03) for Semeyny square & DS-22 posts/photos.
"""
import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0"}


def fetch_bytes(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
        return r.read(), r.geturl()


def grab_passport():
    print("=== PASSPORT 2025 ===")
    raw, fin = fetch_bytes("http://www.kommunarskoe.ru/settlement/pasport/")
    enc = "cp1251" if b"windows-1251" in raw[:4000].lower() else "utf-8"
    html = raw.decode(enc, errors="replace")
    links = re.findall(r'href=["\']([^"\']+\.(?:doc|docx|pdf))["\']', html, re.I)
    print("  doc/pdf links:", links[:10])
    if links:
        doc_url = urllib.parse.urljoin(fin, unescape(links[0]))
        fname = doc_url.split("/")[-1].split("?")[0]
        print(f"  downloading: {doc_url}")
        data, _ = fetch_bytes(doc_url)
        out = RESEARCH / f"passport_2025_{fname}"
        out.write_bytes(data)
        print(f"  saved {out.name} ({len(data)} bytes)")
        # Extract readable UTF-16LE Cyrillic runs (classic Word .doc binary text extraction!)
        if out.suffix.lower() == ".doc":
            txt = data.decode("utf-16le", errors="ignore")
            chunks = re.findall(r"[А-Яа-яЁё0-9№.,;:()\"«»\-–—/ ]{20,}", txt)
            joined = "\n".join(c.strip() for c in chunks if len(c.strip()) > 20)
            (RESEARCH / "passport_2025_text.txt").write_text(joined, encoding="utf-8")
            print(f"  extracted {len(joined)} chars of Russian text from .doc")
            for m in re.finditer(r"верхнегруш.{0,500}", joined, re.I):
                print("  HIT:", m.group(0).replace("\n", " ")[:400])
        elif out.suffix.lower() == ".pdf":
            print("  PDF downloaded; will inspect separately")


def scan_tg_2025():
    print("\n=== TG DEEP SCAN (before 2026-06-22 -> 2025-03) ===")
    # Start right before oldest ID found previously (~18060 -> check exact ID)
    prev = json.loads((RESEARCH / "tg_octob_vg_hits.json").read_text(encoding="utf-8"))
    ids = [int(h["id"].split("/")[1]) for h in prev["hits"] if "/" in h["id"]]
    before = min(ids) if ids else 18060
    seen = set()
    hits = []
    oldest = ""
    vg_re = re.compile(
        r"верхнегруш|сош\s*№?\s*33|школ[а-я]*\s*№?\s*33|ксагорарис|д/?с\s*№?\s*22|«солнышко»|совхоз-?10|сквер[а-я]*\s*«семейный»|сквер[а-я]*\s+семейный|железнодорожн|часовн",
        re.I,
    )
    for pg in range(140):
        url = f"https://t.me/s/octobdonland?before={before}"
        html = None
        for attempt in range(3):
            try:
                raw, _ = fetch_bytes(url)
                html = raw.decode("utf-8", errors="replace")
                break
            except Exception:
                time.sleep(0.5 * (attempt + 1))
        if not html:
            break
        blocks = re.findall(r'data-post="([^"]+)"(.*?)(?=data-post="|$)', html, re.S)
        if not blocks:
            break
        batch_ids = []
        for pid, ch in blocks:
            nm = re.search(r"/(\d+)$", pid)
            if nm:
                batch_ids.append(int(nm.group(1)))
            if pid in seen:
                continue
            seen.add(pid)
            tm = re.findall(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', ch, re.S | re.I)
            txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", tm[0]))).strip() if tm else ""
            dm = re.findall(r'datetime="([^"]+)"', ch)
            dt = dm[0][:10] if dm else ""
            if dt and (not oldest or dt < oldest):
                oldest = dt
            if txt and vg_re.search(txt):
                bg = re.findall(r"background-image:url\('(https://cdn[^']+)'\)", ch)
                hits.append({"id": pid, "url": f"https://t.me/{pid}", "date": dt, "text": txt[:800], "image_urls": bg[:6]})
        if not batch_ids:
            break
        nb = min(batch_ids)
        if nb >= before:
            break
        before = nb
        if (pg + 1) % 20 == 0:
            print(f"  page {pg+1}: scanned={len(seen)} oldest={oldest} hits={len(hits)}", flush=True)
        if oldest and oldest < "2025-04-01":
            break
        time.sleep(0.06)

    hits.sort(key=lambda x: x["date"], reverse=True)
    print(f"  DONE TG 2025: scanned={len(seen)} oldest={oldest} hits={len(hits)}")
    for h in hits[:25]:
        print(f"    [{h['date']}] {h['url']} ({len(h['image_urls'])} img) -> {h['text'][:140]}")
    (RESEARCH / "tg_octob_2025_hits.json").write_text(json.dumps({"oldest": oldest, "scanned": len(seen), "hits": hits}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    grab_passport()
    scan_tg_2025()
