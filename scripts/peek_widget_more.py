import re
from pathlib import Path

html = Path("scratch/widget_ds22.html").read_text(encoding="utf-8", errors="replace")
m = re.search(r'showPhoto\([^)]+\)', html)
print("showPhoto sample:", m.group(0)[:400] if m else "NONE")
m2 = re.search(r'data-src_big="[^"]+"', html)
print("data-src_big sample:", m2.group(0)[:300] if m2 else "NONE")
m3 = re.search(r'Community\.init\(\{[\s\S]{0,1200}', html)
print("Community.init:", m3.group(0)[:900] if m3 else "NONE")
for m4 in re.finditer(r'wall_more|a_get_posts|showMore|load_more|offset\s*:', html):
    print("  MORE:", html[max(0,m4.start()-40):m4.end()+120].replace("\n", " "))
    if m4.start() > 260000:
        break
