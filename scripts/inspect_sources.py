import json
import re
import ssl
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "research"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}


def fetch(url: str, timeout: int = 25):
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
        return text, resp.geturl(), resp.status, len(raw)


def save_text(name: str, text: str):
    (OUT_DIR / name).write_text(text, encoding="utf-8")


def inspect_zwonok():
    urls = [
        ("robots", "https://zwonok.ucoz.ru/robots.txt"),
        ("sitemap", "https://zwonok.ucoz.ru/sitemap.xml"),
        ("home", "https://zwonok.ucoz.ru/"),
        ("photo_root", "https://zwonok.ucoz.ru/photo/"),
        ("news_root", "https://zwonok.ucoz.ru/news/"),
        ("page_0_557", "https://zwonok.ucoz.ru/index/2026/0-557"),
    ]
    report = {}
    for key, u in urls:
        try:
            html, fin, st, nbytes = fetch(u)
            save_text(f"zwonok_{key}.html", html)
            title = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            hrefs = sorted(set(unescape(h) for h in re.findall(r'href=["\']([^"\'#]+)["\']', html, re.I)))
            imgs = sorted(set(unescape(s) for s in re.findall(r'src=["\']([^"\']+)["\']', html, re.I)))
            internal = [
                h for h in hrefs
                if ("/.s/" not in h and "/_st/" not in h and "css" not in h.lower())
            ]
            report[key] = {
                "url": u,
                "final_url": fin,
                "status": st,
                "bytes": nbytes,
                "title": re.sub(r"\s+", " ", unescape(title[0])).strip() if title else "",
                "href_count": len(hrefs),
                "img_count": len(imgs),
                "internal_links": internal[:200],
                "img_sample": [i for i in imgs if "/.s/" not in i][:50],
            }
            print(f"[zwonok:{key}] {st} {nbytes}B title={report[key]['title']!r} links={len(hrefs)} imgs={len(imgs)}")
        except Exception as e:
            report[key] = {"url": u, "error": repr(e)}
            print(f"[zwonok:{key}] ERR {e}")
    save_text("zwonok_inspect.json", json.dumps(report, ensure_ascii=False, indent=2))


def inspect_wiki():
    titles = [
        "Верхнегрушевский (Октябрьский район)",
        "Чернышова, Александра Ивановна",
        "Коммунарское сельское поселение (Ростовская область)",
        "Грушевка (приток Тузлова)",
        "Совхоз-10",
        "Октябрьский район (Ростовская область)",
    ]
    out = {}
    for t in titles:
        q = urllib.parse.urlencode({
            "action": "query",
            "prop": "extracts|revisions|coordinates|pageimages",
            "explaintext": "1",
            "rvprop": "content",
            "rvslots": "main",
            "piprop": "original|thumbnail",
            "pithumbsize": "800",
            "redirects": "1",
            "titles": t,
            "format": "json",
        })
        try:
            txt, fin, st, nbytes = fetch(f"https://ru.wikipedia.org/w/api.php?{q}")
            data = json.loads(txt)
            pages = data.get("query", {}).get("pages", {})
            for pid, p in pages.items():
                out[t] = {
                    "pageid": pid,
                    "title": p.get("title"),
                    "missing": "missing" in p,
                    "coordinates": p.get("coordinates"),
                    "original_image": p.get("original"),
                    "extract": (p.get("extract") or "")[:12000],
                }
                print(f"[wiki] {t} -> missing={'missing' in p} len={len(p.get('extract') or '')}")
        except Exception as e:
            out[t] = {"error": repr(e)}
            print(f"[wiki] ERR {t}: {e}")
    save_text("wiki_extracts.json", json.dumps(out, ensure_ascii=False, indent=2))


def inspect_kommunarskoe():
    try:
        html, fin, st, nbytes = fetch("https://www.kommunarskoe.ru/")
    except Exception:
        try:
            html, fin, st, nbytes = fetch("http://www.kommunarskoe.ru/")
        except Exception as e:
            print("[kommunarskoe] ERR", e)
            return
    save_text("kommunarskoe_home.html", html)
    hrefs = sorted(set(unescape(h) for h in re.findall(r'href=["\']([^"\'#]+)["\']', html, re.I)))
    print(f"[kommunarskoe] {st} {nbytes}B final={fin} links={len(hrefs)}")
    interesting = [h for h in hrefs if any(k in h.lower() for k in ["istor", "hist", "verhn", "news", "novost", "adm", "kontakt", "culture", "kultur", "club", "klub", "foto", "photo", "priem", "poselen"])]
    save_text("kommunarskoe_links.json", json.dumps({"final_url": fin, "all_links": hrefs, "interesting": interesting}, ensure_ascii=False, indent=2))
    print("  interesting:", interesting[:25])


def inspect_obr_octob():
    for key, u in [("home", "https://obr-octob.ru/"), ("search", "https://obr-octob.ru/?s=%D0%92%D0%B5%D1%80%D1%85%D0%BD%D0%B5%D0%B3%D1%80%D1%83%D1%88%D0%B5%D0%B2%D1%81%D0%BA%D0%B8%D0%B9")]:
        try:
            html, fin, st, nbytes = fetch(u)
            save_text(f"obr_octob_{key}.html", html)
            hrefs = sorted(set(unescape(h) for h in re.findall(r'href=["\']([^"\'#]+)["\']', html, re.I)))
            matches = [h for h in hrefs if any(k in h.lower() for k in ["33", "22", "solnysh", "verhn", "shkol", "sad"])]
            print(f"[obr_octob:{key}] {st} {nbytes}B matches={matches[:15]}")
        except Exception as e:
            print(f"[obr_octob:{key}] ERR {e}")


def inspect_osm_overpass():
    query = """[out:json][timeout:30];
(
  node(47.584,40.138,47.608,40.170);
  way(47.584,40.138,47.608,40.170)["highway"];
  way(47.584,40.138,47.608,40.170)["building"];
  way(47.584,40.138,47.608,40.170)["amenity"];
  way(47.584,40.138,47.608,40.170)["leisure"];
  way(47.584,40.138,47.608,40.170)["waterway"];
  way(47.584,40.138,47.608,40.170)["natural"="water"];
  way(47.584,40.138,47.608,40.170)["railway"];
  way(47.584,40.138,47.608,40.170)["landuse"];
  relation(5931499);
);
out geom;"""
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    ]
    data_bytes = urllib.parse.urlencode({"data": query}).encode("utf-8")
    for ep in endpoints:
        try:
            req = urllib.request.Request(ep, data=data_bytes, headers=HEADERS, method="POST")
            with urllib.request.urlopen(req, timeout=30, context=CTX) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                parsed = json.loads(raw)
                save_text("osm_overpass.json", json.dumps(parsed, ensure_ascii=False))
                els = parsed.get("elements", [])
                print(f"[osm:{ep}] OK elements={len(els)}")
                return
        except Exception as e:
            print(f"[osm:{ep}] ERR {e}")


if __name__ == "__main__":
    inspect_zwonok()
    inspect_wiki()
    inspect_kommunarskoe()
    inspect_obr_octob()
    inspect_osm_overpass()
