"""Download a VK browser-extracted batch file (post_url | date | title | img_url) with SHA256 dedup and resolution upgrade."""
import argparse
import hashlib
import io
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime(2026, 12, 22)

RU_MONTHS = {
    "янв": 1, "фев": 2, "мар": 3, "апр": 4, "мая": 5, "май": 5,
    "июн": 6, "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12,
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://vk.ru/",
}

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def parse_vk_date(raw: str, default_year: int = 2026) -> str:
    s = (raw or "").strip().lower()
    if not s:
        return ""
    # Already YYYY-MM-DD
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        return f"{m.group(3)}.{m.group(2)}.{m.group(1)}"
    # DD.MM.YYYY
    m = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', s)
    if m:
        return f"{int(m.group(1)):02d}.{int(m.group(2)):02d}.{m.group(3)}"
    if "ч назад" in s or "мин назад" in s or "только что" in s or "сегодня" in s:
        return TODAY.strftime("%d.%m.%Y")
    if "вчера" in s:
        return (TODAY - timedelta(days=1)).strftime("%d.%m.%Y")
    m = re.search(r'(\d+)\s*д\s*назад', s)
    if m:
        return (TODAY - timedelta(days=int(m.group(1)))).strftime("%d.%m.%Y")
    # "9 дек" or "9 дек 2025" or "9 дек в 12:30"
    m = re.search(r'(\d{1,2})\s+(янв|фев|мар|апр|ма[йя]|июн|июл|авг|сен|окт|ноя|дек)[а-я]*\s*(?:(\d{4}))?', s)
    if m:
        day = int(m.group(1))
        mon = RU_MONTHS[m.group(2)[:3]]
        yr = int(m.group(3)) if m.group(3) else default_year
        return f"{day:02d}.{mon:02d}.{yr}"
    return raw.strip()

def candidate_urls(url: str):
    # VK signs cs= sometimes, or ignores it; try 1280x0, then 1080x0, then original
    urls = []
    if "cs=" in url:
        for cs_val in ("1280x0", "1080x0", "960x0"):
            u2 = re.sub(r'([?&])cs=\d+x\d+', rf'\1cs={cs_val}', url)
            if u2 != url and u2 not in urls:
                urls.append(u2)
    urls.append(url)
    return urls

def fetch_best_image(url: str):
    last_err = None
    for idx, u in enumerate(candidate_urls(url)):
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            if len(data) < 10000:
                last_err = f"too_small_{len(data)}"
                continue
            im = Image.open(io.BytesIO(data))
            w, h = im.size
            if w < 320 or h < 200 or max(w / max(h, 1), h / max(w, 1)) > 3.2:
                last_err = f"bad_dim_{w}x{h}"
                continue
            return data, w, h, im.format or "JPEG", idx > 0 or u == url
        except Exception as e:
            last_err = str(e)[:80]
            continue
    return None, 0, 0, "", last_err

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_txt")
    ap.add_argument("output_json")
    ap.add_argument("--source-site", default="vk.ru/ssh33")
    ap.add_argument("--album", default="ВКонтакте МБОУ СОШ № 33")
    ap.add_argument("--default-year", type=int, default=2026)
    ap.add_argument("--prefix", default="vk-s33")
    args = ap.parse_args()

    in_path = Path(args.input_txt)
    out_path = Path(args.output_json)

    # Index existing SHA256 hashes
    existing_sha = {}
    for fp in PHOTOS_DIR.glob("*"):
        if fp.is_file() and fp.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            try:
                existing_sha[sha256_bytes(fp.read_bytes())] = fp.name
            except Exception:
                pass
    print(f"Indexed {len(existing_sha)} existing files in {PHOTOS_DIR}")

    lines = in_path.read_text(encoding="utf-8", errors="replace").splitlines()
    entries = []
    seen_urls = set()
    post_counters = {}
    next_stop = ""

    for line in lines:
        s = line.strip()
        if s.startswith("NEXT_STOP_POST_ID:"):
            next_stop = s
            continue
        if "|" not in s or "http" not in s:
            continue
        parts = [p.strip() for p in s.split("|")]
        if len(parts) < 4:
            continue
        post_url, raw_date, title, img_url = parts[0], parts[1], parts[2], "|".join(parts[3:]).strip()
        if not img_url.startswith("http") or img_url in seen_urls:
            continue
        # Basic skip if URL was truncated
        if len(img_url) < 40 or img_url.endswith("?quality=9") or img_url.endswith("&as="):
            print(f"SKIP truncated URL: {img_url[:80]}")
            continue
        seen_urls.add(img_url)
        entries.append((post_url, raw_date, title, img_url))

    print(f"Parsed {len(entries)} candidate URLs from {in_path.name}")
    if next_stop:
        print(f"  {next_stop}")

    results = []
    stats = {"ok": 0, "dup": 0, "fail": 0, "upgraded": 0}
    for i, (post_url, raw_date, title, img_url) in enumerate(entries, 1):
        m = re.search(r'_(\d+)', post_url)
        pid = m.group(1) if m else f"p{i}"
        post_counters[pid] = post_counters.get(pid, 0) + 1
        idx = post_counters[pid]

        data, w, h, fmt, fallback = fetch_best_image(img_url)
        if not data:
            stats["fail"] += 1
            print(f"[{i:3d}/{len(entries)}] FAIL {pid}_{idx}: {fallback}")
            continue
        sha = sha256_bytes(data)
        if sha in existing_sha:
            stats["dup"] += 1
            print(f"[{i:3d}/{len(entries)}] DUP  {pid}_{idx} == {existing_sha[sha]}")
            continue

        ext = ".jpg" if fmt.upper() in ("JPEG", "JPG") else (".png" if fmt.upper() == "PNG" else ".webp")
        fname = f"{args.prefix}-{pid}-{idx}{ext}"
        fpath = PHOTOS_DIR / fname
        # Don't accidentally overwrite if filename exists with different hash
        if fpath.exists():
            k = idx + 1
            while (PHOTOS_DIR / f"{args.prefix}-{pid}-{k}{ext}").exists():
                k += 1
            fname = f"{args.prefix}-{pid}-{k}{ext}"
            fpath = PHOTOS_DIR / fname

        fpath.write_bytes(data)
        existing_sha[sha] = fname
        date_fmt = parse_vk_date(raw_date, args.default_year)
        if not fallback:
            stats["upgraded"] += 1
        stats["ok"] += 1
        results.append({
            "file": f"assets/photos/{fname}",
            "title": title,
            "album": args.album,
            "date": date_fmt,
            "raw_date": raw_date,
            "post_url": post_url,
            "img_url": img_url,
            "source_site": args.source_site,
            "caption_note": f"Подпись по тексту поста {args.source_site} ({post_url}).",
            "width": w,
            "height": h,
            "size_bytes": len(data),
        })
        print(f"[{i:3d}/{len(entries)}] OK   {fname} ({w}x{h}, {len(data)//1024} KB, {date_fmt}) {title[:45]}")

    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDONE {in_path.name}: OK={stats['ok']}, DUP={stats['dup']}, FAIL={stats['fail']}, UPGRADED_RES={stats['upgraded']} -> {out_path}")

if __name__ == "__main__":
    main()
