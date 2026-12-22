"""
Fetch public VK wall HTML (windows-1251!), Telegram public web preview (t.me/s/...),
and district news/articles mentioning Верхнегрушевский.
No login bypass, no CAPTCHA bypass — strictly open public web pages.
"""
import hashlib
import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"
DATA_DIR = ROOT / "site" / "data"
RESEARCH.mkdir(parents=True, exist_ok=True)
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.5",
}


def fetch_raw(url: str, timeout: int = 25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
        raw = resp.read()
        ct = resp.headers.get("Content-Type", "")
        enc = "utf-8"
        m = re.search(r"charset=([\w-]+)", ct, re.I)
        if m:
            enc = m.group(1)
        elif b"windows-1251" in raw[:4000].lower():
            enc = "cp1251"
        try:
            text = raw.decode(enc, errors="replace")
        except LookupError:
            text = raw.decode("utf-8", errors="replace")
        return text, raw, resp.geturl(), ct


def strip_html(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def parse_vk_public(slug: str, only_vg: bool = False):
    url = f"https://vk.com/{slug}"
    print(f"=== VK PUBLIC: {url} ===")
    try:
        html, raw, fin, ct = fetch_raw(url)
    except Exception as e:
        print(f"  ERR {e}")
        return {"slug": slug, "error": repr(e)}

    (RESEARCH / f"vk_{slug}.html").write_text(html, encoding="utf-8")
    title_m = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    title = strip_html(title_m[0]) if title_m else slug
    desc_m = re.findall(r'meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']*)["\']', html, re.I)
    desc = unescape(desc_m[0]) if desc_m else ""
    print(f"  bytes={len(raw)} ct={ct!r} title={title!r}")
    print(f"  og:desc={desc[:200]!r}")

    # Check if login wall or actual wall posts
    posts_raw = re.findall(r'id="post(-?\d+_\d+)"(.*?)(?=id="post-?\d+_\d+"|</body>)', html, re.S)
    print(f"  post blocks matched: {len(posts_raw)}")

    # Find telegram / max / external links
    ext_links = sorted(set(
        unescape(u) for u in re.findall(r'https?://(?:t\.me|max\.ru|vk\.cc|zwonok\.ucoz\.ru|kommunarskoe\.ru|octobdonland\.ru)[^"\'<> \n\\]+', html, re.I)
    ))
    print(f"  external links found: {ext_links[:20]}")

    # Extract VK post texts & photos from background-image/src/data-src/JSON
    posts = []
    for pid, chunk in posts_raw[:40]:
        text_m = re.findall(r'class="wall_post_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S | re.I)
        txt = strip_html(text_m[0]) if text_m else ""
        date_m = re.findall(r'class="rel_date"[^>]*>(.*?)</span>', chunk, re.S | re.I)
        dt = strip_html(date_m[0]) if date_m else ""
        if only_vg and not any(k in txt.lower() for k in ["верхнегруш", "сош № 33", "сош 33", "сош №33", "ксагорарис", "солнышко", "д/с № 22", "совхоз-10", "семейный"]):
            continue
        # Extract userapi.com image URLs inside post chunk (prefer largest / quality)
        imgs = re.findall(r'https?://(?:sun\d+-\d+\.userapi\.com|pp\.userapi\.com)/[^"\'<> )\\\s]+', chunk)
        # Filter out tiny avatars / icons
        clean_imgs = []
        seen_i = set()
        for im in imgs:
            im = unescape(im).replace("&amp;", "&")
            if any(bad in im for bad in ["size=50x", "size=100x", "size=200x", "c_uniq_tag=", "ava=1", "quality=95&sign="]) and "1080" not in im and "1280" not in im:
                continue
            if im.endswith((".jpg", ".jpeg", ".png", ".webp")) or "as=" in im or "cs=" in im:
                if im not in seen_i:
                    seen_i.add(im)
                    clean_imgs.append(im)
        if txt or clean_imgs:
            posts.append({
                "id": pid,
                "url": f"https://vk.com/wall{pid}",
                "date": dt,
                "text": txt[:800],
                "images": clean_imgs[:8],
            })

    # Fallback: extract high-res userapi URLs across entire page (VK embeds initial state JSON!)
    all_userapi = re.findall(r'https?://sun\d+-\d+\.userapi\.com/(?:s/v1/ig2/|impg/|impf/)?[^"\'<> )\\\s]+', html)
    # Deduplicate by base path without query string
    hires_imgs = []
    seen_base = set()
    for im in all_userapi:
        im = unescape(im).replace("\\/", "/").replace("&amp;", "&")
        base = im.split("?")[0]
        if base in seen_base:
            continue
        if any(s in im for s in ["size=50x", "size=100x", "size=200x", "size=320x", "size=400x", "cs=50x", "cs=100x", "cs=200x", "cs=400x", "ava=1"]):
            continue
        seen_base.add(base)
        hires_imgs.append(im)

    # Also find embedded VK photo album/post mentions
    mentions_vg = len(re.findall(r"верхнегруш", html, re.I))
    max_links = sorted(set(re.findall(r'https?://max\.ru/[^"\'<> \n\\]+', html, re.I)))
    print(f"  parsed posts={len(posts)} hires_userapi={len(hires_imgs)} mentions_vg={mentions_vg} max_links={max_links[:10]}")
    return {
        "slug": slug,
        "url": fin,
        "title": title,
        "description": desc,
        "mentions_vg": mentions_vg,
        "ext_links": ext_links[:40],
        "max_links": max_links[:20],
        "posts": posts,
        "hires_sample": hires_imgs[:60],
    }


def parse_tg_public(channel: str):
    url = f"https://t.me/s/{channel}"
    print(f"=== TG PUBLIC: {url} ===")
    try:
        html, raw, fin, ct = fetch_raw(url)
    except Exception as e:
        print(f"  ERR {e}")
        return {"channel": channel, "error": repr(e)}

    (RESEARCH / f"tg_{channel}.html").write_text(html, encoding="utf-8")
    # Split messages
    blocks = re.findall(r'data-post="([^"]+)"(.*?)(?=data-post="|$)', html, re.S)
    msgs = []
    vg_msgs = []
    max_links = sorted(set(re.findall(r'https?://max\.ru/[^"\'<> \n]+', html, re.I)))
    vk_links = sorted(set(re.findall(r'https?://vk\.(?:com|ru)/[^"\'<> \n]+', html, re.I)))
    for post_id, chunk in blocks:
        txt_m = re.findall(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', chunk, re.S | re.I)
        txt = strip_html(txt_m[0]) if txt_m else ""
        dt_m = re.findall(r'datetime="([^"]+)"', chunk)
        dt = dt_m[0][:10] if dt_m else ""
        bg_imgs = re.findall(r"background-image:url\('([^']+)'\)", chunk)
        item = {
            "id": post_id,
            "url": f"https://t.me/{post_id}",
            "date": dt,
            "text": txt[:600],
            "images": bg_imgs[:5],
        }
        msgs.append(item)
        if any(k in txt.lower() for k in ["верхнегруш", "сош № 33", "сош 33", "сош №33", "ксагорарис", "солнышко", "д/с № 22", "коммунарск", "семейный", "совхоз-10", "новосветлов"]):
            vg_msgs.append(item)
    print(f"  messages={len(msgs)} vg_related={len(vg_msgs)} max_links={max_links[:10]} vk_links={vk_links[:10]}")
    return {
        "channel": channel,
        "url": fin,
        "messages_count": len(msgs),
        "latest": msgs[-10:],
        "vg_related": vg_msgs,
        "max_links": max_links[:20],
        "vk_links": vk_links[:20],
    }


def main():
    vk_results = {
        "ssh33": parse_vk_public("ssh33", only_vg=False),
        "octobdonland": parse_vk_public("octobdonland", only_vg=True),
    }
    tg_results = {
        "octobdonland": parse_tg_public("octobdonland"),
    }
    # Check if octobdonland mentions any other channels (e.g. MAX, school, settlement)!
    extra_chans = set()
    for d in [vk_results["ssh33"], vk_results["octobdonland"]]:
        for u in d.get("ext_links", []):
            m = re.match(r"https?://t\.me/(?:s/)?([A-Za-z0-9_]{4,})", u)
            if m and m.group(1).lower() not in ("octobdonland", "share", "joinchat", "s"):
                extra_chans.add(m.group(1))
    print("Discovered extra TG channels:", sorted(extra_chans))
    for ch in sorted(extra_chans)[:6]:
        tg_results[ch] = parse_tg_public(ch)

    out = {"vk": vk_results, "tg": tg_results}
    (RESEARCH / "vk_tg_public.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SAVED research/vk_tg_public.json")


if __name__ == "__main__":
    main()
