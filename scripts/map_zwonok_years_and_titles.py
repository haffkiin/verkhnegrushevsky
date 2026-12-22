import json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
year_map = {}
for yr, page in [(2024, "https://zwonok.ucoz.ru/index/2024/0-497"), (2025, "https://zwonok.ucoz.ru/index/2025/0-519"), (2026, "https://zwonok.ucoz.ru/index/2026/0-557")]:
    try:
        html = urllib.request.urlopen(urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read().decode("utf-8", "replace")
        # only main body links matching month names or /index/.../0-49..56..
        months = re.findall(r'href=["\']((?:https?://zwonok\.ucoz\.ru)?/index/(?:janvar|fevral|mart|aprel|maj|ijun|ijul|avgust|sentjabr|oktjabr|nojabr|dekabr)[^"\']*)["\']', html, re.I)
        print(f"=== {yr} ({page}) ===")
        for m in sorted(set(months)):
            u = m if m.startswith("http") else "https://zwonok.ucoz.ru" + m
            print(" ", u)
            year_map[u] = yr
    except Exception as e:
        print(yr, e)

Path(ROOT / "research" / "zwonok_year_map.json").write_text(json.dumps(year_map, ensure_ascii=False, indent=2), encoding="utf-8")

# Also print all unique source_pages from zwonok_index_extra_photos.json
zwi = json.loads((ROOT / "research" / "zwonok_index_extra_photos.json").read_text(encoding="utf-8"))
sp_set = sorted({x["source_page"] for x in zwi})
print(f"\nUnique zwonok pages with new photos ({len(sp_set)}):")
for sp in sp_set:
    print(" ", sp)
