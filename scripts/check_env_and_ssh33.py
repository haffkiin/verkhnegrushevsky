import json
import shutil
import subprocess
from pathlib import Path

d = shutil.disk_usage("C:/")
print(f"Disk C: free = {d.free/1e9:.1f} GB / total = {d.total/1e9:.1f} GB")

ph = json.loads(Path("site/data/photos.json").read_text(encoding="utf-8"))
by_src = {}
for p in ph:
    s = p.get("source_site", "unknown")
    by_src[s] = by_src.get(s, 0) + 1
print(f"Total photos.json: {len(ph)}")
for k, v in sorted(by_src.items(), key=lambda x: -x[1]):
    print(f"  {k:28s}: {v}")

ssh = [p for p in ph if "ssh33" in p.get("source_site", "")]
print(f"ssh33 photos total={len(ssh)}, verified={sum(1 for x in ssh if x.get('verified_caption'))}")

# Check yt-dlp on vk.com/@ssh33 videos (public!)
for label, url in [("vk.com video", "https://vk.com/video/@ssh33"), ("vk.com clips", "https://vk.com/clips/@ssh33")]:
    try:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "--no-warnings", "--print", "%(id)s | %(duration)s | %(title)s", url], capture_output=True, text=True, timeout=30)
        lines = [x for x in r.stdout.splitlines() if x.strip()]
        print(f"yt-dlp {label}: rc={r.returncode}, count={len(lines)}")
        for ln in lines[:5]:
            print(" ", ln[:100])
        if r.stderr.strip():
            print("  stderr:", r.stderr.strip()[:220])
    except Exception as e:
        print(f"yt-dlp {label}: ERR {e}")
