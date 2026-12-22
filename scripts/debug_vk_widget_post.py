import re, urllib.request
from pathlib import Path

for gid, name in [(217173712, "ds22"), (211382737, "ssh33")]:
    url = f"https://vk.com/widget_community.php?gid={gid}&mode=4&wide=1&height=2000"
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("cp1251", "replace")
    Path(f"scratch/widget_{name}.html").write_text(html, encoding="utf-8")
    # Print where showMore / offset / sun9 appears
    idx = html.find("wcommunity_post")
    print(f"{name}: len={len(html)} wcommunity_post@{idx}")
    if idx != -1:
        print(html[idx:idx+1800])
    # Also find all unique sun* URLs with their query params (including showPhoto data!)
    sp = re.findall(r'data-src_big="([^"]+)"|background-image:\s*url\(([^)]+)\)|showPhoto\([^)]+\)', html)
    print(f"  matches={len(sp)}")
    break
