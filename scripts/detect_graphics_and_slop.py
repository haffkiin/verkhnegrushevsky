"""Scan all photos in site/data/photos.json for graphics, clip-art, infographics, posters, and banners."""
import json
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
photos = json.loads((ROOT / "site/data/photos.json").read_text(encoding="utf-8"))

# Already-known non-photo zwonok/tg/vk pages to definitely remove (unless in HTML_KEEP)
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

def graphic_score(fp: Path):
    try:
        im = Image.open(fp).convert("RGB").resize((96, 96))
        px = list(im.getdata())
        n = len(px)
        # White / near-white ratio
        white = sum(1 for r, g, b in px if r > 240 and g > 240 and b > 240) / n
        # Quantize to 16-level bins (4 bits/channel) and measure top-3 color concentration
        q = Counter((r >> 4, g >> 4, b >> 4) for r, g, b in px)
        top3 = sum(c for _, c in q.most_common(3)) / n
        # Unique quantized colors (photos have lots of gradients; clip-art/banners have few)
        uniq = len(q)
        return white, top3, uniq
    except Exception:
        return 0.0, 0.0, 999

flagged = []
pngs = []
for p in photos:
    rel = p["file"]
    fp = ROOT / "site" / rel
    if not fp.exists():
        continue
    if fp.suffix.lower() == ".png":
        pngs.append(p)
    w, t3, u = graphic_score(fp)
    # High white or very flat top3 or very low unique colors
    if (w > 0.35 or t3 > 0.55 or u < 140) and rel not in HTML_KEEP:
        flagged.append((w, t3, u, p))

print(f"PNG files in photos.json: {len(pngs)}")
for p in pngs[:30]:
    print(f"  PNG [{p['category']:10s}] {p['file']} | {p['title'][:55]}")

print(f"\nGraphic-like flagged (not in HTML_KEEP): {len(flagged)}")
by_cat = Counter(p["category"] for _, _, _, p in flagged)
print("By category:", dict(by_cat))
print("\nSample non-archive flagged (sorted by white+top3 desc):")
non_arch = [(w, t3, u, p) for w, t3, u, p in flagged if p["category"] != "archive"]
non_arch.sort(key=lambda x: x[0] + x[1], reverse=True)
for w, t3, u, p in non_arch[:55]:
    print(f"  w={w:.2f} t3={t3:.2f} u={u:3d} [{p['category']:10s}] {p['file']:42s} | {p['title'][:50]}")
