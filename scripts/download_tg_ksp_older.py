import hashlib
import json
import urllib.request
from pathlib import Path
from PIL import Image

OUT_DIR = Path("site/assets/photos")
hits = json.loads(Path("research/tg_kommunarskoe_2024_2025_hits.json").read_text(encoding="utf-8"))["hits"]

WANT = {
    "kommunarskoe_sp/1488": "tg-ksp-20241014-bondar-plaque",
    "kommunarskoe_sp/1420": "tg-ksp-20240910-park-build",
    "kommunarskoe_sp/1337": "tg-ksp-20240821-park-build",
    "kommunarskoe_sp/1009": "tg-ksp-20240415-park-start",
    "kommunarskoe_sp/1116": "tg-ksp-20240610-zhkh-visit",
    "kommunarskoe_sp/610": "tg-ksp-20231021-trees",
}

dl = []
for h in hits:
    hid = h["id"]
    if hid in {"kommunarskoe_sp/1488", "kommunarskoe_sp/1420", "kommunarskoe_sp/1337", "kommunarskoe_sp/1009", "kommunarskoe_sp/1116", "kommunarskoe_sp/610", "kommunarskoe_sp/651", "kommunarskoe_sp/1265", "kommunarskoe_sp/1590"}:
        print(f"=== {hid} [{h['date']}] ===\n{h['text'][:500]}\n")
    if hid not in WANT:
        continue
    prefix = WANT[hid]
    for idx, url in enumerate(h.get("image_urls", []), 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=25).read()
            digest = hashlib.sha256(data).hexdigest()[:8]
            fname = f"{prefix}-{idx}-{digest}.jpg"
            fp = OUT_DIR / fname
            fp.write_bytes(data)
            with Image.open(fp) as im:
                w, ht = im.size
            dl.append({"file": f"assets/photos/{fname}", "post_id": hid, "url": h["url"], "date": h["date"], "width": w, "height": ht, "text": h["text"][:260]})
            print(f"  OK {fname} ({w}x{ht}, {len(data)} B)")
        except Exception as e:
            print(f"  ERR {hid} #{idx}: {e}")

Path("research/tg_ksp_older_downloaded.json").write_text(json.dumps(dl, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"TOTAL: {len(dl)}")
