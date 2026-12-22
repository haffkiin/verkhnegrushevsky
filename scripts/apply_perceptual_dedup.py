"""Merge perceptual duplicates (same photo in different resolutions/crops) into a single best-quality record."""
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"

HTML_KEEP = {
    "assets/photos/tg-20260326-park-2-7d3cd6dd.jpg",
    "assets/photos/tg-20260326-park-3-d0472d8b.jpg",
    "assets/photos/tg-ksp-20231021-trees-1-18b8f6b2.jpg",
    "assets/photos/tg-ksp-20240821-park-build-1-674d772d.jpg",
    "assets/photos/tg-ksp-20260420-monument-4-b662c089.jpg",
    "assets/photos/vg-002-a06c9a22.jpg",
    "assets/photos/vg-006-ef329658.jpg",
    "assets/photos/vg-025-34977ecc.jpg",
    "assets/photos/vg-027-8d65d924.jpg",
    "assets/photos/vg-028-2d099c29.jpg",
    "assets/photos/vg-060-c8838480.jpg",
    "assets/photos/vg-river-grushevka.jpg",
    "assets/photos/vk-ds22-renovation-1-24ff2349.jpg",
    "assets/photos/vk-ksagoraris-grave-1-d1755bdc.jpg",
    "assets/photos/vk-obelisk-2026-27b5ec43.jpg",
    "assets/photos/vk-park-trees-2026-7f567d88.jpg",
    "assets/photos/vk-semeyny-plan-2023-26563c73.jpg",
}

def dhash_16(im: Image.Image) -> int:
    g = im.convert("L").resize((17, 16), Image.Resampling.LANCZOS)
    px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = 0
    for y in range(16):
        row = y * 17
        for x in range(16):
            bits = (bits << 1) | (1 if px[row + x] > px[row + x + 1] else 0)
    return bits

def rgb_hist(im: Image.Image):
    h = im.convert("RGB").resize((64, 64)).histogram()
    bins = []
    for c in range(3):
        base = c * 256
        for b in range(16):
            bins.append(sum(h[base + b*16 : base + (b+1)*16]))
    norm = math.sqrt(sum(v*v for v in bins)) or 1.0
    return [v / norm for v in bins]

def cos_sim(a, b):
    return sum(x*y for x, y in zip(a, b))

def caption_rank(p: dict):
    # Prefer verified caption, then specific dated title, then longer non-generic title
    ver = 1 if p.get("verified_caption") else 0
    has_date = 1 if (p.get("date") and len(p.get("date", "")) >= 4) else 0
    has_yr = 1 if isinstance(p.get("year"), int) else 0
    t = (p.get("title") or "").lower()
    not_generic = 0 if ("кадр " in t and ("хроника школы" in t or "фотоархив школы" in t)) else 1
    return (ver, has_date, has_yr, not_generic, len(t))

def main():
    photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
    sigs = []
    for idx, p in enumerate(photos):
        fp = ROOT / "site" / p["file"]
        if not fp.exists():
            continue
        im = Image.open(fp)
        w, h = im.size
        p["width"] = w
        p["height"] = h
        dh = dhash_16(im)
        hist = rgb_hist(im)
        sigs.append((idx, p, w, h, fp.stat().st_size, dh, hist))

    n = len(sigs)
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        _, pi, wi, hi, _, dhi, histi = sigs[i]
        ri = wi / max(hi, 1)
        for j in range(i + 1, n):
            _, pj, wj, hj, _, dhj, histj = sigs[j]
            rj = wj / max(hj, 1)
            if max(ri / rj, rj / ri) > 1.25:
                continue
            dist = (dhi ^ dhj).bit_count()
            if dist <= 26:
                sim = cos_sim(histi, histj)
                if dist <= 12 or (dist <= 26 and sim >= 0.96):
                    union(i, j)

    clusters = defaultdict(list)
    for i in range(n):
        clusters[find(i)].append(sigs[i])

    merged = []
    removed_files = 0
    merged_count = 0

    for cl in clusters.values():
        if len(cl) == 1:
            merged.append(cl[0][1])
            continue
        # Best quality image file
        cl_by_res = sorted(cl, key=lambda x: (x[2]*x[3], x[4]), reverse=True)
        best_img = cl_by_res[0][1]
        # Best caption/metadata
        cl_by_cap = sorted(cl, key=lambda x: caption_rank(x[1]), reverse=True)
        best_cap = cl_by_cap[0][1]

        rec = dict(best_cap)
        rec["file"] = best_img["file"]
        rec["width"] = best_img["width"]
        rec["height"] = best_img["height"]
        # Record how many quality variants were merged
        rec["merged_variants"] = len(cl)
        merged.append(rec)

        merged_count += len(cl) - 1
        for _, p, _, _, _, _, _ in cl_by_res[1:]:
            if p["file"] != rec["file"] and p["file"] not in HTML_KEEP:
                fp = ROOT / "site" / p["file"]
                if fp.exists():
                    try:
                        fp.unlink()
                        removed_files += 1
                    except Exception:
                        pass

    # Sort cleanly: verified first, newest year desc, id
    merged.sort(key=lambda r: (
        0 if r.get("verified_caption") else 1,
        -(r["year"] if isinstance(r.get("year"), int) else 0),
        r.get("id", ""),
    ))

    PHOTOS_JSON.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")

    lowres_800 = sum(1 for r in merged if max(r.get("width", 0), r.get("height", 0)) < 800)
    lowres_600 = sum(1 for r in merged if max(r.get("width", 0), r.get("height", 0)) <= 600)
    cats = Counter(r["category"] for r in merged)
    print(f"MERGED {merged_count} perceptual duplicates ({removed_files} lower-res files deleted).")
    print(f"FINAL UNIQUE PHOTOS: {len(merged)} (max_dim<800: {lowres_800}, max_dim<=600: {lowres_600})")
    for k, v in cats.most_common():
        print(f"  {k:14s}: {v}")

if __name__ == "__main__":
    main()
