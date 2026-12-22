import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
photos = json.loads((ROOT / "site/data/photos.json").read_text(encoding="utf-8"))

print(f"Total photos: {len(photos)}")
print("\n=== CATEGORY: archive (grouped by source_page / title prefix) ===")
arch = [p for p in photos if p["category"] == "archive"]
print(f"Count in archive: {len(arch)}")
by_sp = Counter((p.get("source_page",""), p.get("title","").split(", кадр")[0]) for p in arch)
for (sp, tit), cnt in by_sp.most_common():
    sample = next(p["file"] for p in arch if p.get("source_page","") == sp and p.get("title","").split(", кадр")[0] == tit)
    ver = any(p.get("verified_caption") for p in arch if p.get("source_page","") == sp and p.get("title","").split(", кадр")[0] == tit)
    print(f"  n={cnt:3d} ver={str(ver):5s} | {tit[:55]:55s} | {sample} | {sp[:60]}")

print("\n=== SUSPICIOUS NON-ARCHIVE ITEMS (memos, infographics, posters, rules, docs) ===")
BAD_KW = [
    "памятк", "инфографик", "карточк", "схем", "плакат", "афиш", "объявлен",
    "профилактик", "грипп", "роспотребнадзор", "акт проверк", "педагога-психолога",
    "безопасность", "безопасности", "правила", "документ", "положение", "расписание",
    "госуслуги", "моя школа", "ваканс", "требуется", "отключение воды", "тариф",
    "телефон", "мошенник", "налогов", "фгос", "родителям", "обложка", "стенгазет",
    "антитеррор", "информационн", "ж/д", "железнодорож", "питание", "меню",
]
sus = []
for p in photos:
    if p["category"] == "archive":
        continue
    blob = f"{p.get('title','')} {p.get('source_page','')} {p.get('caption_note','')}".lower()
    hit = [k for k in BAD_KW if k in blob]
    if hit:
        sus.append((p["category"], p.get("source_page",""), p.get("title","").split(", кадр")[0], hit[0], p["file"], p.get("verified_caption", False)))

by_sus = Counter((c, sp, tit, h) for c, sp, tit, h, f, v in sus)
print(f"Suspicious non-archive items: {len(sus)} across {len(by_sus)} groups")
for (c, sp, tit, h), cnt in by_sus.most_common(60):
    sample = next(f for c2, sp2, t2, h2, f, v in sus if (c2, sp2, t2, h2) == (c, sp, tit, h))
    print(f"  n={cnt:3d} [{c:10s}] kw={h:14s} | {tit[:48]:48s} | {sample}")
