import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "site"
ps = json.loads((root / "data/photos.json").read_text(encoding="utf-8"))
missing = [p["file"] for p in ps if not (root / p["file"]).exists()]
up_avail = [p for p in ps if p.get("upscaled_file")]
up_missing = [p["upscaled_file"] for p in up_avail if not (root / p["upscaled_file"]).exists()]
print("photos.json total:", len(ps), "missing:", len(missing), "upscaled:", len(up_avail), "missing_up:", len(up_missing))

sl = json.loads((root / "data/school_links.json").read_text(encoding="utf-8"))
print("school_links total:", len(sl))

md = json.loads((root / "data/map_data.json").read_text(encoding="utf-8"))
print("map_data roads/bldg/water/pois:", len(md["roads"]), len(md["buildings"]), len(md["waterways"]), len(md["pois"]))

nw = json.loads((root / "data/news.json").read_text(encoding="utf-8"))
print("news total:", len(nw))

html_files = ["index.html", "history.html", "archive.html", "videos.html", "school.html", "guide.html"]
for fn in html_files:
    txt = (root / fn).read_text(encoding="utf-8")
    imgs = re.findall(r'src="\.\/(assets\/photos\/[^"]+)"', txt)
    bad = [i for i in imgs if not (root / i).exists()]
    dashes = txt.count("—") + txt.count("–")
    print(f"  {fn}: imgs={len(imgs)} missing={bad} en/em_dashes={dashes}")

vid_json = root / "data/videos.json"
if vid_json.exists():
    vs = json.loads(vid_json.read_text(encoding="utf-8"))
    v_avail = [v for v in vs if v.get("file")]
    v_missing = [v["file"] for v in v_avail if not (root / v["file"]).exists()]
    t_missing = [v["thumb"] for v in v_avail if v.get("thumb") and not (root / v["thumb"]).exists()]
    total_mb = sum(v.get("size_mb") or 0 for v in v_avail)
    print(f"videos.json total={len(vs)} local={len(v_avail)} missing_mp4={len(v_missing)} missing_thumb={len(t_missing)} total_mb={total_mb:.1f}")
else:
    print("videos.json not found yet")
