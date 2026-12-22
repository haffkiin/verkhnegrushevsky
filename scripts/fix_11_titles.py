import json
from pathlib import Path

pf = Path("site/data/photos.json")
photos = json.loads(pf.read_text(encoding="utf-8"))
k = 0
for p in photos:
    if "муниципальное бюджетное общеобразовательное" in (p.get("title") or "").lower():
        k += 1
        p["title"] = f"Фото с главной страницы школы № 33, кадр {k}"
pf.write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Cleaned {k} remaining homepage titles")
