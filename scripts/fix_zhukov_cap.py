import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "site" / "data"
ps = json.loads((DATA_DIR / "photos.json").read_text(encoding="utf-8"))
for p in ps:
    if p["id"] == "ph-vk-zhukov-2026":
        p["caption_note"] = "Старшеклассники МБОУ СОШ № 33 в кабинете «Точка роста» на занятии «Разговоры о важном» (на экране ноутбука слайд о военном священнике А. О. Савченко). Пост vk.ru/wall-211382737_2127."
(DATA_DIR / "photos.json").write_text(json.dumps(ps, ensure_ascii=False, indent=2), encoding="utf-8")
print("Updated vk-zhukov-2026 caption")
