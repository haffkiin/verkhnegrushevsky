import re
import urllib.request

for gid, name in [(217173712, "ds22"), (211382737, "ssh33")]:
    url = f"https://vk.com/widget_community.php?gid={gid}&mode=4&wide=1&height=2000"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    if "windows-1251" in html[:600].lower():
        html = urllib.request.urlopen(req, timeout=20).read().decode("cp1251", "replace")
    imgs = re.findall(r'https://[^"\'\s<>\\]+(?:userapi|vkuserphoto|vk\.me)[^"\'\s<>\\]*', html)
    print(f"=== {name} ({gid}): {len(imgs)} urls ===")
    for u in imgs[:10]:
        print(" ", u[:160])
    # Also find any escaped JSON URLs or photo IDs
    pids = set(re.findall(rf'photo-{gid}_\d+', html))
    print(f"  photo ids: {len(pids)} sample: {list(pids)[:5]}")
    # Check for "show more" / offset / hash in widget HTML
    for kw in ["get_more", "wall_more", "hash", "offset", "next_from", "show_more"]:
        m = re.search(rf'.{{0,40}}{kw}.{{0,80}}', html)
        if m:
            print(f"  KW[{kw}]: {m.group(0)[:120]}")
