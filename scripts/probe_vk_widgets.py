import re
import urllib.request

for gid, name in [(217173712, "ds22"), (216890469, "patriot"), (211382737, "ssh33"), (212596723, "kommunarskoe"), (211826121, "molodezh")]:
    url = f"https://vk.com/widget_community.php?gid={gid}&mode=4&wide=1&height=2000"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("cp1251", "replace")
        urls = set(re.findall(r'https://sun[\w.-]+\.(?:userapi|vkuserphoto)\.ru/[^\s"\'&<>]+(?:\.jpg|\.jpeg|\.png)(?:\?[^\s"\'<>]*)?', html))
        posts = set(re.findall(rf'wall-{gid}_\d+', html))
        print(f"{name} ({gid}): html={len(html)} B, posts={len(posts)}, img_urls={len(urls)}")
    except Exception as e:
        print(f"{name} ({gid}): ERR {e}")
