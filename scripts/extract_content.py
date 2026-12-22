import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "research"
DATA_DIR = ROOT / "site" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def extract_kommunarskoe_bodies():
    km = json.loads((RESEARCH / "kommunarskoe_full.json").read_text(encoding="utf-8"))
    # Find suffix/prefix boilerplate lines appearing in >= 12 pages
    from collections import Counter
    line_counts = Counter()
    for path, pdata in km.items():
        lines = {ln.strip() for ln in pdata.get("text", "").splitlines() if ln.strip()}
        for ln in lines:
            line_counts[ln] += 1
    boiler = {ln for ln, cnt in line_counts.items() if cnt >= 10}
    out = {}
    for path, pdata in km.items():
        unique_lines = [ln.strip() for ln in pdata.get("text", "").splitlines() if ln.strip() and ln.strip() not in boiler]
        out[path] = {
            "url": pdata["url"],
            "title": pdata["title"],
            "mentions_vg": pdata["mentions_vg"],
            "lines": unique_lines,
        }
    (RESEARCH / "kommunarskoe_clean.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    for k in ["/settlement/history/", "/spravka/org/culture/", "/spravka/org/medicine/", "/spravka/org/obr/", "/spravka/org/post/", "/spravka/transport/", "/settlement/pasport/", "/settlement/cultura/", "/info/news/"]:
        if k in out:
            txt = "\n".join(out[k]["lines"])
            print(f"\n=== KOMM {k} ({len(txt)} chars) ===")
            print(txt[:3500])


def dump_zwonok_missing():
    # Check raw HTML of zwonok_page_0_557.html and other pages
    raw_557 = (RESEARCH / "zwonok_page_0_557.html").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"<td[^>]*class=[\"'][^\"']*eText[^\"']*[\"'][^>]*>(.*?)</td>", raw_557, re.S | re.I)
    print("\n=== ZWONOK 0-557 RAW BODY ===")
    if m:
        print(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1)))[:1500])
    else:
        # look for /index/2026 inside raw_557
        idx = raw_557.find("2026")
        print(f"raw_557 len={len(raw_557)}, first '2026' at {idx}")
        # print all links inside main table
        m2 = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>([^<]{3,80})</a>', raw_557, re.I)
        filtered = [(h, t.strip()) for h, t in m2 if any(k in h.lower() for k in ["2026", "jan", "fev", "mar", "apr", "maj", "ijun", "ijul", "avg", "sent", "okt", "noj", "dek", "557", "558", "559", "56"])]
        print("2026 links:", filtered[:30])

    zw = json.loads((RESEARCH / "zwonok_full.json").read_text(encoding="utf-8"))
    for k in [
        "/index/gimn/0-98",
        "/index/osnovnye_svedenija/0-204",
        "/index/osnovnye_svedenija/0-534",
        "/index/kontakty/0-537",
        "/index/pedagogicheskij_sostav/0-480",
        "/index/chislennost_uchashhikhsja_v_shkole/0-229",
        "/index/avgust/0-558",
        "/index/detskoe_obshhestvennoe_obedinenie_quot_galaktika_stremitelnykh_quot/0-90",
        "/index/juid/0-542",
        "/index/meroprijatija/0-485",
        "/index/muzejnyj_urok_quot_vakhta_pamjati_voinskoj_slavy_quot/0-184",
        "/index/1_sentjabrja_2014_goda/0-200",
        "/index/navigatory_detstva/0-155",
    ]:
        if k in zw["pages"]:
            print(f"\n=== ZW {k} ===")
            print(zw["pages"][k].get("text", "")[:2200])


def build_osm_map_data():
    raw = json.loads((RESEARCH / "osm_overpass.json").read_text(encoding="utf-8"))
    els = raw.get("elements", [])

    # Bounding box focused tightly on Verkhnegrushevsky settlement
    LAT_MIN, LAT_MAX = 47.5845, 47.6065
    LON_MIN, LON_MAX = 40.1415, 40.1715
    cos_lat = math.cos(math.radians((LAT_MIN + LAT_MAX) / 2))
    W, H = 960, 680

    def proj(lat, lon):
        x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * W
        y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * H
        return [round(x, 1), round(y, 1)]

    def in_box(lat, lon):
        return (LAT_MIN - 0.006 <= lat <= LAT_MAX + 0.006) and (LON_MIN - 0.008 <= lon <= LON_MAX + 0.008)

    roads = []
    waterways = []
    waters = []
    buildings = []
    landuses = []
    railways = []
    boundary = []
    pois = []

    for el in els:
        t = el.get("type")
        tags = el.get("tags") or {}
        if t == "way" and "geometry" in el:
            geom = el["geometry"]
            if not any(in_box(pt["lat"], pt["lon"]) for pt in geom):
                continue
            pts = [proj(pt["lat"], pt["lon"]) for pt in geom]
            if len(pts) < 2:
                continue
            if tags.get("waterway"):
                waterways.append({"name": tags.get("name", ""), "pts": pts, "tunnel": bool(tags.get("tunnel"))})
            elif tags.get("natural") == "water":
                waters.append({"name": tags.get("name", ""), "pts": pts})
            elif tags.get("railway"):
                railways.append({"name": tags.get("name", ""), "pts": pts})
            elif tags.get("highway"):
                hw = tags["highway"]
                if hw in ("primary", "secondary", "tertiary", "residential", "unclassified", "service", "living_street", "track"):
                    roads.append({"name": tags.get("name", ""), "cls": hw, "ref": tags.get("ref", ""), "pts": pts})
            elif tags.get("building"):
                is_school = tags.get("amenity") == "school" or "33" in tags.get("name", "")
                buildings.append({"name": tags.get("name", ""), "school": is_school, "pts": pts})
                if is_school:
                    cx = round(sum(p[0] for p in pts) / len(pts), 1)
                    cy = round(sum(p[1] for p in pts) / len(pts), 1)
                    pois.append({"kind": "school", "label": "МБОУ СОШ № 33 им. Н.П. Ксагорариса", "addr": "ул. Школьная, 1", "xy": [cx, cy], "lat": round(geom[0]["lat"], 5), "lon": round(geom[0]["lon"], 5)})
            elif tags.get("landuse") in ("residential", "grass", "meadow", "forest", "farmland", "cemetery", "allotments"):
                landuses.append({"cls": tags["landuse"], "pts": pts})
        elif t == "node":
            lat, lon = el.get("lat"), el.get("lon")
            if lat is None or lon is None or not in_box(lat, lon):
                continue
            if tags.get("railway") == "halt":
                pois.append({"kind": "rail", "label": f"О.п. {tags.get('name', 'Совхоз-10')} (бывш. {tags.get('old_name', '1148 км')})", "addr": "СКЖД, код ЕСР " + tags.get("esr:user", ""), "xy": proj(lat, lon), "lat": round(lat, 5), "lon": round(lon, 5)})
            elif tags.get("highway") == "bus_stop":
                pois.append({"kind": "bus", "label": tags.get("name") or "Автобусная остановка", "addr": "маршрут № 412 (Верхнегрушевский — Шахты)", "xy": proj(lat, lon), "lat": round(lat, 5), "lon": round(lon, 5)})
            elif tags.get("shop") == "outpost":
                pois.append({"kind": "shop", "label": f"ПВЗ {tags.get('name', '')}".strip(), "addr": tags.get("opening_hours", "ежедневно 09:00–21:00"), "xy": proj(lat, lon), "lat": round(lat, 5), "lon": round(lon, 5)})
            elif tags.get("shop"):
                pois.append({"kind": "shop", "label": f"Магазин «{tags['name']}»" if tags.get("name") else "Продуктовый магазин", "addr": "п. Верхнегрушевский", "xy": proj(lat, lon), "lat": round(lat, 5), "lon": round(lon, 5)})
            elif tags.get("place") == "village" and tags.get("name") == "Верхнегрушевский":
                pois.append({"kind": "center", "label": "Центр п. Верхнегрушевский", "addr": f"{lat:.4f}° с. ш., {lon:.4f}° в. д.", "xy": proj(lat, lon), "lat": round(lat, 5), "lon": round(lon, 5)})
        elif t == "relation" and el.get("id") == 5931499:
            for mem in el.get("members", []):
                if mem.get("role") == "outer" and mem.get("geometry"):
                    boundary.append([proj(pt["lat"], pt["lon"]) for pt in mem["geometry"]])

    # Simplify building count & road geometry slightly to stay compact (< 180 KB)
    map_obj = {
        "source": "OpenStreetMap contributors (Overpass API, maps.mail.ru)",
        "bbox": {"latMin": LAT_MIN, "latMax": LAT_MAX, "lonMin": LON_MIN, "lonMax": LON_MAX},
        "size": {"w": W, "h": H},
        "boundary": boundary,
        "landuses": [l for l in landuses if l["cls"] in ("residential", "cemetery", "forest", "grass", "meadow")][:120],
        "waters": waters,
        "waterways": waterways,
        "railways": railways,
        "roads": [r for r in roads if r["cls"] != "service" or r["name"]][:450],
        "buildings": buildings[:600],
        "pois": pois,
    }
    out_path = DATA_DIR / "map_data.json"
    out_path.write_text(json.dumps(map_obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\nSAVED map_data.json ({out_path.stat().st_size} bytes): roads={len(map_obj['roads'])} buildings={len(map_obj['buildings'])} waterways={len(waterways)} waters={len(waters)} railways={len(railways)} pois={len(pois)}")
    for p in pois:
        print("  POI:", p["kind"], p["label"], p["xy"])


if __name__ == "__main__":
    extract_kommunarskoe_bodies()
    dump_zwonok_missing()
    build_osm_map_data()
