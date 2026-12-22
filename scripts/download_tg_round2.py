import hashlib
import json
import urllib.request
from pathlib import Path
from PIL import Image

OUT_DIR = Path("site/assets/photos")
hits = json.loads(Path("research/tg_octob_2025_hits.json").read_text(encoding="utf-8"))["hits"]

WANT = {
    "octobdonland/16504": "tg-20260326-park",
    "octobdonland/16335": "tg-20260317-memorial-hike",
    "octobdonland/17657": "tg-20260602-zarnica",
    "octobdonland/15320": "tg-20260114-help",
}

downloaded = []
for h in hits:
    hid = h["id"]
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
            downloaded.append({
                "file": f"assets/photos/{fname}",
                "post_id": hid,
                "url": h["url"],
                "date": h["date"],
                "width": w,
                "height": ht,
                "bytes": len(data),
                "text": h["text"][:220],
            })
            print(f"OK {fname} ({w}x{ht}, {len(data)} B)")
        except Exception as e:
            print(f"ERR {hid} #{idx}: {e}")

Path("research/tg_round2_downloaded.json").write_text(json.dumps(downloaded, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"TOTAL DOWNLOADED: {len(downloaded)}")
