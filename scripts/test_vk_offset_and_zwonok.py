import re, urllib.request
from pathlib import Path

html = Path("scratch/widget_ds22.html").read_text(encoding="utf-8", errors="replace")
# Extract all img src and background-image URLs (excluding ava=1, 75x, 130x, 50x, 32x)
urls = re.findall(r'(?:src="|url\()(https://sun[^"\')\s]+)', html)
big = [u for u in urls if "ava=1" not in u and "cs=50x50" not in u and "size=75x" not in u and "size=130x" not in u and "size=50x" not in u and "size=911x364" not in u]
print(f"ds22 big urls in widget: {len(set(big))}")
for u in list(dict.fromkeys(big))[:8]:
    print(" ", u[:180])

# Test if GET ?offset=10 changes posts
for off in [0, 10]:
    url = f"https://vk.com/widget_community.php?gid=217173712&mode=4&wide=1&height=2000&offset={off}"
    h = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("cp1251", "replace")
    pids = re.findall(r'data-post-id="-217173712_(\d+)"', h)
    print(f"GET offset={off}: posts={sorted(set(pids), reverse=True)[:5]}")

# Also test finding zwonok.ucoz.ru ALL news/blog/article pages with photos (/news/ or /index/2015..2026)
zh = urllib.request.urlopen(urllib.request.Request("https://zwonok.ucoz.ru/", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("utf-8", "replace")
print("\nzwonok homepage nav/index links sample:", sorted(set(re.findall(r'href="(/[^"#?]+)"', zh)))[:40])
