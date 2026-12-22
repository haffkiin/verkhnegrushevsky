import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
photos = json.loads((ROOT / "site" / "data" / "photos.json").read_text(encoding="utf-8"))
print(f"Total: {len(photos)}")

# Check extreme aspect ratios (possible banners)
banners = [p for p in photos if p.get("width") and p.get("height") and (p["width"]/p["height"] > 3.2 or p["height"]/p["width"] > 3.2)]
print(f"Extreme aspect ratio (>3.2:1): {len(banners)}")
for b in banners[:10]:
    print(f"  {b['file']} {b['width']}x{b['height']} | {b['category']} | {b['title'][:70]}")

# Check top titles in 'school' + 'Год уточняется'
sch_unk = [p for p in photos if p["category"] == "school" and p["year_label"] == "Год уточняется"]
print(f"\nschool + Год уточняется: {len(sch_unk)}")
print("Top source_page slugs:")
for sp, cnt in Counter(p.get("source_page","") for p in sch_unk).most_common(25):
    print(f"  {cnt:3d}  {sp}")

print("\nTop titles:")
for t, cnt in Counter(p.get("title","") for p in sch_unk).most_common(20):
    print(f"  {cnt:3d}  {t[:80]}")

# Also print 10 random sample files from zw-idx-*
zwi = [p for p in photos if "zw-idx-" in p["file"]]
print(f"\nzw-idx-* count: {len(zwi)}")
step = max(1, len(zwi)//10)
for p in zwi[::step][:10]:
    print(f"  {p['file']} {p['width']}x{p['height']} | {p['year_label']} | {p['category']} | {p['title'][:60]} | {p['source_page']}")
