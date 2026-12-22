import hashlib
import json
import urllib.request
from pathlib import Path
from PIL import Image

OUT_DIR = Path("site/assets/photos")
hits = json.loads(Path("research/tg_kommunarskoe_hits.json").read_text(encoding="utf-8"))["hits"]

WANT = {
    "kommunarskoe_sp/2247": "tg-ksp-20260420-monument",
    "kommunarskoe_sp/2233": "tg-ksp-20260413-school33",
    "kommunarskoe_sp/2209": "tg-ksp-20260403-semeyny",
}

dl = []
for h in hits:
    hid = h["id"]
    if hid not in WANT:
        continue
    prefix = WANT[hid]
    print(f"POST {hid} [{h['date']}]: {h['text'][:250]}")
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
            dl.append({"file": f"assets/photos/{fname}", "post_id": hid, "url": h["url"], "date": h["date"], "width": w, "height": ht, "text": h["text"][:220]})
            print(f"  OK {fname} ({w}x{ht}, {len(data)} B)")
        except Exception as e:
            print(f"  ERR {hid} #{idx}: {e}")

Path("research/tg_ksp_downloaded.json").write_text(json.dumps(dl, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"TOTAL: {len(dl)}")
