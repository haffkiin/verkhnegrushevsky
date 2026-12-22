import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
RESEARCH.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
UA = "VerkhnegrushevskyPortalBot/1.0 (+local village history archive; contact: local)"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.5",
}


def fetch(url: str, timeout: int = 25, custom_ua: str | None = None):
    hdrs = dict(HEADERS)
    if custom_ua:
        hdrs["User-Agent"] = custom_ua
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
        raw = resp.read()
        ct = resp.headers.get("Content-Type", "")
        enc = "utf-8"
        m = re.search(r"charset=([\w-]+)", ct, re.I)
        if m:
            enc = m.group(1)
        elif b"windows-1251" in raw[:6000].lower():
            enc = "cp1251"
        try:
            text = raw.decode(enc, errors="replace")
        except LookupError:
            text = raw.decode("utf-8", errors="replace")
        return text, resp.geturl(), resp.status, len(raw)


def strip_html(html: str) -> str:
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
    html = re.sub(r"</(p|div|li|h[1-6]|tr)>", "\n", html, flags=re.I)
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = unescape(txt)
    lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in txt.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def extract_ucoz_main(html: str):
    # uCoz puts page body in <!-- <body> --> ... <!-- </body> --> or id="nativeroll_video_cont"
    m = re.search(r"<!--\s*<body>\s*-->(.*?)<!--\s*</body>\s*-->", html, re.S | re.I)
    if m:
        return m.group(1)
    m = re.search(r"<td[^>]*class=[\"'][^\"']*eText[^\"']*[\"'][^>]*>(.*?)</td>", html, re.S | re.I)
    if m:
        return m.group(1)
    return html


def abs_url(base: str, u: str) -> str:
    u = unescape(u).strip()
    if not u or u.startswith(("javascript:", "mailto:", "tel:", "data:")):
        return ""
    if u.startswith("//"):
        return "https:" + u
    return urllib.parse.urljoin(base, u)


def crawl_zwonok():
    print("=== CRAWLING ZWONOK.UCOZ.RU ===")
    home_html = (RESEARCH / "zwonok_home.html").read_text(encoding="utf-8", errors="replace")
    all_index_links = sorted(set(re.findall(r'href=["\']((?:https?://zwonok\.ucoz\.ru)?/index/[^"\'#]+)["\']', home_html, re.I)))
    # Key priority pages
    priority_paths = [
        "/index/istorija_shkoly/0-8",
        "/index/2026/0-557",
        "/index/2025/0-519",
        "/index/2024/0-497",
        "/index/arkhiv/0-496",
        "/index/gimn/0-98",
        "/index/osnovnye_svedenija/0-204",
        "/index/osnovnye_svedenija/0-534",
        "/index/kontakty/0-537",
        "/index/pedagogicheskij_sostav/0-480",
        "/index/pedagogicheskij_sostav/0-210",
        "/index/chislennost_uchashhikhsja_v_shkole/0-229",
        "/index/galereja_centra_tochka_rosta/0-481",
        "/index/fotografii/0-374",
        "/index/novosti/0-66",
        "/index/dvizhenie_pervykh/0-330",
        "/index/mediacentr/0-543",
        "/index/kalendar_k_80_j_godovshhine_pobedy_sovetskogo_naroda_v_velikoj_otechestvennoj_vojne_1941_1945/0-526",
        "/index/muzejnyj_urok_quot_vakhta_pamjati_voinskoj_slavy_quot/0-184",
        "/index/konkurs_quot_zhivaja_letopis_vojny_quot/0-351",
        "/index/1_sentjabrja_2014_goda/0-200",
        "/index/prazdnichnye_meroprijatija_posvjashhennye_77_letiju_rostovskoj_oblasti/0-202",
        "/index/detskoe_obshhestvennoe_obedinenie_quot_galaktika_stremitelnykh_quot/0-90",
        "/index/galaktika_stremitelnykh/0-182",
        "/index/navigatory_detstva/0-155",
        "/index/tochka_rosta/0-400",
        "/index/materialno_tekhnicheskaja_baza/0-482",
        "/index/materialno_tekhnicheskoe_obespechenie_i_osnashhennost_obrazovatelnogo_processa/0-211",
        "/index/juid/0-542",
        "/index/avgust/0-558",
        "/index/meroprijatija/0-485",
        "/index/akcija_svecha_pamjati/0-339",
        "/index/den_neizvestnogo_soldata/0-231",
        "/index/cmotr_stroja_i_pesni/0-183",
        "/index/den_drevonasazhdenij/0-194",
        "/index/kross_nacii_2013/0-144",
        "/index/prizjor_regionalnogo_tura/0-135",
        "/index/final_konkursa_lider_goda/0-193",
        "/index/ceremonija_nagrazhdenija_uchitelej_professionalnymi_prizami/0-185",
        "/index/informacija_o_subbotnike_v_mbou_sosh_33/0-191",
    ]
    pages_data = {}
    for path in priority_paths:
        url = abs_url("https://zwonok.ucoz.ru/", path)
        try:
            html, fin, st, nb = fetch(url)
            body_html = extract_ucoz_main(html)
            title_m = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            title = re.sub(r"\s+", " ", unescape(title_m[0])).strip() if title_m else path
            imgs = []
            for raw_src in re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png|gif|webp))["\']', body_html, re.I):
                au = abs_url(fin, raw_src)
                if au and "/.s/" not in au and "/Banner/" not in au and "gosuslugi" not in au:
                    imgs.append(au)
            docs = []
            for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+\.(?:pdf|doc|docx|xls|xlsx|pptx))["\'][^>]*>(.*?)</a>', body_html, re.S | re.I):
                docs.append({"url": abs_url(fin, href), "label": strip_html(label)[:140]})
            sublinks = []
            for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', body_html, re.S | re.I):
                au = abs_url(fin, href)
                if au and ("zwonok.ucoz.ru/index/" in au or "vk.com" in au or "vk.ru" in au or "t.me" in au or "ok.ru" in au or "max.ru" in au):
                    sublinks.append({"url": au, "label": strip_html(label)[:100]})
            pages_data[path] = {
                "url": fin,
                "status": st,
                "title": title,
                "text": strip_html(body_html)[:15000],
                "images": sorted(set(imgs)),
                "docs": docs[:50],
                "links": sublinks[:60],
            }
            print(f"  [page] {path} -> {st} chars={len(pages_data[path]['text'])} imgs={len(pages_data[path]['images'])} docs={len(docs)}")
            time.sleep(0.15)
        except Exception as e:
            print(f"  [page ERR] {path}: {e}")

    # Also follow monthly pages linked inside /index/2026/0-557 and /index/2025/0-519 and /index/2024/0-497
    extra_paths = set()
    for pkey in ["/index/2026/0-557", "/index/2025/0-519", "/index/2024/0-497", "/index/arkhiv/0-496"]:
        if pkey in pages_data:
            for lk in pages_data[pkey].get("links", []):
                u = lk["url"]
                m = re.match(r"https?://zwonok\.ucoz\.ru(/index/[^\"'#]+)", u)
                if m and m.group(1) not in pages_data:
                    extra_paths.add(m.group(1))
    print(f"  Found {len(extra_paths)} extra linked pages from 2024-2026/archive")
    for path in sorted(extra_paths)[:40]:
        url = abs_url("https://zwonok.ucoz.ru/", path)
        try:
            html, fin, st, nb = fetch(url)
            body_html = extract_ucoz_main(html)
            title_m = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            title = re.sub(r"\s+", " ", unescape(title_m[0])).strip() if title_m else path
            imgs = sorted(set(
                abs_url(fin, s) for s in re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png|gif|webp))["\']', body_html, re.I)
                if "/.s/" not in s and "/Banner/" not in s
            ))
            pages_data[path] = {
                "url": fin,
                "status": st,
                "title": title,
                "text": strip_html(body_html)[:8000],
                "images": [i for i in imgs if i],
            }
            print(f"  [extra] {path} -> {st} chars={len(pages_data[path]['text'])} imgs={len(imgs)}")
            time.sleep(0.15)
        except Exception as e:
            print(f"  [extra ERR] {path}: {e}")

    # Save catalog of ALL index links found on homepage
    home_links = []
    for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', home_html, re.S | re.I):
        au = abs_url("https://zwonok.ucoz.ru/", href)
        lb = strip_html(label).strip()
        if au and "zwonok.ucoz.ru" in au and lb and "/.s/" not in au:
            home_links.append({"url": au, "label": lb[:140]})
    seen = set()
    uniq_home_links = []
    for x in home_links:
        if x["url"] not in seen:
            seen.add(x["url"])
            uniq_home_links.append(x)

    # Crawl /photo/ categories & photo item pages!
    print("=== CRAWLING ZWONOK PHOTO ALBUMS ===")
    photo_root_html = (RESEARCH / "zwonok_photo_root.html").read_text(encoding="utf-8", errors="replace")
    # Also try pagination on /photo/?page2 etc., and category URLs /photo/<cat>
    album_urls = set(re.findall(r'href=["\'](/photo/(?:\d+(?:-\d+)?|[a-z0-9_-]+/\d+))["\']', photo_root_html, re.I))
    # Grab all /photo/... links
    all_photo_hrefs = sorted(set(re.findall(r'href=["\']((?:https?://zwonok\.ucoz\.ru)?/photo[^"\'#]*)["\']', photo_root_html, re.I)))
    print("  photo root links:", all_photo_hrefs[:60])

    # Crawl categories /photo/1 .. /photo/20 or links found
    cat_pages = set()
    for h in all_photo_hrefs:
        u = abs_url("https://zwonok.ucoz.ru/", h)
        if re.match(r"https://zwonok\.ucoz\.ru/photo/\d+/?$", u):
            cat_pages.add(u)
        elif re.match(r"https://zwonok\.ucoz\.ru/photo/[^/]+/\d+/?$", u):
            cat_pages.add(u)
    # Also probe /photo/?page1..page5 and /photo/1..15
    visited_list_urls = set()
    photo_items = {}  # item_url -> dict
    queue = list(sorted(cat_pages)) + ["https://zwonok.ucoz.ru/photo/"]
    for cid in range(1, 16):
        queue.append(f"https://zwonok.ucoz.ru/photo/{cid}")
    for q_url in queue:
        if q_url in visited_list_urls:
            continue
        visited_list_urls.add(q_url)
        try:
            html, fin, st, nb = fetch(q_url)
            if st != 200 or "404" in html[:500].lower():
                continue
            # Extract album/category title
            tm = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            cat_title = re.sub(r"\s+", " ", unescape(tm[0])).strip() if tm else ""
            # Direct /_ph/ image links on listing page
            found_ph = re.findall(r'href=["\'](/_ph/\d+/(?:\d+/)?\d+\.(?:jpg|jpeg|png|gif))["\']', html, re.I)
            # Item detail pages like /photo/album_slug/cat-0-id
            item_links = sorted(set(re.findall(r'href=["\'](/photo/[^"\'#]*-\d+-\d+)["\']', html, re.I)))
            # Pagination links like /photo/4-2 or ?page2
            for pl in re.findall(r'href=["\'](/photo/\d+-\d+|\?page\d+)["\']', html, re.I):
                pu = abs_url(fin, pl)
                if pu and pu not in visited_list_urls and len(visited_list_urls) < 60:
                    queue.append(pu)
            # Extract photo cards with captions from listing page
            for img_m in re.finditer(r'<a[^>]+href=["\'](/photo/[^"\'#]*-\d+-\d+|/_ph/[^"\']+)["\'][^>]*>(.*?)</a>', html, re.S | re.I):
                href, inner = img_m.group(1), img_m.group(2)
                au = abs_url(fin, href)
                img_src = re.findall(r'src=["\']([^"\']+/_ph/[^"\']+)["\']', inner, re.I)
                alt = re.findall(r'alt=["\']([^"\']*)["\']', inner, re.I)
                title_a = re.findall(r'title=["\']([^"\']*)["\']', img_m.group(0), re.I)
                if au and ("/_ph/" in au or re.search(r"-\d+-\d+$", au)):
                    if au not in photo_items:
                        photo_items[au] = {
                            "page_or_img": au,
                            "album_page": fin,
                            "album_title": cat_title,
                            "thumb": abs_url(fin, img_src[0]) if img_src else "",
                            "caption": unescape((alt[0] if alt else "") or (title_a[0] if title_a else "")).strip(),
                        }
            # Also save all /_ph/ URLs found
            for ph in found_ph:
                fau = abs_url(fin, ph)
                if fau not in photo_items:
                    photo_items[fau] = {"page_or_img": fau, "album_page": fin, "album_title": cat_title, "thumb": "", "caption": ""}
            # Parse full-size from listing inline data
            if found_ph or item_links:
                print(f"  [album] {q_url} title={cat_title!r} direct_ph={len(found_ph)} items={len(item_links)}")
            time.sleep(0.12)
        except Exception as e:
            pass

    # For item detail pages (-cat-0-id), fetch first 120 to get full-size photo + real caption + date!
    detail_urls = [u for u in photo_items.keys() if re.search(r"/photo/.+-\d+-\d+$", u)]
    print(f"  Total photo_items={len(photo_items)} (detail pages={len(detail_urls)})")
    resolved_photos = []
    for du in detail_urls[:160]:
        try:
            html, fin, st, nb = fetch(du)
            if st != 200:
                continue
            body = extract_ucoz_main(html)
            tm = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            title = re.sub(r"\s+", " ", unescape(tm[0])).strip() if tm else ""
            # Full image is /_ph/cat/id.jpg (NOT /_ph/cat/2/id.jpg which is thumb!)
            ph_urls = sorted(set(re.findall(r'(?:src|href)=["\']((?:https?://zwonok\.ucoz\.ru)?/_ph/\d+/\d+\.(?:jpg|jpeg|png|gif|webp))["\']', html, re.I)))
            if not ph_urls:
                ph_urls = sorted(set(re.findall(r'(?:src|href)=["\']((?:https?://zwonok\.ucoz\.ru)?/_ph/\d+/\d+/\d+\.(?:jpg|jpeg|png|gif|webp))["\']', html, re.I)))
            date_m = re.search(r"(\d{2}\.\d{2}\.\d{4})", strip_html(body))
            if ph_urls:
                full_url = abs_url(fin, ph_urls[0])
                clean_title = re.sub(r"\s*-\s*МОУ СОШ.*$", "", title).strip()
                clean_title = re.sub(r"\s*-\s*Фотоальбомы.*$", "", clean_title).strip()
                resolved_photos.append({
                    "full_url": full_url,
                    "source_page": fin,
                    "album_title": photo_items[du]["album_title"].replace(" - МОУ СОШ №33", "").strip(),
                    "title": clean_title or photo_items[du]["caption"],
                    "date": date_m.group(1) if date_m else "",
                })
            time.sleep(0.1)
        except Exception as e:
            pass

    # Also add direct /_ph/ URLs that aren't already in resolved_photos (preferring non-/2/ full urls)
    seen_ph = {p["full_url"] for p in resolved_photos}
    for u, meta in photo_items.items():
        if "/_ph/" in u:
            # skip thumbnails /_ph/X/2/Y.jpg if full /_ph/X/Y.jpg exists
            norm = re.sub(r"(/_ph/\d+)/2/(\d+\.)", r"\1/\2", u)
            if norm not in seen_ph:
                seen_ph.add(norm)
                resolved_photos.append({
                    "full_url": norm,
                    "thumb_url": u if u != norm else "",
                    "source_page": meta["album_page"],
                    "album_title": meta["album_title"].replace(" - МОУ СОШ №33", "").strip(),
                    "title": meta["caption"],
                    "date": "",
                })

    # Also grab /news/ recent items!
    news_html = (RESEARCH / "zwonok_news_root.html").read_text(encoding="utf-8", errors="replace")
    news_body = extract_ucoz_main(news_html)
    news_links = []
    for href, label in re.findall(r'<a[^>]+href=["\'](/news/[^"\'#]+-\d{4}-\d{2}-\d{2}-\d+)["\'][^>]*>(.*?)</a>', news_html, re.S | re.I):
        news_links.append({"url": abs_url("https://zwonok.ucoz.ru/", href), "title": strip_html(label)[:180]})
    print(f"  [news] links={len(news_links)}")
    # Scrape /_si/ school inline photos from pages_data!
    si_photos = []
    for pkey, pdata in pages_data.items():
        for im in pdata.get("images", []):
            # normalize thumbnail s123456.jpg -> 123456.jpg
            full_im = re.sub(r"(/_si/\d+)/s(\d+\.)", r"\1/\2", im)
            if full_im not in seen_ph:
                seen_ph.add(full_im)
                si_photos.append({
                    "full_url": full_im,
                    "source_page": pdata["url"],
                    "album_title": pdata["title"].replace(" - МОУ СОШ №33", "").strip(),
                    "title": pdata["title"].replace(" - МОУ СОШ №33", "").strip(),
                    "date": "",
                })

    out = {
        "home_links": uniq_home_links,
        "pages": pages_data,
        "photo_items_count": len(photo_items),
        "resolved_photos": resolved_photos,
        "page_inline_photos": si_photos,
        "news_links": news_links[:50],
    }
    (RESEARCH / "zwonok_full.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SAVED zwonok_full.json: pages={len(pages_data)} album_photos={len(resolved_photos)} inline_photos={len(si_photos)}")


def crawl_kommunarskoe():
    print("=== CRAWLING KOMMUNARSKOE.RU ===")
    paths = [
        "/settlement/history/",
        "/settlement/pasport/",
        "/settlement/cultura/",
        "/settlement/obr/",
        "/settlement/zdrav/",
        "/settlement/sport/",
        "/settlement/agriculture/",
        "/settlement/people/",
        "/spravka/org/adm/",
        "/spravka/org/culture/",
        "/spravka/org/medicine/",
        "/spravka/org/obr/",
        "/spravka/org/post/",
        "/spravka/org/pos/",
        "/spravka/phone/",
        "/spravka/transport/",
        "/info/news/",
        "/info/photo/",
        "/info/photo/gallery_241.html",
        "/grad/genplan/",
        "/grad/map/",
        "/grad/beautification/",
        "/contacts/",
    ]
    data = {}
    for p in paths:
        url = "http://www.kommunarskoe.ru" + p
        try:
            html, fin, st, nb = fetch(url)
            tm = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            title = re.sub(r"\s+", " ", unescape(tm[0])).strip() if tm else p
            imgs = sorted(set(
                abs_url(fin, s) for s in re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png|gif))["\']', html, re.I)
                if not any(b in s.lower() for b in ["banner", "logo", "icon", "counter", "liveinternet", "special/", "highslide/", "jcarousel/"])
            ))
            # Check if Verkhnegrushevsky is mentioned
            txt = strip_html(html)
            # Extract main content heuristically (remove repetitive nav header/footer lines)
            data[p] = {
                "url": fin,
                "status": st,
                "title": title,
                "mentions_vg": ("верхнегруш" in txt.lower()),
                "text": txt[:20000],
                "images": [i for i in imgs if i][:80],
            }
            print(f"  [komm] {p} -> {st} chars={len(txt)} vg={data[p]['mentions_vg']} imgs={len(imgs)}")
            time.sleep(0.15)
        except Exception as e:
            print(f"  [komm ERR] {p}: {e}")
    (RESEARCH / "kommunarskoe_full.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def crawl_wiki_polite():
    print("=== CRAWLING WIKIPEDIA (POLITE UA) ===")
    titles = [
        "Верхнегрушевский (Октябрьский район)",
        "Чернышова, Александра Ивановна",
        "Коммунарское сельское поселение (Ростовская область)",
        "Грушевка (приток Тузлова)",
        "Октябрьский район (Ростовская область)",
    ]
    out = {}
    for t in titles:
        q = urllib.parse.urlencode({
            "action": "query",
            "prop": "extracts|coordinates|pageimages|images",
            "explaintext": "1",
            "piprop": "original|thumbnail",
            "pithumbsize": "1200",
            "redirects": "1",
            "titles": t,
            "format": "json",
        })
        try:
            txt, fin, st, nbytes = fetch(f"https://ru.wikipedia.org/w/api.php?{q}", custom_ua=UA)
            data = json.loads(txt)
            pages = data.get("query", {}).get("pages", {})
            for pid, p in pages.items():
                out[t] = {
                    "pageid": pid,
                    "title": p.get("title"),
                    "missing": "missing" in p,
                    "coordinates": p.get("coordinates"),
                    "original_image": p.get("original"),
                    "thumbnail": p.get("thumbnail"),
                    "extract": (p.get("extract") or "")[:18000],
                }
                print(f"  [wiki] {t} -> missing={'missing' in p} len={len(p.get('extract') or '')} img={bool(p.get('original'))}")
            time.sleep(0.5)
        except Exception as e:
            out[t] = {"error": repr(e)}
            print(f"  [wiki ERR] {t}: {e}")
    (RESEARCH / "wiki_extracts.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


def crawl_osm():
    print("=== CRAWLING OSM OVERPASS ===")
    # Slightly wider bbox around Verkhnegrushevsky (47.5956, 40.1536)
    query = """[out:json][timeout:35];
(
  node(47.580,40.130,47.612,40.178);
  way(47.580,40.130,47.612,40.178)["highway"];
  way(47.580,40.130,47.612,40.178)["building"];
  way(47.580,40.130,47.612,40.178)["amenity"];
  way(47.580,40.130,47.612,40.178)["shop"];
  way(47.580,40.130,47.612,40.178)["leisure"];
  way(47.580,40.130,47.612,40.178)["waterway"];
  way(47.580,40.130,47.612,40.178)["natural"="water"];
  way(47.580,40.130,47.612,40.178)["landuse"];
  way(47.580,40.130,47.612,40.178)["place"];
  relation(47.580,40.130,47.612,40.178)["place"];
);
out geom;"""
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    body = urllib.parse.urlencode({"data": query}).encode("utf-8")
    for ep in endpoints:
        try:
            req = urllib.request.Request(ep, data=body, headers={"User-Agent": UA}, method="POST")
            with urllib.request.urlopen(req, timeout=40, context=CTX) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                parsed = json.loads(raw)
                els = parsed.get("elements", [])
                (RESEARCH / "osm_overpass.json").write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
                print(f"  [osm] {ep} -> OK elements={len(els)}")
                # Summarize named features
                named = []
                for el in els:
                    tags = el.get("tags") or {}
                    if any(k in tags for k in ["name", "amenity", "shop", "historic", "memorial", "highway", "bus"]):
                        if tags.get("name") or tags.get("amenity") or tags.get("shop") or tags.get("highway") == "bus_stop":
                            named.append({"type": el["type"], "id": el["id"], "tags": tags})
                (RESEARCH / "osm_summary.json").write_text(json.dumps(named, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"  [osm] named/poi features={len(named)}")
                return
        except Exception as e:
            print(f"  [osm ERR] {ep}: {e}")


if __name__ == "__main__":
    crawl_zwonok()
    crawl_kommunarskoe()
    crawl_wiki_polite()
    crawl_osm()
