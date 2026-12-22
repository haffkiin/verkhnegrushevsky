import json
from pathlib import Path

photos = json.loads(Path("site/data/photos.json").read_text(encoding="utf-8"))
verified = [p for p in photos if p.get("verified_caption")]
print(f"Total: {len(photos)}, Verified: {len(verified)}")
for p in verified:
    print(f"  {p['file']} | {p.get('width')}x{p.get('height')} | {p.get('date','')} | {p['category']} | {p['title'][:85]}")

m = json.loads(Path("site/data/map_data.json").read_text(encoding="utf-8"))
streets = sorted({r["name"] for r in m.get("roads", []) if r.get("name")})
print(f"\nOSM named streets ({len(streets)}):")
for s in streets:
    print(" ", s)
