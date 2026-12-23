"""Generate lightweight 480px WebP thumbnails in site/assets/thumbs/ for all photos in site/data/photos.json."""
import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
PHOTOS_JSON = SITE_DIR / "data" / "photos.json"
THUMBS_DIR = SITE_DIR / "assets" / "thumbs"
MAX_WIDTH = 480
WEBP_QUALITY = 80


def main():
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
    is_list = isinstance(data, list)
    items = data if is_list else data.get("photos", [])

    created = 0
    reused = 0
    failed = 0
    total_bytes = 0

    for it in items:
        rel_file = it.get("file", "")
        if not rel_file:
            continue
        src_path = SITE_DIR / rel_file
        if not src_path.exists():
            failed += 1
            continue

        thumb_name = f"{src_path.stem}.webp"
        thumb_path = THUMBS_DIR / thumb_name
        rel_thumb = f"assets/thumbs/{thumb_name}"

        if thumb_path.exists() and thumb_path.stat().st_size > 500:
            reused += 1
        else:
            try:
                with Image.open(src_path) as im:
                    im = ImageOps.exif_transpose(im)
                    if im.mode not in ("RGB", "RGBA"):
                        im = im.convert("RGB")
                    elif im.mode == "RGBA":
                        im = im.convert("RGB")
                    w, h = im.size
                    if w > MAX_WIDTH:
                        new_h = max(1, round(h * (MAX_WIDTH / w)))
                        im = im.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
                    im.save(thumb_path, format="WEBP", quality=WEBP_QUALITY, method=4)
                created += 1
            except Exception as exc:
                print(f"WARN thumb failed for {rel_file}: {exc}")
                failed += 1
                continue

        it["thumb"] = rel_thumb
        total_bytes += thumb_path.stat().st_size

    if is_list:
        PHOTOS_JSON.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        data["photos"] = items
        PHOTOS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    total_mb = total_bytes / (1024 * 1024)
    avg_kb = (total_bytes / max(1, created + reused)) / 1024
    print(
        f"THUMBS DONE: total={len(items)}, created={created}, reused={reused}, "
        f"failed={failed}, total_size={total_mb:.2f} MB (avg {avg_kb:.1f} KB/thumb)"
    )


if __name__ == "__main__":
    main()
