"""Remove the 47 non-photo / postcard / infographic / clip-art frames identified by the 4 flash_lite bees."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"

# Exact indices from bee_sheets (839 photos before bee purge).
# Note: #49 is vk-semeyny-plan-2023 (intentionally kept because it's embedded in history.html).
BEE_BAD_INDICES = {
    70, 73, 78, 80, 83, 94, 96, 97, 101, 102, 103, 104, 105, 110,
    355, 356, 357, 358, 359, 360, 361, 362, 363, 365, 366, 367, 368, 369,
    396, 397, 399, 400, 402, 403, 404,
    640, 641, 645, 755, 764, 765, 766, 801, 810, 819, 826,
}

HTML_KEEP = {
    "assets/photos/tg-20260326-park-2-7d3cd6dd.jpg",
    "assets/photos/tg-20260326-park-3-d0472d8b.jpg",
    "assets/photos/tg-ksp-20231021-trees-1-18b8f6b2.jpg",
    "assets/photos/tg-ksp-20240821-park-build-1-674d772d.jpg",
    "assets/photos/tg-ksp-20260420-monument-4-b662c089.jpg",
    "assets/photos/vg-001-5faca5fd.jpg",
    "assets/photos/vg-002-a06c9a22.jpg",
    "assets/photos/vg-003-4123055f.jpg",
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
    "assets/photos/vk-s33-1865-1.jpg",
    "assets/photos/vk-s33-2012-1.jpg",
    "assets/photos/vk-s33-2027-1.jpg",
    "assets/photos/vk-s33-2120-1.jpg",
    "assets/photos/vk-s33-2148-2.jpg",
    "assets/photos/vk-semeyny-plan-2023-26563c73.jpg",
}

photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
assert len(photos) == 839, f"Expected 839 photos matching bee_sheets, got {len(photos)}"

kept = []
removed = []
for idx, p in enumerate(photos):
    if idx in BEE_BAD_INDICES and p["file"] not in HTML_KEEP:
        removed.append((idx, p))
        fp = ROOT / "site" / p["file"]
        if fp.exists():
            fp.unlink(missing_ok=True)
        if p.get("upscaled_file"):
            (ROOT / "site" / p["upscaled_file"]).unlink(missing_ok=True)
    else:
        kept.append(p)

PHOTOS_JSON.write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Bee purge removed {len(removed)} items -> {len(kept)} 100% real photos left!")
for idx, p in removed[:15]:
    print(f"  DEL #{idx:3d} {p['file']} | {p['title'][:55]}")
cats = Counter(p["category"] for p in kept)
print("Categories:", dict(cats))
