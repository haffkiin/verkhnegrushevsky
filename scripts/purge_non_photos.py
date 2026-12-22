"""Purge infographics, memos, banners, document scans, and clip-art from site/data/photos.json."""
import json
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"
PHOTOS_DIR = ROOT / "site" / "assets" / "photos"

# Never remove images directly embedded in HTML pages
HTML_KEEP = {
    "assets/photos/tg-20260326-park-2-7d3cd6dd.jpg",
    "assets/photos/tg-20260326-park-3-d0472d8b.jpg",
    "assets/photos/tg-ksp-20231021-trees-1-18b8f6b2.jpg",
    "assets/photos/tg-ksp-20240821-park-build-1-674d772d.jpg",
    "assets/photos/tg-ksp-20260420-monument-4-b662c089.jpg",
    "assets/photos/vg-002-a06c9a22.jpg",
    "assets/photos/vg-006-ef329658.jpg",
    "assets/photos/vg-025-34977ecc.jpg",
    "assets/photos/vg-027-8d65d924.jpg",
    "assets/photos/vg-028-2d099c29.jpg",
    "assets/photos/vg-060-c8838480.jpg",
    "assets/photos/vg-river-grushevka.jpg",
    "assets/photos/vk-ds22-renovation-1-24ff2349.jpg",
    "assets/photos/vk-ksagoraris-grave-1-d1755bdc.jpg",
    "assets/photos/vk-obelisk-2026-27b5ec43.jpg",
    "assets/photos/vk-park-trees-2026-7f567d88.jpg",
    "assets/photos/vk-semeyny-plan-2023-26563c73.jpg",
}

BAD_SOURCE_SUBSTR = [
    "/index/bezopasnost/",
    "/index/infograficheskie_materialy/",
    "/index/antiterroristicheskaja_dejatelnost/",
    "/index/bezopasnost_rebenka_v_seti_internet/",
    "/index/roditeljam/",
    "/index/profilaktika_grippa/",
    "/index/akt_proverki_rospotrebnadzor/",
    "/index/pravila_bezopasnosti_na_zheleznodorozhnom_transporte/",
    "/index/povyshenie_nalogovoj_gramotnosti_shkolnikov/",
    "/index/samoobsledovanie/",
    "/index/0-308",
    "/index/0-306",
    "/index/meroprijatija_po_informacionnomu_protivodejstviju",
    "/index/obratnaja_svjaz/",
    "/index/perekhod_na_obnovlennye_fgos",
    "/index/platnye_obrazovatelnye_uslugi/",
    "/index/besplatnoe_gorjachee_pitanie_dlja_1_4_klassov/",
    "/index/lgotnoe_pitanie/",
    "/index/is_11_klass/",
    "/index/stranica_pedagoga_psikhologa/",
    "/index/rezhim_zanjatij_centra_obrazovanija_tochka_rosta/",
    "/index/polozhenie_o_pravilakh_priema/",
    "/index/polozhenie_o_raskhodovanii_dokhodov/",
    "/index/pravila_vnutrennego_rasporjadka_uchashhikhsja/",
    "/index/raspisanie_urokov/",
    "/index/rezhim_raboty_shkoly/",
    "/index/administrator/",
    "/index/shkola_na_karte/",
    "/index/avgust/0-558",
]

BAD_TITLE_SUBSTR = [
    "инфографика «госуслуги",
    "информационная карточка платформы",
    "афиша субботника",
    "официальная обложка сообщества",
    "карточка акции «",
    "карточка «46 местных инициатив»",
    "паспорт объекта:",
    "требуется разнорабочий",
    "отключение воды",
    "в четверг 18 декабря будет отключена вода",
]

def graphic_metrics(fp: Path):
    try:
        im = Image.open(fp).convert("RGB").resize((96, 96))
        px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
        n = len(px)
        white = sum(1 for r, g, b in px if r > 240 and g > 240 and b > 240) / n
        q = Counter((r >> 4, g >> 4, b >> 4) for r, g, b in px)
        top3 = sum(c for _, c in q.most_common(3)) / n
        return white, top3
    except Exception:
        return 0.0, 0.0

def main():
    photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
    kept = []
    removed = []
    reasons = Counter()

    for p in photos:
        rel = p["file"]
        fp = ROOT / "site" / rel
        if rel in HTML_KEEP:
            kept.append(p)
            continue

        sp = (p.get("source_page") or "").lower()
        tit = (p.get("title") or "").lower()

        if any(b in sp for b in BAD_SOURCE_SUBSTR):
            removed.append(("bad_source_page", p))
            reasons["bad_source_page"] += 1
            continue

        if any(b in tit for b in BAD_TITLE_SUBSTR):
            removed.append(("bad_title", p))
            reasons["bad_title"] += 1
            continue

        if fp.suffix.lower() == ".png":
            removed.append(("png_graphic", p))
            reasons["png_graphic"] += 1
            continue

        # Pixel check for remaining white-background text cards/banners/scans (skip historical B&W portraits km-ext-*)
        if not fp.name.startswith("km-ext-") and fp.exists():
            w, t3 = graphic_metrics(fp)
            if (w > 0.45 and t3 > 0.62) or (tit.startswith("фото с главной страницы") and (w > 0.30 or t3 > 0.65)):
                removed.append((f"pixel_graphic(w={w:.2f},t3={t3:.2f})", p))
                reasons["pixel_graphic"] += 1
                continue

        # Reclassify remaining genuine archive photos (like XX-century teachers) cleanly
        kept.append(p)

    # Write cleaned photos.json
    PHOTOS_JSON.write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")

    # Delete removed files from disk so they don't sit around
    deleted_files = 0
    for _, p in removed:
        fp = ROOT / "site" / p["file"]
        if fp.exists() and p["file"] not in HTML_KEEP:
            try:
                fp.unlink()
                deleted_files += 1
            except Exception:
                pass

    print(f"Purged {len(removed)} non-photo items ({deleted_files} files deleted from disk). Kept: {len(kept)}")
    print("Reasons:", dict(reasons))
    print("\nItems removed by pixel_graphic:")
    for rsn, p in removed:
        if rsn.startswith("pixel_graphic"):
            print(f"  {rsn:28s} | {p['file']:42s} | {p['title'][:55]}")

    cats = Counter(p["category"] for p in kept)
    print("\nRemaining categories:")
    for k, v in cats.most_common():
        print(f"  {k:14s}: {v}")
    print("\nRemaining in 'archive' category:")
    for p in kept:
        if p["category"] == "archive":
            print(f"  {p['file']:42s} | {p['year_label']:6s} | {p['title']}")

if __name__ == "__main__":
    main()
