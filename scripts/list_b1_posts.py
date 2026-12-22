import json
from collections import Counter
from pathlib import Path

d = json.loads(Path(r"c:\Users\haffkin\Documents\верхнегрушевский\research\vk_ssh33_wall_b1.json").read_text(encoding="utf-8"))
by_post = {}
for it in d:
    key = (it["post_url"], it["date"], it["title"])
    by_post.setdefault(key, []).append(it["file"])
print(f"Total B1 downloaded: {len(d)} across {len(by_post)} posts")
for (url, dt, tit), files in by_post.items():
    print(f"  {url.split('/')[-1]:20s} | {dt:10s} | n={len(files):2d} | {tit}")
