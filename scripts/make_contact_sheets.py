"""Build numbered 5x4 contact sheets for all photos in site/data/photos.json so flash_lite bees can audit every photo."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_JSON = ROOT / "site" / "data" / "photos.json"
OUT_DIR = ROOT / "scratch" / "bee_sheets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Clean old sheets
for f in OUT_DIR.glob("sheet_*.jpg"):
    f.unlink()

photos = json.loads(PHOTOS_JSON.read_text(encoding="utf-8"))
COLS, ROWS = 5, 4
PER_SHEET = COLS * ROWS
CELL_W, CELL_H = 300, 240
PAD = 6

try:
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
except Exception:
    font = ImageFont.load_default()

sheet_count = 0
for start in range(0, len(photos), PER_SHEET):
    chunk = photos[start : start + PER_SHEET]
    canvas = Image.new("RGB", (COLS * (CELL_W + PAD) + PAD, ROWS * (CELL_H + PAD) + PAD), (24, 20, 16))
    draw = ImageDraw.Draw(canvas)
    for local_i, p in enumerate(chunk):
        g_idx = start + local_i
        r, c = divmod(local_i, COLS)
        x0 = PAD + c * (CELL_W + PAD)
        y0 = PAD + r * (CELL_H + PAD)
        fp = ROOT / "site" / p["file"]
        try:
            im = Image.open(fp).convert("RGB")
            im.thumbnail((CELL_W, CELL_H), Image.Resampling.LANCZOS)
            ox = x0 + (CELL_W - im.width) // 2
            oy = y0 + (CELL_H - im.height) // 2
            canvas.paste(im, (ox, oy))
        except Exception:
            draw.rectangle([x0, y0, x0 + CELL_W, y0 + CELL_H], fill=(120, 0, 0))
        # High-contrast index badge
        label = f"#{g_idx}"
        draw.rectangle([x0, y0, x0 + 78, y0 + 30], fill=(20, 20, 20))
        draw.text((x0 + 6, y0 + 3), label, fill=(255, 225, 60), font=font)
    out_file = OUT_DIR / f"sheet_{sheet_count:02d}.jpg"
    canvas.save(out_file, "JPEG", quality=85)
    sheet_count += 1

print(f"Created {sheet_count} contact sheets covering {len(photos)} photos in {OUT_DIR}")
