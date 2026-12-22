import json
from pathlib import Path

d = json.loads(Path("research/tg_deep_2022_2025_hits.json").read_text(encoding="utf-8"))
oct_ids = [int(h["id"].split("/")[1]) for h in d if h["id"].startswith("octobdonland/")]
ksp_ids = [int(h["id"].split("/")[1]) for h in d if h["id"].startswith("kommunarskoe_sp/")]
print("octob min/max:", min(oct_ids) if oct_ids else None, max(oct_ids) if oct_ids else None, "count:", len(oct_ids))
print("ksp min/max:", min(ksp_ids) if ksp_ids else None, max(ksp_ids) if ksp_ids else None, "count:", len(ksp_ids))
for h in d[:10]:
    print(f"  [{h['date']}] {h['id']} ({len(h['image_urls'])} img) -> {h['text'][:90]}")
